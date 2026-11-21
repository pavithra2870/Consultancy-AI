"""The capped RAG log, and that the engine and the API write to it."""
import json

import pytest
from fastapi.testclient import TestClient

import agents.rag_engine as ragmod
import main
from agents.rag_engine import KnowledgeBase
from agents.rag_log import QUESTION_CHARS, RagLog
from retrieval import HybridIndex
from tests.conftest import FakeEncoder, FakeReranker, ScriptedLLM

DOC = "The data subject shall have the right to erasure of personal data without undue delay. " * 4


def test_entries_come_back_newest_first_with_a_timestamp(tmp_path):
    log = RagLog(tmp_path / "log.jsonl")
    for i in range(3):
        log.add(question=f"q{i}", route="question")
    got = log.read()
    assert [e["question"] for e in got] == ["q2", "q1", "q0"] and all("ts" in e for e in got)
    assert [e["question"] for e in log.read(limit=2)] == ["q2", "q1"]


def test_only_the_newest_entries_are_kept(tmp_path):
    log = RagLog(tmp_path / "log.jsonl", cap=5)
    for i in range(12):
        log.add(question=f"q{i}")
    assert [e["question"] for e in log.read(50)] == ["q11", "q10", "q9", "q8", "q7"]
    assert len((tmp_path / "log.jsonl").read_text().splitlines()) == 5


def test_long_questions_are_cut(tmp_path):
    log = RagLog(tmp_path / "log.jsonl")
    log.add(question="x" * 1000)
    assert len(log.read()[0]["question"]) == QUESTION_CHARS


def test_clear_wipes_the_file_and_reports_how_many(tmp_path):
    log = RagLog(tmp_path / "log.jsonl")
    log.add(question="a"); log.add(question="b")
    assert log.clear() == 2 and log.read() == [] and not (tmp_path / "log.jsonl").exists()
    assert log.clear() == 0


def test_bad_lines_and_a_missing_path_do_no_harm(tmp_path):
    p = tmp_path / "log.jsonl"
    p.write_text('not json\n{"question": "ok"}\n', encoding="utf-8")
    assert [e["question"] for e in RagLog(p).read()] == ["ok"]
    nothing = RagLog(None)
    nothing.add(question="x")
    assert nothing.read() == [] and nothing.clear() == 0


async def test_each_message_leaves_one_log_line(encoder, tmp_path):
    kb = KnowledgeBase(index=HybridIndex(encoder=encoder, reranker=FakeReranker()), llm=ScriptedLLM(routes=[{"route": "question"}]),
                       data_dir=tmp_path, abstain_threshold=-1.0, mode="ladder")
    kb.ingest(DOC, "g.txt")
    await kb.query("right to erasure of personal data")
    await kb.query("volcano eruption basalt")
    ok, off = [json.loads(line) for line in (tmp_path / "rag_log.jsonl").read_text().splitlines()]
    assert ok["mode"] == "ladder" and ok["steps"] == ["search"] and ok["abstained"] is False and ok["llm_calls"] == 2
    assert off["steps"] == ["search", "rewrite"] and off["total_ms"] >= 0 and isinstance(off["best_score"], float)


def test_log_endpoints_list_and_clear(encoder, tmp_path, monkeypatch):
    async def llm(messages, **_):
        return "Personal data must be erased without undue delay [1]."
    kb = KnowledgeBase(index=HybridIndex(encoder=encoder, reranker=FakeReranker()), llm=llm, data_dir=tmp_path,
                       abstain_threshold=-1.0)
    monkeypatch.setattr(ragmod, "_kb", kb)
    c = TestClient(main.app)
    c.post("/api/rag/ingest", json={"content": DOC, "source_name": "g.txt"})
    r = c.post("/api/rag/query", json={"query": "right to erasure of personal data"}).json()
    assert r["steps"] == ["search"] and r["llm_calls"] >= 1 and r["sources"][0]["kind"] == "text"
    entries = c.get("/api/rag/log").json()["entries"]
    assert len(entries) == 1 and entries[0]["route"] == "question"
    assert c.delete("/api/rag/log").json() == {"cleared": 1}
    assert c.get("/api/rag/log").json()["entries"] == []
    assert c.get("/api/rag/log", params={"limit": 0}).status_code == 422


@pytest.mark.parametrize("mode", ["summaries", "both"])
async def test_upload_writes_summaries_in_the_background_only_for_summary_modes(encoder, tmp_path, monkeypatch, mode):
    import asyncio
    long = " ".join(f"Part {i} explains topic{i} and how alpha{i} relates to beta{i} in this long handbook." for i in range(130))

    async def llm(messages, **_):
        return "A SUMMARY"
    kb = KnowledgeBase(index=HybridIndex(encoder=encoder, reranker=FakeReranker()), llm=llm, data_dir=tmp_path, mode=mode)
    kb.ingest(long, "h")
    main._summarise_in_background(kb, "h")
    await asyncio.gather(*list(main._background))
    assert any(m.get("kind") == "summary" for m in kb.index.metas)

    plain = KnowledgeBase(index=HybridIndex(encoder=encoder, reranker=FakeReranker()), llm=llm, data_dir=None, mode="ladder")
    plain.ingest(long, "h")
    main._summarise_in_background(plain, "h")
    assert not main._background and not any(m.get("kind") == "summary" for m in plain.index.metas)
