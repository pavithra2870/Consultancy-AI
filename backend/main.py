"""
main.py — NEXUS API.

Modules: Knowledge RAG · Compliance · Due Diligence · Knowledge Graph · Evals
"""
from __future__ import annotations

import asyncio
import logging
import os
import time
from contextlib import asynccontextmanager
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

import llm_client  # noqa: E402
from file_extract import UnsupportedFile, extract_text  # noqa: E402
from agents.diligence_agent import run_diligence_analysis  # noqa: E402
from diligence_store import get_run_store  # noqa: E402
from agents.compliance_checker import run_compliance_check  # noqa: E402
from compliance_store import get_compliance_store  # noqa: E402
from agents.knowledge_graph import get_store  # noqa: E402
from agents.rag_engine import get_kb  # noqa: E402
from evals import runner as eval_runner  # noqa: E402
from models.schemas import (  # noqa: E402
    ComplianceRequest, ComplianceResponse, DiligenceResponse, EvalRunRequest,
    KGAskRequest, KGBuildRequest, KGBuildResponse, KGFromKBRequest, KGGraphResponse, KGPathResponse,
    RagIngestRequest, RagIngestResponse, RagLogResponse, RagMemoryResponse, RagQueryRequest, RagQueryResponse,
    RagResetResponse, RagStatsResponse,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
logger = logging.getLogger("nexus")


@asynccontextmanager
async def lifespan(app: FastAPI):
    def warm():
        from nlp_engine import _get_bi_encoder, _get_nlp
        from retrieval.models import get_reranker
        _get_nlp(); _get_bi_encoder(); get_reranker()
    logger.info("Warming models…")
    await asyncio.to_thread(warm)
    logger.info("Ready.")
    yield


app = FastAPI(title="NEXUS", version="2.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(","),
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)


@app.middleware("http")
async def timing(request: Request, call_next):
    t0 = time.time()
    response = await call_next(request)
    response.headers["X-Processing-Time-Ms"] = str(round((time.time() - t0) * 1000, 1))
    return response


@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):
    logger.error("Unhandled error on %s: %s", request.url.path, exc, exc_info=True)
    return JSONResponse(status_code=500, content={"detail": f"{type(exc).__name__}: {str(exc)[:200]}"})


@app.get("/api/health", tags=["Meta"])
async def health():
    return {"status": "online", "version": app.version, "ollama": await llm_client.check_ollama_health(),
            "modules": ["rag", "compliance", "diligence", "knowledge-graph", "evals"]}


# ── Knowledge RAG ─────────────────────────────────────────────────────────────

@app.post("/api/rag/query", response_model=RagQueryResponse, tags=["RAG"])
async def rag_query(req: RagQueryRequest):
    return await get_kb().query(req.query, req.session_id, req.top_k)


@app.get("/api/rag/memory", response_model=RagMemoryResponse, tags=["RAG"])
async def rag_memory(session_id: str = "ui"):
    """Saved chat memory for a session (what the chat page shows after a reload)."""
    s = get_kb().memory.get(session_id)
    return {"session_id": session_id, "summary": s["summary"], "turns": s["turns"], "archived": len(s["archive"])}


@app.delete("/api/rag/memory", response_model=RagResetResponse, tags=["RAG"])
async def rag_reset_memory(session_id: Optional[str] = None):
    """Delete chat memory: one session, or every session when no id is given. Documents are not touched."""
    return {"cleared_sessions": get_kb().reset_memory(session_id)}


_background: set = set()                          # keeps references so running tasks are not garbage-collected


def _summarise_in_background(kb, source: str) -> None:
    """When RAG_MODE uses summaries, write them after the upload returns. Questions work on the text meanwhile."""
    if not kb.summaries:
        return

    async def run():
        try:
            n = await kb.add_summaries(source)
            logger.info("Indexed %d summaries for %s", n, source)
        except Exception:
            logger.exception("Summaries failed for %s", source)

    task = asyncio.create_task(run())
    _background.add(task)
    task.add_done_callback(_background.discard)


@app.get("/api/rag/log", response_model=RagLogResponse, tags=["RAG"])
async def rag_log(limit: int = Query(default=100, ge=1, le=500)):
    """What the chat did for recent messages (newest first). Holds the first 200 characters of each question."""
    return {"entries": get_kb().log.read(limit)}


