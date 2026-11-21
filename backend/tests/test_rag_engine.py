"""Knowledge RAG: ingestion, retrieval + gate, and the conversation layer (router → bridge → answer)."""
from pathlib import Path

import pytest

import agents.memory as mem
from agents.rag_engine import ABSTAIN_MESSAGE, NO_DOCS_MESSAGE, NOT_STATED, KnowledgeBase, _is_abstain
from retrieval import HybridIndex
from tests.conftest import FakeReranker, ScriptedLLM

DOC = ("The data subject shall have the right to erasure of personal data without undue delay. "
       "The controller must erase the data where consent is withdrawn. ") * 4
BREACH = ("Controllers must notify the supervisory authority of a personal data breach within 72 hours. "
          "The notification must describe the nature of the breach. ") * 4

Q = lambda **kw: {"route": "question", "standalone": "", "parts": [], "reply": "", **kw}      # noqa: E731


def make_kb(encoder, llm, threshold=-1.0, **kw):
    return KnowledgeBase(index=HybridIndex(encoder=encoder, reranker=FakeReranker()), llm=llm, data_dir=None,
                         abstain_threshold=threshold, **kw)


@pytest.fixture
def llm():
    return ScriptedLLM(routes=[Q()])


@pytest.fixture
def kb(encoder, llm):
    return make_kb(encoder, llm)


# ── ingestion and retrieval ──────────────────────────────────────────────────

def test_ingest_is_idempotent_per_source(kb):
    assert kb.ingest(DOC, "gdpr.txt") > 0
    assert kb.ingest(DOC, "gdpr.txt") == 0           # unchanged → nothing added
    n_before = len(kb.index)
    kb.ingest(DOC + " New extra sentence about retention periods and storage limits.", "gdpr.txt")
    assert len(kb.index) >= n_before - 1             # replaced, not duplicated
    assert kb.stats()["total_sources"] == 1


def test_delete_source(kb):
    kb.ingest(DOC, "a"); kb.ingest("Totally unrelated text about astronomy and planets orbiting stars far away.", "b")
    assert kb.delete_source("a") > 0
    assert kb.stats()["sources"] == ["b"]


def test_persistence(encoder, tmp_path):
    k = KnowledgeBase(index=HybridIndex(encoder=encoder, reranker=FakeReranker()), llm=None, data_dir=tmp_path)
    k.ingest(DOC, "g")
    assert (tmp_path / "store.json").exists()
    k2 = KnowledgeBase(index=HybridIndex.load(tmp_path, encoder=encoder), llm=None, data_dir=tmp_path)
    assert k2.stats() == k.stats()


def test_retrieve_fused_merges_two_queries_and_dedupes(kb):
    kb.ingest(DOC, "gdpr.txt"); kb.ingest(BREACH, "breach.txt")
    both = kb.retrieve_fused(["right to erasure of personal data", "breach notification within 72 hours"], top_k=4)
    sources = {h["source"] for h in both}
    assert sources == {"gdpr.txt", "breach.txt"}
    assert len({h["text"] for h in both}) == len(both)
    one = kb.retrieve_fused(["right to erasure"], top_k=3)
    assert one == kb.retrieve("right to erasure", top_k=3)
    assert kb.retrieve_fused([], 3) == [] and kb.retrieve_fused(["  "], 3) == []


def test_retrieve_fused_runs_the_search_once_when_queries_only_differ_by_punctuation(kb, monkeypatch):
    kb.ingest(DOC, "g")
    seen = []
    real = kb.retrieve
    monkeypatch.setattr(kb, "retrieve", lambda q, **kw: seen.append(q) or real(q, **kw))
    kb.retrieve_fused(["Right to erasure?", "right to erasure"], top_k=3)
    assert len(seen) == 1


@pytest.mark.parametrize("text,n,want", [
    ("a [1] b [3] c [9] d [1] e [0]", 3, [1, 3]), ("[1][2][3]", 3, [1, 2, 3]), ("[a] [] [ 1,] [²] [١] [1,a]", 5, []),
    ("[1,2] and [3, 1]", 5, [1, 2, 3]), ("[1, 9]", 5, [1]),
    ("no cites", 3, []), ("open [1 never closed", 3, []), ("[2] then [1]", 3, [2, 1]),
])
def test_cited_indices(text, n, want):
    assert KnowledgeBase.cited_indices(text, n) == want


def test_abstain_detection_only_when_the_refusal_is_the_answer():
    assert _is_abstain(ABSTAIN_MESSAGE) and _is_abstain("  " + ABSTAIN_MESSAGE.upper())
    assert not _is_abstain("The fee is 5 euros [1]. " + ABSTAIN_MESSAGE + " The deadline is not stated, but see section 4 for more.")
    assert not _is_abstain("Erasure applies [1].")


