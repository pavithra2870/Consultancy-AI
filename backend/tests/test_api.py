"""API contract tests: real routing + validation + schemas, with fake encoder / LLM (no model downloads)."""
import pytest
from fastapi.testclient import TestClient

import agents.knowledge_graph as kgmod
import agents.rag_engine as ragmod
import compliance_store
import diligence_store
import main
from agents.knowledge_graph import GraphStore
from agents.rag_engine import KnowledgeBase
from retrieval import HybridIndex
from tests.conftest import FakeEncoder, FakeReranker

DOC = ("The data subject shall have the right to erasure of personal data without undue delay. "
       "Apple acquired Beats Electronics in 2014. Tim Cook, CEO of Apple, announced the deal. ") * 3


@pytest.fixture
def client(monkeypatch, tmp_path):
    async def llm(messages, **_):
        return "Personal data must be erased without undue delay [1]."
    kb = KnowledgeBase(index=HybridIndex(encoder=FakeEncoder(), reranker=FakeReranker()), llm=llm,
                       data_dir=None, abstain_threshold=-1.0)
    monkeypatch.setattr(ragmod, "_kb", kb)
    monkeypatch.setattr(kgmod, "_store", GraphStore(tmp_path))
    monkeypatch.setattr(diligence_store, "_store", diligence_store.RunStore(tmp_path / "runs"))
    monkeypatch.setattr(compliance_store, "_store",
                        diligence_store.RunStore(tmp_path / "cruns", summarise=compliance_store._summary))

    async def offline():
        return {"status": "offline", "models": [], "current_model": "test"}
    monkeypatch.setattr(main.llm_client, "check_ollama_health", offline)
    return TestClient(main.app)          # no `with`: lifespan (model warm-up) is skipped


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json()["ollama"]["status"] == "offline"
    assert "X-Processing-Time-Ms" in r.headers


def test_rag_flow(client):
    r = client.post("/api/rag/ingest", json={"content": DOC, "source_name": "policy.txt"})
    assert r.status_code == 200 and r.json()["chunks_added"] > 0
    assert client.post("/api/rag/ingest", json={"content": DOC, "source_name": "policy.txt"}).json()["chunks_added"] == 0
    assert client.get("/api/rag/stats").json()["sources"] == ["policy.txt"]

    q = client.post("/api/rag/query", json={"query": "right to erasure of personal data", "top_k": 3}).json()
    assert q["cited"] == [1] and q["sources"][0]["source"] == "policy.txt" and not q["abstained"]

    off = client.post("/api/rag/query", json={"query": "volcano basalt eruption"}).json()
    assert off["abstained"]
    assert client.delete("/api/rag/source/policy.txt").json()["removed_chunks"] > 0


def test_rag_query_reports_the_route_and_memory_endpoints_work(client):
    client.post("/api/rag/ingest", json={"content": DOC, "source_name": "policy.txt"})
    q = client.post("/api/rag/query", json={"query": "right to erasure of personal data", "session_id": "t1"}).json()
    assert q["route"] == "question" and q["parts"] == [] and q["rewritten"] is None and "route_ms" in q
    assert "smalltalk" not in q and "overview" not in q

    m = client.get("/api/rag/memory", params={"session_id": "t1"}).json()
    assert m["session_id"] == "t1" and [t["q"] for t in m["turns"]] == ["right to erasure of personal data"]
    assert client.get("/api/rag/memory", params={"session_id": "nobody"}).json()["turns"] == []

    assert client.delete("/api/rag/memory", params={"session_id": "t1"}).json() == {"cleared_sessions": 1}
    assert client.get("/api/rag/memory", params={"session_id": "t1"}).json()["turns"] == []
    client.post("/api/rag/query", json={"query": "right to erasure of personal data", "session_id": "a"})
    client.post("/api/rag/query", json={"query": "right to erasure of personal data", "session_id": "b"})
    assert client.delete("/api/rag/memory").json()["cleared_sessions"] >= 2                      # no id = clear all
    assert client.get("/api/rag/stats").json()["sources"] == ["policy.txt"]                       # documents stay