@app.delete("/api/rag/log", tags=["RAG"])
async def rag_log_clear():
    return {"cleared": get_kb().log.clear()}


@app.post("/api/rag/ingest", response_model=RagIngestResponse, tags=["RAG"])
async def rag_ingest(req: RagIngestRequest):
    kb = get_kb()
    n = await asyncio.to_thread(kb.ingest, req.content, req.source_name)
    _summarise_in_background(kb, req.source_name)
    return {"chunks_added": n, "source_name": req.source_name,
            "message": f"Added {n} chunks." if n else "Source unchanged — nothing to add."}


@app.post("/api/rag/ingest/file", response_model=RagIngestResponse, tags=["RAG"])
async def rag_ingest_file(file: UploadFile = File(...), source_name: str = Form(default="")):
    name = source_name or file.filename or "uploaded"
    raw = await file.read()
    try:
        content = await asyncio.to_thread(extract_text, file.filename or "", raw)
    except UnsupportedFile as e:
        raise HTTPException(415, str(e))
    if not content.strip():
        raise HTTPException(422, "No extractable text in file")
    kb = get_kb()
    n = await asyncio.to_thread(kb.ingest, content, name)
    _summarise_in_background(kb, name)
    return {"chunks_added": n, "source_name": name, "message": f"Added {n} chunks from '{name}'."}


@app.get("/api/rag/stats", response_model=RagStatsResponse, tags=["RAG"])
async def rag_stats():
    return get_kb().stats()


@app.delete("/api/rag/source/{name}", tags=["RAG"])
async def rag_delete(name: str):
    return {"removed_chunks": await asyncio.to_thread(get_kb().delete_source, name)}


# ── Compliance / Diligence ────────────────────────────────────────────────────

async def _compliance_run(text: str, regulations: list, filename: str) -> dict:
    result = await run_compliance_check(text, regulations)
    try:
        result["run_id"] = get_compliance_store().save(filename, ", ".join(regulations), result)["id"]
    except Exception as e:                # a full disk must not lose the check the user just waited for
        logger.error("Could not save the compliance run: %s", e)
    return result


@app.post("/api/compliance-check", response_model=ComplianceResponse, tags=["Agents"])
async def compliance(req: ComplianceRequest):
    return await _compliance_run(req.document, req.regulations, "Pasted text")


@app.post("/api/compliance-check/file", response_model=ComplianceResponse, tags=["Agents"])
async def compliance_file(file: UploadFile = File(...), regulations: str = Form(default="GDPR,CCPA")):
    try:
        text = await asyncio.to_thread(extract_text, file.filename or "", await file.read())
    except UnsupportedFile as e:
        raise HTTPException(415, str(e))
    if len(text.strip()) < 20:
        raise HTTPException(422, "No extractable text in file (scanned PDFs are not supported here)")
    regs = [r.strip().upper() for r in regulations.split(",") if r.strip()]
    try:
        req = ComplianceRequest(document=text, regulations=regs)
    except ValueError as e:
        raise HTTPException(422, str(e))
    return await _compliance_run(req.document, req.regulations, file.filename or "policy")


@app.get("/api/compliance/runs", tags=["Agents"])
async def compliance_runs():
    return get_compliance_store().list()


@app.get("/api/compliance/runs/{run_id}", tags=["Agents"])
async def compliance_run(run_id: str):
    rec = get_compliance_store().get(run_id)
    if rec is None:
        raise HTTPException(404, "Run not found")
    return rec


@app.delete("/api/compliance/runs/{run_id}", tags=["Agents"])
async def compliance_run_delete(run_id: str):
    if not get_compliance_store().delete(run_id):
        raise HTTPException(404, "Run not found")
    return {"deleted": run_id}


@app.post("/api/diligence/analyze", response_model=DiligenceResponse, tags=["Agents"])
async def diligence(file: UploadFile = File(...), query: str = Form(default="Identify key financial risks and obligations")):
    result = await run_diligence_analysis(await file.read(), query)
    try:
        result["run_id"] = get_run_store().save(file.filename or "", query, result)["id"]
    except Exception as e:                # a full disk must not lose the analysis the user just waited for
        logger.error("Could not save the diligence run: %s", e)
    return result


@app.get("/api/diligence/runs", tags=["Agents"])
async def diligence_runs():
    return get_run_store().list()


