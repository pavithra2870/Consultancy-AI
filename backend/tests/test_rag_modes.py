"""RAG modes: the search ladder before refusing, and section/chapter/document summaries in the index."""
import pytest

from agents.rag_engine import (
    ABSTAIN_MESSAGE, GROUP_SECTIONS, LADDER_PROMPT, MIN_CHUNKS_FOR_SUMMARIES, SECTION_CHUNKS, SUMMARY_PENALTY, KnowledgeBase,
    _spread,
)
from retrieval import HybridIndex
from tests.conftest import FakeReranker, ScriptedLLM

DOC = ("The data subject shall have the right to erasure of personal data without undue delay. "
       "The controller must erase the data where consent is withdrawn. ") * 4
Q = lambda **kw: {"route": "question", "standalone": "", "parts": [], "reply": "", **kw}      # noqa: E731

# 130 distinct sentences: enough chunks for 3 sections and a chapter-level group
LONG = " ".join(f"Part {i} explains topic{i} and how alpha{i} relates to beta{i} in this long handbook." for i in range(130))


def make_kb(encoder, llm, mode, **kw):
    return KnowledgeBase(index=HybridIndex(encoder=encoder, reranker=FakeReranker()), llm=llm, data_dir=None,
                         abstain_threshold=-1.0, mode=mode, **kw)


def llm_with(**kw):
    return ScriptedLLM(routes=[Q()], **kw)


# ── modes ────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("mode,ladder,summaries", [
    ("baseline", False, False), ("ladder", True, False), ("summaries", False, True), ("both", True, True),
    ("nonsense", False, False), ("", False, False),
])
def test_mode_flags(encoder, mode, ladder, summaries):
    kb = make_kb(encoder, llm_with(), mode)
    assert (kb.ladder, kb.summaries) == (ladder, summaries)
    if mode == "nonsense":
        assert kb.mode == "baseline"


# ── the ladder ───────────────────────────────────────────────────────────────

async def test_baseline_refuses_a_question_nothing_matches_and_never_rewrites(encoder):
    llm = llm_with()
    kb = make_kb(encoder, llm, "baseline")
    kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("volcano eruption basalt")
    assert res["abstained"] and res["steps"] == ["search"] and llm.of("rewrite") == [] and llm.of("answer") == []


async def test_ladder_does_not_run_when_the_first_search_is_good(encoder):
    llm = llm_with()
    kb = make_kb(encoder, llm, "ladder")
    kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("right to erasure of personal data")
    assert res["steps"] == ["search"] and llm.of("rewrite") == [] and not res["abstained"]
    assert res["llm_calls"] == 2                                               # router + answer


async def test_ladder_rewrites_then_answers_when_the_rewrite_matches(encoder):
    llm = llm_with(rewrite="right to erasure of personal data")
    kb = make_kb(encoder, llm, "ladder")
    kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("volcano eruption basalt")
    assert res["steps"] == ["search", "rewrite"] and not res["abstained"] and res["cited"] == [1]
    assert res["llm_calls"] == 3                                               # router + rewrite + answer
    assert llm.of("answer")[0]["messages"][0]["content"] != LADDER_PROMPT      # normal prompt: the rewrite found real passages


async def test_ladder_looks_across_the_document_when_the_rewrite_also_fails(encoder):
    llm = llm_with(rewrite="volcano basalt", answer="The document covers erasure and consent [1].")
    kb = make_kb(encoder, llm, "ladder")
    kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("volcano eruption basalt")
    assert res["steps"] == ["search", "rewrite", "wide", "check"] and not res["abstained"] and res["cited"] == [1]
    system = llm.of("answer")[0]["messages"][0]["content"]
    assert system == LADDER_PROMPT
    assert any(s["source"] == "gdpr.txt" for s in res["sources"])
    assert res["llm_calls"] == 4                                               # router, rewrite, check, answer


async def test_the_check_says_no_so_the_ladder_refuses_without_an_answer_call(encoder):
    llm = llm_with(rewrite="volcano basalt", enough="No. The excerpts are about something else.")
    kb = make_kb(encoder, llm, "ladder")
    kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("volcano eruption basalt")
    assert res["steps"] == ["search", "rewrite", "wide", "check"] and res["abstained"] and res["answer"] == ABSTAIN_MESSAGE
    assert llm.of("answer") == [] and res["sources"]                          # the closest passages are still shown


@pytest.mark.parametrize("verdict", ["yes", "Partly.", "partly", "", "maybe", "Not sure", "  YES  "])
async def test_anything_but_a_clear_no_lets_the_answer_call_decide(encoder, verdict):
    llm = llm_with(rewrite="volcano basalt", enough=verdict, answer="Some answer [1].")
    kb = make_kb(encoder, llm, "ladder")
    kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("volcano eruption basalt")
    assert not res["abstained"] and len(llm.of("answer")) == 1