def test_no_regex_in_the_conversation_layer():
    root = Path(__file__).resolve().parent.parent / "agents"
    for name in ("rag_engine.py", "router.py", "memory.py"):
        src = (root / name).read_text(encoding="utf-8")
        assert "import re\n" not in src and "re.compile" not in src and "re.sub" not in src, name


# ── question route ───────────────────────────────────────────────────────────

async def test_question_returns_citations_used(kb, llm):
    kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("right to erasure of personal data", top_k=3)
    assert res["route"] == "question" and not res["abstained"] and res["cited"] == [1]
    assert res["sources"][0]["source"] == "gdpr.txt" and res["rewritten"] is None
    system, *_, user = llm.of("answer")[0]["messages"]
    assert system["role"] == "system" and "[1]" in user["content"]
    assert len(llm.of("router")) == 1


async def test_abstains_without_an_answer_call_when_nothing_relevant(kb, llm):
    kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("volcano eruption basalt", top_k=3)
    assert res["abstained"] and res["answer"] == ABSTAIN_MESSAGE and llm.of("answer") == []


async def test_empty_kb_says_so_and_does_not_remember_the_turn(kb, llm):
    res = await kb.query("what is the fine?")
    assert res["abstained"] and res["answer"] == NO_DOCS_MESSAGE and llm.of("answer") == []
    assert kb.memory.get("default")["turns"] == []


async def test_llm_abstention_text_clears_citations(encoder):
    llm = ScriptedLLM(routes=[Q()], answer=ABSTAIN_MESSAGE)
    kb = make_kb(encoder, llm); kb.ingest(DOC, "g")
    res = await kb.query("right to erasure of personal data")
    assert res["abstained"] and res["cited"] == []


async def test_offline_model_degrades_to_evidence(encoder):
    class Offline(ScriptedLLM):
        async def __call__(self, messages, **kw):
            return ""
    kb = make_kb(encoder, Offline()); kb.ingest(DOC, "g")
    res = await kb.query("right to erasure of personal data")
    assert res["abstained"] and res["sources"] and "offline" in res["answer"]
    assert kb.memory.get("default")["turns"] == []


async def test_follow_up_is_searched_and_answered_by_its_standalone_rewrite(encoder):
    llm = ScriptedLLM(routes=[Q(), Q(standalone="what is the breach notification deadline?")])
    kb = make_kb(encoder, llm)
    kb.ingest(DOC, "gdpr.txt"); kb.ingest(BREACH, "breach.txt")
    await kb.query("right to erasure of personal data")
    searched = []
    real = kb.retrieve
    kb.retrieve = lambda q, **kw: searched.append(q) or real(q, **kw)
    res = await kb.query("and the deadline for that?")
    assert res["rewritten"] == "what is the breach notification deadline?"
    assert searched == ["and the deadline for that?", "what is the breach notification deadline?"]    # both are searched
    assert {s["source"] for s in res["sources"]} >= {"breach.txt"}
    final = llm.of("answer")[-1]["messages"][-1]["content"]
    assert "Question: what is the breach notification deadline?" in final
    prior = [m["content"] for m in llm.of("answer")[-1]["messages"] if m["role"] in ("user", "assistant")]
    assert "right to erasure of personal data" in prior[0]                    # earlier turn is in the model's context


async def test_the_router_sees_earlier_turns_and_documents(encoder):
    llm = ScriptedLLM(routes=[Q()])
    kb = make_kb(encoder, llm); kb.ingest(DOC, "gdpr.txt")
    await kb.query("right to erasure of personal data")
    await kb.query("and then?")
    seen = llm.of("router")[1]["messages"][1]["content"]
    assert "gdpr.txt" in seen and "right to erasure of personal data" in seen and "Latest user message: and then?" in seen


async def test_router_model_comes_from_the_setting_and_can_be_overridden(encoder):
    llm = ScriptedLLM(routes=[Q()])
    kb = make_kb(encoder, llm, router_model="phi4-mini"); kb.ingest(DOC, "g")
    await kb.query("right to erasure of personal data")
    assert llm.of("router")[0]["model"] == "phi4-mini" and "model" not in llm.of("answer")[0]


async def test_router_can_be_turned_off_for_evals(encoder):
    llm = ScriptedLLM()
    kb = make_kb(encoder, llm, use_router=False); kb.ingest(DOC, "g")
    res = await kb.query("right to erasure of personal data")
    assert res["route"] == "question" and llm.of("router") == [] and res["cited"] == [1]


async def test_a_garbled_router_reply_still_gets_an_answer(encoder):
    llm = ScriptedLLM(routes=["¯\\_(ツ)_/¯"])
    kb = make_kb(encoder, llm); kb.ingest(DOC, "g")
    res = await kb.query("right to erasure of personal data")
    assert res["route"] == "question" and not res["abstained"]