@app.get("/api/diligence/runs/{run_id}", tags=["Agents"])
async def diligence_run(run_id: str):
    rec = get_run_store().get(run_id)
    if rec is None:
        raise HTTPException(404, "Run not found")
    return rec


@app.delete("/api/diligence/runs/{run_id}", tags=["Agents"])
async def diligence_run_delete(run_id: str):
    if not get_run_store().delete(run_id):
        raise HTTPException(404, "Run not found")
    return {"deleted": run_id}


# ── Knowledge Graph ───────────────────────────────────────────────────────────

def _graph_or_404(graph_id: str):
    kg = get_store().get(graph_id)
    if kg is None:
        raise HTTPException(404, f"Graph '{graph_id}' not found")
    return kg


@app.post("/api/kg/build", response_model=KGBuildResponse, tags=["Knowledge Graph"])
async def kg_build(req: KGBuildRequest):
    store = get_store()
    if req.reset:
        store.delete(req.graph_id)
    kg = store.get(req.graph_id, create=True)
    build = await asyncio.to_thread(kg.add_text, req.text, req.doc_id)
    store.save(kg)
    return {"stats": kg.stats(), "build": build, "graph": kg.subgraph_json()}


@app.post("/api/kg/build-from-kb", response_model=KGBuildResponse, tags=["Knowledge Graph"])
async def kg_build_from_kb(req: KGFromKBRequest):
    """Build a graph over everything in the RAG knowledge base (per source document)."""
    kb = get_kb()
    if not len(kb.index):
        raise HTTPException(422, "Knowledge base is empty — ingest documents first")
    store = get_store()
    if req.reset:
        store.delete(req.graph_id)
    kg = store.get(req.graph_id, create=True)
    by_source: dict[str, list[str]] = {}
    for text, meta in zip(kb.index.texts, kb.index.metas):
        by_source.setdefault(meta.get("source", "?"), []).append(text)

    def build():
        total = {"triples": 0, "new_edges": 0}
        for src, chunks in by_source.items():
            r = kg.add_document("\n".join(chunks), src)
            total["triples"] += r["triples"]; total["new_edges"] += r["new_edges"]
        return total
    build_stats = await asyncio.to_thread(build)
    store.save(kg)
    return {"stats": kg.stats(), "build": build_stats, "graph": kg.subgraph_json()}


@app.get("/api/kg", tags=["Knowledge Graph"])
async def kg_list():
    return get_store().list()


def _csv_set(v: str) -> Optional[set]:
    return {x.strip().upper() for x in v.split(",") if x.strip()} or None


@app.get("/api/kg/{graph_id}", response_model=KGGraphResponse, tags=["Knowledge Graph"])
async def kg_get(graph_id: str, types: str = "", categories: str = "", doc: str = "", min_support: int = Query(1, ge=1)):
    return _graph_or_404(graph_id).subgraph_json(types=_csv_set(types), categories=_csv_set(categories),
                                                 doc=doc or None, min_support=min_support)


@app.get("/api/kg/{graph_id}/facets", tags=["Knowledge Graph"])
async def kg_facets(graph_id: str):
    return _graph_or_404(graph_id).facets()


@app.post("/api/kg/{graph_id}/documents", tags=["Knowledge Graph"])
async def kg_add_documents(graph_id: str, files: list[UploadFile] = File(...)):
    """Add files to a workspace. Re-uploading a file replaces its earlier contribution."""
    store = get_store()
    kg = store.get(graph_id, create=True)
    results, skipped = [], []
    for f in files:
        name = f.filename or "uploaded"
        try:
            text = await asyncio.to_thread(extract_text, name, await f.read())
        except UnsupportedFile as e:
            skipped.append({"doc": name, "reason": str(e)}); continue
        if len(text.strip()) < 20:
            skipped.append({"doc": name, "reason": "no extractable text"}); continue
        r = await asyncio.to_thread(kg.add_document, text, name)
        results.append({"doc": name, **r})
    if not results:
        raise HTTPException(415 if skipped else 422, "; ".join(f"{s['doc']}: {s['reason']}" for s in skipped) or "No files")
    store.save(kg)
    return {"results": results, "skipped": skipped, "stats": kg.stats(), "changes": kg.changes(results[-1]["doc"]),
            "graph": kg.subgraph_json()}


