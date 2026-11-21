"""Chat memory: recent turns, folding into a summary, recall from the archive, saving to disk, reset."""
import pytest

import agents.memory as mem
from agents.memory import Memory, make_summarizer, tokens
from tests.conftest import ScriptedLLM


@pytest.fixture(autouse=True)
def small_window(monkeypatch):
    """2 recent turns, fold the 2 oldest once 4 pile up."""
    monkeypatch.setattr(mem, "RECENT_TURNS", 2)
    monkeypatch.setattr(mem, "FOLD_AT", 4)
    monkeypatch.setattr(mem, "FOLD_BATCH", 2)


async def fill(m, n, sid="s", summarize=None, prefix="topic"):
    for i in range(n):
        await m.add_turn(sid, f"{prefix} {i} question", f"{prefix} {i} answer", summarize)


def test_tokens_has_no_punctuation_and_is_lowercase():
    assert tokens("Hello, World! It's 5-year (plan).") == ["hello", "world", "it", "s", "5", "year", "plan"]


async def test_recent_messages_are_the_last_turns_word_for_word():
    m = Memory()
    await fill(m, 3)
    assert [x["content"] for x in m.messages("s")] == ["topic 1 question", "topic 1 answer", "topic 2 question", "topic 2 answer"]
    assert m.messages("other") == [] and m.summary("other") == ""


async def test_old_turns_fold_into_the_summary_and_the_archive():
    llm = ScriptedLLM(summary="They asked about topics 0 and 1.")
    m = Memory()
    await fill(m, 5, summarize=make_summarizer(llm))
    s = m.get("s")
    assert s["summary"] == "They asked about topics 0 and 1."
    assert [t["q"] for t in s["turns"]] == ["topic 2 question", "topic 3 question", "topic 4 question"]
    assert [n["q"] for n in s["archive"]] == ["topic 0 question", "topic 1 question"]
    assert len(llm.of("summary")) == 1


async def test_summarizer_sees_the_old_summary_and_the_turns_being_folded():
    llm = ScriptedLLM(summary="S1")
    m = Memory()
    await fill(m, 5, summarize=make_summarizer(llm))
    body = llm.of("summary")[0]["messages"][1]["content"]
    assert "(empty)" in body and "topic 0 question" in body and "topic 1 answer" in body and "topic 3" not in body


async def test_nothing_is_lost_if_the_summary_model_is_offline():
    m = Memory()

    async def offline(summary, turns):
        return ""
    await fill(m, 6, summarize=offline)
    s = m.get("s")
    assert len(s["turns"]) == 6 and s["archive"] == [] and s["summary"] == ""


async def test_hard_cap_drops_the_oldest_when_folding_keeps_failing(monkeypatch):
    monkeypatch.setattr(mem, "HARD_CAP", 6)
    m = Memory()

    async def offline(summary, turns):
        return ""
    await fill(m, 12, summarize=offline)
    assert len(m.get("s")["turns"]) <= 6 + 1 and m.get("s")["archive"]


async def test_recall_finds_an_old_turn_by_its_words_and_ignores_unrelated_ones():
    llm = ScriptedLLM()
    m = Memory()
    await m.add_turn("s", "tell me about the Berlin office lease", "The Berlin lease ends in 2027.", make_summarizer(llm))
    await fill(m, 5, summarize=make_summarizer(llm), prefix="filler")
    assert m.get("s")["archive"], "the Berlin turn should have been archived"
    hit = m.recall("s", "when does the berlin lease end?")
    assert hit and "Berlin" in hit[0]["q"]
    assert m.recall("s", "volcano basalt eruption") == [] and m.recall("s", "") == [] and m.recall("none", "berlin") == []


async def test_archive_notes_are_shortened():
    m = Memory()
    await m.add_turn("s", "q" * 2000, "a" * 2000, lambda *_: _async("sum"))
    await fill(m, 4, summarize=lambda *_: _async("sum"))
    assert all(len(n["q"]) <= mem.NOTE_CHARS and len(n["a"]) <= mem.NOTE_CHARS for n in m.get("s")["archive"])


async def _async(v):
    return v


async def test_saved_to_disk_and_loaded_back(tmp_path):
    p = tmp_path / "sessions.json"
    m = Memory(p)
    await fill(m, 5, summarize=lambda *_: _async("kept summary"))
    again = Memory(p)
    assert again.summary("s") == "kept summary" and again.messages("s") == m.messages("s") and again.get("s")["archive"]


def test_a_corrupt_file_starts_empty_instead_of_crashing(tmp_path):
    p = tmp_path / "sessions.json"
    p.write_text("{not json", encoding="utf-8")
    assert Memory(p).sessions == {}


async def test_reset_one_session_or_all(tmp_path):
    m = Memory(tmp_path / "sessions.json")
    await fill(m, 1, sid="a"); await fill(m, 1, sid="b")
    assert m.reset("a") == 1 and m.reset("a") == 0 and "b" in m.sessions
    assert m.reset() == 1 and m.sessions == {}
    assert Memory(tmp_path / "sessions.json").sessions == {}             # the reset was saved too