# ── chat route ───────────────────────────────────────────────────────────────

async def test_chat_uses_the_routers_reply_without_an_answer_call_when_nothing_matches(encoder):
    llm = ScriptedLLM(routes=[{"route": "chat", "standalone": "hey", "parts": [], "reply": "Hi! Ask me about gdpr.txt."}])
    kb = make_kb(encoder, llm); kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("hey")                                              # a quick search finds nothing close: stays chat
    assert res["route"] == "chat" and res["answer"] == "Hi! Ask me about gdpr.txt." and not res["abstained"]
    assert res["sources"] == [] and llm.of("answer") == [] and llm.of("chat") == []
    assert kb.memory.get("default")["turns"][0]["q"] == "hey"


async def test_chat_without_a_reply_makes_a_second_short_call_that_knows_the_documents(encoder):
    llm = ScriptedLLM(routes=[{"route": "chat", "standalone": "hey", "parts": [], "reply": ""}])
    kb = make_kb(encoder, llm); kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("hey")
    assert res["answer"] == "Hello from the front desk." and "gdpr.txt" in llm.of("chat")[0]["messages"][0]["content"]


async def test_chat_works_with_nothing_indexed(encoder):
    llm = ScriptedLLM(routes=[{"route": "chat", "standalone": "hi", "parts": [], "reply": "Hi there."}])
    res = await make_kb(encoder, llm).query("hi")
    assert res["route"] == "chat" and res["answer"] == "Hi there."


# ── overview route ───────────────────────────────────────────────────────────

BIG = " ".join(f"Section {i} discusses topic number {i} in detail with plenty of words to fill a chunk. " * 6 for i in range(40))


async def test_overview_bypasses_the_gate_and_samples_across_the_document(encoder):
    llm = ScriptedLLM(routes=[{"route": "overview", "standalone": "what is this about", "parts": [], "reply": ""}],
                      answer="It covers erasure rights [1][2].")
    kb = make_kb(encoder, llm, threshold=99.0)                              # nothing could pass the normal gate
    kb.ingest(BIG, "guide.pdf")
    res = await kb.query("so wat will i get from this")
    assert res["route"] == "overview" and not res["abstained"] and res["cited"] == [1, 2]
    assert 2 <= len(res["sources"]) <= 6 and all(s["source"] == "guide.pdf" for s in res["sources"])
    texts = [s["text"] for s in res["sources"]]
    assert texts == sorted(texts, key=lambda t: kb.index.texts.index(t))     # document order
    assert "samples spread across" in llm.of("answer")[0]["messages"][0]["content"]
    assert "not state" in llm.of("answer")[0]["messages"][0]["content"] or "not stated" in llm.of("answer")[0]["messages"][0]["content"]


async def test_overview_spreads_excerpts_over_every_document(encoder):
    kb = make_kb(encoder, ScriptedLLM())
    kb.ingest(BIG, "a.pdf"); kb.ingest(BIG.replace("Section", "Chapter"), "b.pdf")
    assert {h["source"] for h in kb.overview_hits()} == {"a.pdf", "b.pdf"} and KnowledgeBase(index=HybridIndex(encoder=encoder), data_dir=None).overview_hits() == []


# ── multi-part route ─────────────────────────────────────────────────────────

def multi(*parts):
    return {"route": "multi_part", "standalone": "x", "parts": list(parts), "reply": ""}


async def test_multi_part_answers_what_it_can_and_marks_the_rest(encoder):
    llm = ScriptedLLM(routes=[multi("right to erasure of personal data", "chocolate recipe volcano basalt")],
                      answer=f"1. Data must be erased [1].\n2. {NOT_STATED}")
    kb = make_kb(encoder, llm); kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("erasure and also chocolate?")
    assert res["route"] == "multi_part" and not res["abstained"] and res["cited"] == [1]
    assert res["parts"] == ["right to erasure of personal data", "chocolate recipe volcano basalt"]
    prompt = llm.of("answer")[0]["messages"][-1]["content"]
    assert "Question 1: right to erasure" in prompt and "Question 2:" in prompt and "(no relevant passages found)" in prompt
    assert NOT_STATED in llm.of("answer")[0]["messages"][0]["content"]
    assert all(s["source"] == "gdpr.txt" for s in res["sources"])