def test_rag_file_ingest(client):
    r = client.post("/api/rag/ingest/file", files={"file": ("notes.txt", DOC.encode(), "text/plain")})
    assert r.status_code == 200 and r.json()["source_name"] == "notes.txt"
    empty = client.post("/api/rag/ingest/file", files={"file": ("e.txt", b"   ", "text/plain")})
    assert empty.status_code == 422


@pytest.mark.parametrize("path,body", [
    ("/api/rag/query", {"query": ""}),                                   # empty
    ("/api/compliance-check", {"document": "short"}),
    ("/api/compliance-check", {"document": "A valid long enough document.", "regulations": ["SOX"]}),
    ("/api/compliance-check", {"document": "A valid long enough document.", "regulations": ["HIPAA"]}),
    ("/api/compliance-check", {"document": "A valid long enough document.", "regulations": []}),
    ("/api/kg/build", {"text": "tiny"}),
])
def test_validation_errors(client, path, body):
    assert client.post(path, json=body).status_code == 422


def test_kg_flow(client):
    b = client.post("/api/kg/build", json={"text": DOC, "graph_id": "demo"}).json()
    assert b["stats"]["nodes"] >= 3 and b["build"]["triples"] >= 1
    assert any(n["id"] == "apple" for n in b["graph"]["nodes"])

    nb = client.get("/api/kg/demo/neighbors", params={"entity": "Apple"}).json()
    assert nb["focus"] == "apple" and len(nb["nodes"]) >= 2
    assert client.get("/api/kg/demo/search", params={"q": "cook"}).json()[0]["id"] == "tim cook"
    path = client.get("/api/kg/demo/path", params={"source": "Tim Cook", "target": "Beats"}).json()
    assert path["hops"] == 2 and path["path"][0] == "tim cook"

    assert client.get("/api/kg/demo/neighbors", params={"entity": "Nobody"}).status_code == 404
    assert client.get("/api/kg/missing").status_code == 404
    assert [g["graph_id"] for g in client.get("/api/kg").json()] == ["demo"]
    assert client.delete("/api/kg/demo").json()["deleted"] is True


def test_kg_build_from_kb(client):
    assert client.post("/api/kg/build-from-kb", json={}).status_code == 422       # empty KB
    client.post("/api/rag/ingest", json={"content": DOC, "source_name": "d1"})
    r = client.post("/api/kg/build-from-kb", json={"graph_id": "kb"})
    assert r.status_code == 200 and r.json()["stats"]["documents"] == 1


def test_evals_listing(client):
    j = client.get("/api/evals").json()
    assert {"suites", "available", "status"} <= set(j)
    assert {"rag_squad", "compliance", "kg"} <= {s["suite"] for s in j["available"]}


def _fake_compliance(counts=(1, 0, 13)):
    async def run(text, regulations):
        disclosed, unclear, not_found = counts
        item = {"id": "gdpr.controller", "key": "controller", "regulation": "GDPR", "title": "Controller identity",
                "citation": "GDPR Art 13(1)(a)", "requirement": "r", "status": "disclosed", "quote": "Acme is the controller",
                "found_by": "first read", "checks": {"a": "yes", "b": "true"}}
        return {"regulations": [{"regulation": r, "name": r, "items": [item], "disclosed": disclosed, "unclear": unclear,
                                 "not_found": not_found, "error": ""} for r in regulations],
                "document_chars": len(text), "truncated": False, "processing_time_ms": 1.0}
    return run


def test_upload_endpoints(client, monkeypatch):
    monkeypatch.setattr(main, "run_compliance_check", _fake_compliance())
    ok = client.post("/api/compliance-check/file", files={"file": ("p.txt", DOC.encode(), "text/plain")},
                     data={"regulations": "GDPR"})
    assert ok.status_code == 200 and ok.json()["regulations"][0]["regulation"] == "GDPR" and ok.json()["run_id"]
    assert client.post("/api/compliance-check/file", files={"file": ("p.docx", b"x", "application/zip")}).status_code == 415
    assert client.post("/api/compliance-check/file", files={"file": ("p.txt", b"hi", "text/plain")}).status_code == 422
    assert client.post("/api/compliance-check/file", files={"file": ("p.txt", DOC.encode(), "text/plain")},
                       data={"regulations": "HIPAA"}).status_code == 422