@app.get("/api/kg/{graph_id}/documents", tags=["Knowledge Graph"])
async def kg_documents(graph_id: str):
    return _graph_or_404(graph_id).documents()


@app.delete("/api/kg/{graph_id}/documents/{doc_id}", tags=["Knowledge Graph"])
async def kg_remove_document(graph_id: str, doc_id: str):
    kg = _graph_or_404(graph_id)
    if not kg.remove_document(doc_id):
        raise HTTPException(404, f"Document '{doc_id}' not in graph")
    get_store().save(kg)
    return {"stats": kg.stats(), "graph": kg.subgraph_json()}


@app.get("/api/kg/{graph_id}/entity", tags=["Knowledge Graph"])
async def kg_entity(graph_id: str, name: str):
    out = _graph_or_404(graph_id).profile(name)
    if out is None:
        raise HTTPException(404, f"Entity '{name}' not in graph")
    return out


@app.get("/api/kg/{graph_id}/deals", tags=["Knowledge Graph"])
async def kg_deals(graph_id: str, category: str = "", doc: str = ""):
    return _graph_or_404(graph_id).deals(category.upper() or None, doc or None)


@app.get("/api/kg/{graph_id}/changes", tags=["Knowledge Graph"])
async def kg_changes(graph_id: str, doc: str = ""):
    return _graph_or_404(graph_id).changes(doc or None)


@app.post("/api/kg/{graph_id}/ask", tags=["Knowledge Graph"])
async def kg_ask(graph_id: str, req: KGAskRequest):
    """Answer from graph facts (deterministic, with sources) plus the closest RAG passages."""
    out = _graph_or_404(graph_id).ask(req.question)
    out["passages"] = []
    kb = get_kb()
    if req.with_passages and len(kb.index):
        hits = await asyncio.to_thread(kb.retrieve, req.question, 3)
        out["passages"] = [{"source": h.get("source", "?"), "text": h["text"], "score": round(float(h.get("score", 0.0)), 3)} for h in hits]
    return out


@app.get("/api/kg/{graph_id}/export", tags=["Knowledge Graph"])
async def kg_export(graph_id: str, format: str = Query("csv", pattern="^(csv|graphml)$")):
    kg = _graph_or_404(graph_id)
    if format == "csv":
        body, media = kg.export_csv(), "text/csv"
    else:
        body, media = kg.export_graphml(), "application/xml"
    return Response(body, media_type=media, headers={"Content-Disposition": f'attachment; filename="{graph_id}.{format}"'})


@app.get("/api/kg/{graph_id}/search", tags=["Knowledge Graph"])
async def kg_search(graph_id: str, q: str = Query(..., min_length=1)):
    return _graph_or_404(graph_id).search(q)


@app.get("/api/kg/{graph_id}/neighbors", response_model=KGGraphResponse, tags=["Knowledge Graph"])
async def kg_neighbors(graph_id: str, entity: str, depth: int = Query(1, ge=1, le=3)):
    out = _graph_or_404(graph_id).neighbors(entity, depth)
    if out is None:
        raise HTTPException(404, f"Entity '{entity}' not in graph")
    return out


@app.get("/api/kg/{graph_id}/path", response_model=KGPathResponse, tags=["Knowledge Graph"])
async def kg_path(graph_id: str, source: str, target: str):
    out = _graph_or_404(graph_id).shortest_path(source, target)
    if out is None:
        raise HTTPException(404, "Source or target entity not in graph")
    return out


@app.delete("/api/kg/{graph_id}", tags=["Knowledge Graph"])
async def kg_delete(graph_id: str):
    return {"deleted": get_store().delete(graph_id)}


# ── Evals ─────────────────────────────────────────────────────────────────────

@app.get("/api/evals", tags=["Evals"])
async def evals_results():
    return {"suites": eval_runner.load_results(), "available": eval_runner.available(), "status": eval_runner.status()}


@app.post("/api/evals/run", tags=["Evals"])
async def evals_run(req: EvalRunRequest):
    if not eval_runner.start(req.suites or None, req.limit):
        raise HTTPException(409, "An eval run is already in progress")
    return eval_runner.status()


@app.get("/api/evals/status", tags=["Evals"])
async def evals_status():
    return eval_runner.status()