async def test_multi_part_with_a_whole_document_part_gets_spread_out_excerpts_even_when_the_gate_would_refuse(encoder):
    llm = ScriptedLLM(routes=[{**multi("what does this document cover?", "how long does it take to study?"), "whole": True}],
                      answer=f"1. It covers topics [1][2].\n2. {NOT_STATED}")
    kb = make_kb(encoder, llm, threshold=99.0); kb.ingest(BIG, "guide.pdf")
    res = await kb.query("what does it cover and how long to study it")
    assert res["route"] == "multi_part" and not res["abstained"] and res["cited"] == [1, 2]
    prompt = llm.of("answer")[0]["messages"][-1]["content"]
    assert prompt.count("Question 1:") == 1 and prompt.count("Question 2:") == 1
    assert prompt.count("samples spread across the document") == 1                                             # listed once
    assert prompt.index("Question 1:") < prompt.index("[1] (source: guide.pdf)") < prompt.index("Question 2:")
    assert "see the excerpts under Question 1" in prompt.split("Question 2:")[1]
    assert all(s["source"] == "guide.pdf" for s in res["sources"])


async def test_multi_part_where_nothing_matches_abstains_without_an_answer_call(encoder):
    llm = ScriptedLLM(routes=[multi("volcano basalt eruption", "chocolate cake frosting")])
    kb = make_kb(encoder, llm); kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("a and b")
    assert res["abstained"] and res["answer"] == ABSTAIN_MESSAGE and llm.of("answer") == []


async def test_multi_part_numbers_a_shared_passage_once(encoder):
    llm = ScriptedLLM(routes=[multi("right to erasure of personal data", "erasure of personal data without undue delay")])
    kb = make_kb(encoder, llm); kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("two phrasings of the same thing")
    texts = [s["text"] for s in res["sources"]]
    assert len(texts) == len(set(texts)) and [s["id"] for s in res["sources"]] == list(range(1, len(texts) + 1))
    prompt = llm.of("answer")[0]["messages"][-1]["content"]
    q2 = prompt.split("Question 2:")[1]
    assert "[1] (source: gdpr.txt)" in q2 and "[2] (source" not in q2        # the second part reuses passage 1


# ── memory through the engine ────────────────────────────────────────────────

async def test_memory_is_per_session_and_bounded(encoder, monkeypatch):
    monkeypatch.setattr(mem, "RECENT_TURNS", 2); monkeypatch.setattr(mem, "FOLD_AT", 4); monkeypatch.setattr(mem, "FOLD_BATCH", 2)
    llm = ScriptedLLM(routes=[Q()])
    kb = make_kb(encoder, llm); kb.ingest(DOC, "g")
    for _ in range(9):
        await kb.query("right to erasure of personal data", session_id="s1")
    await kb.query("right to erasure of personal data", session_id="s2")
    assert len(kb.memory.get("s2")["turns"]) == 1
    s1 = kb.memory.get("s1")
    assert len(s1["turns"]) <= 4 and s1["summary"] == "SUMMARY" and s1["archive"]
    sent = llm.of("answer")[-1]["messages"]
    assert sum(m["role"] == "user" for m in sent) <= 3                       # recent turns + the new question, not all 9


async def test_a_question_that_points_far_back_finds_the_old_turn(encoder, monkeypatch):
    monkeypatch.setattr(mem, "RECENT_TURNS", 1); monkeypatch.setattr(mem, "FOLD_AT", 2); monkeypatch.setattr(mem, "FOLD_BATCH", 1)
    llm = ScriptedLLM(routes=[Q()])
    kb = make_kb(encoder, llm); kb.ingest(DOC, "g")
    kb.ingest("The Berlin office lease ends in 2027 according to the property agreement.", "lease.txt")
    await kb.memory.add_turn("s", "tell me about the Berlin office lease", "The Berlin lease ends in 2027.", None)
    for _ in range(3):
        await kb.query("right to erasure of personal data", session_id="s")
    assert any("Berlin" in n["q"] for n in kb.memory.get("s")["archive"])
    await kb.query("when does that berlin lease end?", session_id="s")
    router_view = llm.of("router")[-1]["messages"][1]["content"]
    answer_view = " ".join(m["content"] for m in llm.of("answer")[-1]["messages"])
    assert "Berlin lease ends in 2027" in router_view and "Berlin lease ends in 2027" in answer_view


async def test_memory_survives_a_restart_and_reset_clears_chat_only(encoder, tmp_path):
    def build():
        index = HybridIndex.load(tmp_path, encoder=encoder) if (tmp_path / "store.json").exists()             else HybridIndex(encoder=encoder, reranker=FakeReranker())
        return KnowledgeBase(index=index, llm=ScriptedLLM(routes=[Q()]), data_dir=tmp_path, abstain_threshold=-1.0)
    k = build(); k.ingest(DOC, "g")
    await k.query("right to erasure of personal data", session_id="ui")
    again = build()
    assert [t["q"] for t in again.memory.get("ui")["turns"]] == ["right to erasure of personal data"]
    assert again.reset_memory() == 1 and again.memory.get("ui")["turns"] == []
    assert again.stats()["sources"] == ["g"]                                  # documents untouched
    assert build().memory.get("ui")["turns"] == []                            # and the reset was saved