async def test_ladder_still_refuses_when_the_model_finds_nothing_relevant_in_the_wide_look(encoder):
    llm = llm_with(rewrite="volcano basalt", answer=ABSTAIN_MESSAGE)
    kb = make_kb(encoder, llm, "ladder")
    kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("volcano eruption basalt")
    assert res["steps"][-1] == "check" and res["abstained"] and res["cited"] == []


async def test_ladder_survives_a_rewrite_that_comes_back_empty(encoder):
    llm = llm_with(rewrite="", answer="Some answer [1].")
    kb = make_kb(encoder, llm, "ladder")
    kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("volcano eruption basalt")
    assert res["steps"] == ["search", "rewrite", "wide", "check"] and not res["abstained"]


async def test_ladder_with_no_documents_says_so_without_trying_anything(encoder):
    llm = llm_with()
    res = await make_kb(encoder, llm, "ladder").query("anything at all here")
    assert res["abstained"] and llm.of("rewrite") == []


# ── summaries ────────────────────────────────────────────────────────────────

def summary_metas(kb):
    return [m for m in kb.index.metas if m.get("kind") == "summary"]


async def test_summaries_are_built_per_section_group_and_whole_document(encoder):
    llm = llm_with()
    kb = make_kb(encoder, llm, "summaries")
    kb.ingest(LONG, "handbook.txt")
    n_chunks = len(kb.index)
    assert n_chunks >= MIN_CHUNKS_FOR_SUMMARIES
    n_sections = -(-n_chunks // SECTION_CHUNKS)
    n_groups = -(-n_sections // GROUP_SECTIONS)
    added = await kb.add_summaries("handbook.txt")
    levels = [m["level"] for m in summary_metas(kb)]
    assert levels.count(1) == n_sections and levels.count(2) == n_groups and levels.count(3) == 1
    assert added == len(levels) == len(kb.index) - n_chunks
    assert len(llm.of("section")) == n_sections and len(llm.of("group")) >= n_groups
    texts = [t for t, m in zip(kb.index.texts, kb.index.metas) if m.get("level") == 3]
    assert texts[0].startswith("Summary of the whole document handbook.txt")


async def test_summaries_are_built_once_and_skipped_for_short_documents(encoder):
    llm = llm_with()
    kb = make_kb(encoder, llm, "summaries")
    kb.ingest(LONG, "handbook.txt"); kb.ingest(DOC, "short.txt")
    assert await kb.add_summaries("short.txt") == 0
    assert await kb.add_summaries("handbook.txt") > 0
    calls = len(llm.calls)
    assert await kb.add_summaries("handbook.txt") == 0 and len(llm.calls) == calls          # nothing repeated


async def test_failed_summary_calls_leave_that_summary_out_and_never_raise(encoder):
    async def silent(messages, **_):
        return ""
    kb = make_kb(encoder, silent, "summaries")
    kb.ingest(LONG, "handbook.txt")
    assert await kb.add_summaries("handbook.txt") == 0 and summary_metas(kb) == []

    async def broken(messages, **_):
        raise RuntimeError("down")
    kb2 = make_kb(encoder, broken, "summaries")
    kb2.ingest(LONG, "handbook.txt")
    assert await kb2.add_summaries("handbook.txt") == 0


async def test_re_uploading_changed_text_removes_old_summaries(encoder):
    kb = make_kb(encoder, llm_with(), "summaries")
    kb.ingest(LONG, "handbook.txt")
    await kb.add_summaries("handbook.txt")
    assert summary_metas(kb)
    kb.ingest(LONG + " One more closing sentence about the changed handbook ending.", "handbook.txt")
    assert summary_metas(kb) == []
    kb.ingest(LONG, "handbook.txt")
    await kb.add_summaries("handbook.txt")
    assert kb.delete_source("handbook.txt") > 0 and len(kb.index) == 0


async def test_ingest_with_summaries_follows_the_mode(encoder):
    on = make_kb(encoder, llm_with(), "both")
    await on.ingest_with_summaries(LONG, "h")
    assert summary_metas(on)
    off = make_kb(encoder, llm_with(), "ladder")
    await off.ingest_with_summaries(LONG, "h")
    assert summary_metas(off) == []


async def test_summaries_are_found_only_when_the_mode_uses_them(encoder):
    texts_llm = llm_with()
    kb = make_kb(encoder, texts_llm, "summaries")
    kb.ingest(LONG, "handbook.txt")
    await kb.add_summaries("handbook.txt")
    # a summary that matches the query far better than any real chunk
    kb.index.add(["zebra quagga okapi giraffe habitat savanna summary"], [{"source": "handbook.txt", "kind": "summary", "level": 3}])
    q = "zebra quagga okapi giraffe habitat savanna"
    assert any(h.get("kind") == "summary" for h in kb.retrieve(q, top_k=5))
    kb.summaries = False                                                      # same index, mode without summaries
    assert all(h.get("kind") != "summary" for h in kb.retrieve(q, top_k=5))


def test_real_text_outranks_an_equally_good_summary(encoder):
    kb = make_kb(encoder, llm_with(), "summaries")
    words = "alpha beta gamma delta epsilon zeta eta theta"
    kb.index.add([f"{words} one", f"{words} two"], [{"source": "a", "kind": "summary", "level": 1}, {"source": "a"}])
    hits = kb.retrieve(words, top_k=2)
    assert [h.get("kind") for h in hits] == [None, "summary"]
    assert hits[0]["score"] - hits[1]["score"] == pytest.approx(SUMMARY_PENALTY)


@pytest.mark.parametrize("n,want", [(0, []), (1, [0]), (2, [0, 1]), (3, [0, 2, 1]), (5, [0, 4, 2, 1, 3])])
def test_spread_visits_every_position_once_starting_at_the_ends(n, want):
    assert _spread(n) == want
    assert sorted(_spread(40)) == list(range(40))


async def test_overview_uses_text_only_unless_the_mode_uses_summaries(encoder):
    for mode, expect_summary in (("ladder", False), ("summaries", True)):
        kb = make_kb(encoder, llm_with(), mode)
        kb.ingest(LONG, "h")
        await kb.add_summaries("h")
        hits = kb.overview_hits()
        assert any(h.get("kind") == "summary" for h in hits) is expect_summary
        assert all(h["source"] == "h" for h in hits)


async def test_summary_overview_takes_the_whole_document_summary_first_then_spreads_chapters(encoder):
    kb = make_kb(encoder, llm_with(), "summaries")
    kb.ingest(LONG, "h")
    await kb.add_summaries("h")
    hits = kb.overview_hits()
    levels = [h["level"] for h in hits]
    assert 3 in levels and set(levels) <= {2, 3}                    # only whole-document and chapter-level summaries
    assert hits[-1]["text"].startswith("Summary of the whole document") or any(h["level"] == 3 for h in hits)


async def test_summary_overview_stops_at_the_word_budget(encoder, monkeypatch):
    import agents.rag_engine as eng
    kb = make_kb(encoder, llm_with(), "summaries")
    kb.ingest(LONG, "h")
    kb.index.add([f"Summary of parts {i} of h: " + "word " * 40 for i in range(10)],
                 [{"source": "h", "kind": "summary", "level": 2} for _ in range(10)])
    monkeypatch.setattr(eng, "OVERVIEW_WORDS", 100)
    got = kb.overview_hits()
    assert 2 <= len(got) <= 4                                         # about 100 words of 46-word summaries


async def test_documents_without_summaries_still_contribute_text_excerpts(encoder):
    kb = make_kb(encoder, llm_with(), "summaries")
    kb.ingest(LONG, "long.txt"); kb.ingest(DOC, "short.txt")
    await kb.add_summaries("long.txt")                                 # short.txt is too short to be summarised
    hits = kb.overview_hits()
    assert {h["source"] for h in hits} == {"long.txt", "short.txt"}
    assert all(h.get("kind") == "summary" for h in hits if h["source"] == "long.txt")
    assert all(h.get("kind") != "summary" for h in hits if h["source"] == "short.txt")


async def test_the_wide_step_of_the_ladder_uses_summaries_when_the_mode_has_them(encoder):
    llm = llm_with(rewrite="volcano basalt", answer="It covers handbook parts [1].")
    kb = make_kb(encoder, llm, "both")
    kb.ingest(LONG, "h")
    await kb.add_summaries("h")
    res = await kb.query("volcano eruption basalt")
    assert res["steps"][-2:] == ["wide", "check"] and any(s["kind"] == "summary" for s in res["sources"])


async def test_a_summary_hit_is_labelled_in_the_prompt_and_in_the_sources(encoder):
    llm = llm_with(answer="It covers zebra habitat [1].")
    kb = make_kb(encoder, llm, "summaries")
    kb.ingest(LONG, "handbook.txt")
    kb.index.add(["Summary of the whole document handbook.txt: zebra quagga okapi giraffe habitat savanna."],
                 [{"source": "handbook.txt", "kind": "summary", "level": 3}])
    res = await kb.query("zebra quagga okapi giraffe habitat savanna")
    assert res["sources"][0]["kind"] == "summary" and res["cited"] == [1]
    assert "summary)" in llm.of("answer")[0]["messages"][-1]["content"]