def test_every_compliance_check_is_saved_and_can_be_opened_and_deleted(client, monkeypatch):
    monkeypatch.setattr(main, "run_compliance_check", _fake_compliance())
    assert client.get("/api/compliance/runs").json() == []
    first = client.post("/api/compliance-check", json={"document": DOC, "regulations": ["GDPR"]}).json()
    second = client.post("/api/compliance-check/file", files={"file": ("acme.txt", DOC.encode(), "text/plain")}).json()
    assert first["run_id"] and second["run_id"] and first["run_id"] != second["run_id"]

    runs = client.get("/api/compliance/runs").json()
    assert [r["filename"] for r in runs] == ["acme.txt", "Pasted text"]                 # newest first
    assert [x["regulation"] for x in runs[0]["regulations"]] == ["GDPR", "CCPA"] and runs[1]["query"] == "GDPR"

    full = client.get(f"/api/compliance/runs/{first['run_id']}").json()
    assert full["filename"] == "Pasted text" and full["result"]["regulations"][0]["items"][0]["quote"] == "Acme is the controller"
    assert client.delete(f"/api/compliance/runs/{first['run_id']}").status_code == 200
    assert client.get(f"/api/compliance/runs/{first['run_id']}").status_code == 404
    assert client.delete(f"/api/compliance/runs/{first['run_id']}").status_code == 404
    assert client.get("/api/compliance/runs/..%2F..%2Fmain").status_code == 404


def _fake_diligence(verdict="Caution"):
    async def run(file_bytes, query):
        return {"summary": "s", "financial_highlights": [], "extracted_entities": {}, "ner_entities": [],
                "risks": [{"risk": "r"}], "verdict": verdict, "verdict_reasoning": "", "worst_case_scenario": "w",
                "confidence_score": 0.5, "rag_context": [], "processing_time_ms": 1.0, "risk_counts": {}}
    return run


def test_every_diligence_run_is_saved_and_can_be_opened_and_deleted(client, monkeypatch):
    monkeypatch.setattr(main, "run_diligence_analysis", _fake_diligence())
    assert client.get("/api/diligence/runs").json() == []
    first = client.post("/api/diligence/analyze", files={"file": ("telkonet.pdf", b"%PDF", "application/pdf")},
                        data={"query": "going concern"}).json()
    monkeypatch.setattr(main, "run_diligence_analysis", _fake_diligence("Decline"))
    second = client.post("/api/diligence/analyze", files={"file": ("chefs.pdf", b"%PDF", "application/pdf")}).json()
    assert first["run_id"] and second["run_id"] and first["run_id"] != second["run_id"]

    runs = client.get("/api/diligence/runs").json()
    assert [r["filename"] for r in runs] == ["chefs.pdf", "telkonet.pdf"]            # newest first
    assert runs[1]["query"] == "going concern" and runs[0]["verdict"] == "Decline" and runs[0]["risks"] == 1

    full = client.get(f"/api/diligence/runs/{first['run_id']}").json()
    assert full["filename"] == "telkonet.pdf" and full["result"]["summary"] == "s" and full["result"]["risks"] == [{"risk": "r"}]

    assert client.delete(f"/api/diligence/runs/{first['run_id']}").status_code == 200
    assert [r["filename"] for r in client.get("/api/diligence/runs").json()] == ["chefs.pdf"]
    assert client.get(f"/api/diligence/runs/{first['run_id']}").status_code == 404
    assert client.delete(f"/api/diligence/runs/{first['run_id']}").status_code == 404


def test_a_diligence_run_id_cannot_reach_other_files(client):
    assert client.get("/api/diligence/runs/..%2F..%2Fmain").status_code == 404
    assert client.delete("/api/diligence/runs/not-an-id").status_code == 404


def test_an_analysis_survives_a_failed_save(client, monkeypatch):
    monkeypatch.setattr(main, "run_diligence_analysis", _fake_diligence())

    def broken(*a, **k):
        raise OSError("disk full")
    monkeypatch.setattr(diligence_store.RunStore, "save", broken)
    r = client.post("/api/diligence/analyze", files={"file": ("a.pdf", b"%PDF", "application/pdf")})
    assert r.status_code == 200 and r.json()["verdict"] == "Caution" and r.json()["run_id"] == ""
