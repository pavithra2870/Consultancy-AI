"""
Which model should run the document chat? Same questions, same documents, same index as rag_modes.

Two parts, each for a list of models:
  routing   Does the router send a document question to the documents? One router call per question.
            An answerable question (specific or whole-document) is routed right if it is NOT sent to the chat route
            (chat never searches the documents). Unanswerable questions have no required route.
  full      The whole chat in mode "both" on every question: scores, refusals, latency, and the route taken.

Models are "nvidia" (the hosted model) or the name of an Ollama model. Summaries come from the index cached by
rag_modes, so only the routing and answering model differ between rows.

  RAG_EVAL_ROUTING_MODELS="gemma3:4b,phi4-mini:latest,nvidia"   (default)
  RAG_EVAL_FULL_MODELS="gemma3:4b,nvidia"                        (default; empty = skip)
  python -m evals.runner rag_models [--limit N]
"""
from __future__ import annotations

import asyncio
import json
import os
import time
from contextlib import contextmanager

import llm_client
from agents.rag_engine import KnowledgeBase
from agents.router import route_message
from evals.metrics import mean, percentile
from evals.suites import rag_modes as rm

REPORT = rm.HERE / "results" / "rag_models.md"
WHOLE_ROUTES = ("overview", "multi_part")


def _list(name: str, default: str) -> list[str]:
    return [m.strip() for m in os.getenv(name, default).split(",") if m.strip()]


@contextmanager
def use_model(name: str):
    """Point the whole chat (router and answers) at one model, then put the environment back."""
    keys = ("RAG_LLM", "OLLAMA_MODEL", "ROUTER_MODEL", "OLLAMA_TEMPERATURE", "OLLAMA_TIMEOUT")
    before = {k: os.environ.get(k) for k in keys}
    os.environ["OLLAMA_TEMPERATURE"] = "0.0"
    os.environ["OLLAMA_TIMEOUT"] = "400"
    if name == "nvidia":
        os.environ["RAG_LLM"] = "nvidia"
    else:
        os.environ.update(RAG_LLM="ollama", OLLAMA_MODEL=name, ROUTER_MODEL=name)
    try:
        yield
    finally:
        for k, v in before.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def routed_ok(q: dict, route: str) -> bool | None:
    """True/False for answerable questions (must reach the documents); None when no route is required."""
    return None if q["group"] == "unanswerable" else route != "chat"


async def routing_rows(qs: list[dict], docs: list[str]) -> list[dict]:
    rows = []
    for q in qs:
        t = time.time()
        d = await route_message(q["q"], llm_client.rag_chat, docs, model=llm_client.settings()["router_model"])
        rows.append({"id": q["id"], "group": q["group"], "route": d.route, "fallback": d.fallback,
                     "ok": routed_ok(q, d.route), "ms": (time.time() - t) * 1000})
        print(f"  route {q['id']} -> {d.route}{' (unusable output)' if d.fallback else ''}", flush=True)
    return rows


def routing_summary(rows: list[dict]) -> dict:
    ans = [r for r in rows if r["ok"] is not None]
    whole = [r for r in rows if r["group"] == "whole"]
    return {
        "answerable_sent_to_documents": round(mean(r["ok"] for r in ans), 3),
        "answerable_sent_to_chat": sum(1 for r in ans if not r["ok"]),
        "whole_doc_overview_route": round(mean(r["route"] in WHOLE_ROUTES for r in whole), 3),
        "unanswerable_sent_to_chat": sum(1 for r in rows if r["group"] == "unanswerable" and r["route"] == "chat"),
        "unusable_router_output": sum(r["fallback"] for r in rows),
        "route_p50_s": round(percentile([r["ms"] for r in rows], 50) / 1000, 1),
        "route_p90_s": round(percentile([r["ms"] for r in rows], 90) / 1000, 1),
    }


async def full_rows(qs: list[dict], index) -> list[dict]:
    kb = KnowledgeBase(index=index, llm=llm_client.rag_chat, data_dir=None, mode="both", use_router=True)
    rows = []
    for q in qs:
        res = await kb.query(q["q"], session_id="eval", top_k=5)
        kb.reset_memory()
        row = rm.score(q, res)
        row["answer_route"] = res["route"]
        rows.append(row)
        print(f"  full {q['id']} route={res['route']} {row['steps']} {round(row['ms'] / 1000, 1)}s correct={row['correct']}", flush=True)
    return rows


def answers_table(qs: list[dict], full: dict) -> list[dict]:
    """Every question with each model's answer and verdict, for the Evaluations page."""
    out = []
    for q in qs:
        variants = []
        for m, rows in full.items():
            r = next(x for x in rows if x["id"] == q["id"])
            variants.append({"name": m, "answer": r["answer"][:500], "refused": r["refused"], "coverage": r["coverage"], "correct": r["correct"],
                             "route": r["answer_route"], "steps": r["steps"], "s": round(r["ms"] / 1000, 1)})
        out.append({"id": q["id"], "group": q["group"], "q": q["q"], "variants": variants})
    return out


async def _run(limit) -> dict:
    docs, qs = rm.load_questions(limit)
    builder, info = await rm.build(docs)                      # cached: no model calls
    routing_models = _list("RAG_EVAL_ROUTING_MODELS", "gemma3:4b,phi4-mini:latest,nvidia")
    full_models = _list("RAG_EVAL_FULL_MODELS", "gemma3:4b,nvidia")
    routing, full = {}, {}
    for m in routing_models:
        print(f"[routing] {m}", flush=True)
        with use_model(m):
            routing[m] = await routing_rows(qs, docs)
    for m in full_models:
        print(f"[full] {m}", flush=True)
        with use_model(m):
            full[m] = await full_rows(qs, builder.index)

    r_table = [{"model": m, **routing_summary(rs)} for m, rs in routing.items()]
    f_table = [{"model": m, **rm.summarise(rs), "routed_to_chat": sum(1 for r in rs if r["answer_route"] == "chat")}
               for m, rs in full.items()]
    per_q = []
    for q in qs:
        row = {"id": q["id"], "group": q["group"], "q": q["q"]}
        for m, rs in routing.items():
            row[f"route {m}"] = next(r["route"] for r in rs if r["id"] == q["id"])
        for m, rs in full.items():
            x = next(r for r in rs if r["id"] == q["id"])
            row[f"answer {m}"] = f"{'refused' if x['refused'] else x['coverage'] if x['coverage'] is not None else 'answered'} {round(x['ms'] / 1000, 1)}s"
        per_q.append(row)
    detail = {"routing": routing, "full": full}
    (rm.CACHE / "last_models.json").write_text(json.dumps(detail, indent=1, ensure_ascii=False), encoding="utf-8")
    write_report(r_table, f_table, per_q, full, qs)
    counts = ", ".join(g + " " + str(sum(1 for q in qs if q["group"] == g)) for g in ("specific", "whole", "unanswerable"))
    return {
        "dataset": f"{len(docs)} PDFs, {len(qs)} questions ({counts}); summaries from the hosted model, shared by every row",
        "n": len(qs),
        "metrics": {"routing_models": ", ".join(routing_models), "full_models": ", ".join(full_models), "mode": "both"},
        "tables": {"routing": r_table, "full_run_both_mode": f_table, "per_question": per_q, "answers": answers_table(qs, full)},
        "notes": ["Routing is judged only on answerable questions: sent to the chat route = wrong, because chat never searches the documents.",
                  "One run per model at temperature 0; a gap of a few points on this many questions is noise.",
                  "The summaries were written by the hosted model, so a local model looks slightly better here than with its own summaries."],
    }


def write_report(r_table, f_table, per_q, full, qs) -> None:
    L = ["# Which model runs the chat: results", "",
         "## Routing (one router call per question)", "",
         "| model | answerable sent to documents | answerable sent to chat | whole-doc to overview/multi | unanswerable sent to chat | unusable output | p50 s | p90 s |",
         "|---|---|---|---|---|---|---|---|"]
    for r in r_table:
        L.append(f"| {r['model']} | {r['answerable_sent_to_documents']} | {r['answerable_sent_to_chat']} | {r['whole_doc_overview_route']} | "
                 f"{r['unanswerable_sent_to_chat']} | {r['unusable_router_output']} | {r['route_p50_s']} | {r['route_p90_s']} |")
    L += ["", "## Whole chat, mode both, router on", "",
          "| model | specific facts | specific all-correct | whole-doc topics | whole-doc refused | unanswerable handled right | routed to chat | p50 s | p90 s | calls |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in f_table:
        L.append(f"| {r['model']} | {r['specific_facts']} | {r['specific_all_correct']} | {r['whole_topics']} | {r['whole_refused']} | "
                 f"{r['unanswerable_correct']} | {r['routed_to_chat']} | {r['latency_p50_s']} | {r['latency_p90_s']} | {r['model_calls_avg']} |")
    cols = [k for k in per_q[0] if k not in ("id", "group", "q")] if per_q else []
    L += ["", "## Per question", "", "| id | group | " + " | ".join(cols) + " |", "|---|---|" + "---|" * len(cols)]
    for p in per_q:
        L.append(f"| {p['id']} | {p['group']} | " + " | ".join(str(p[c]) for c in cols) + " |")
    by_id = {q["id"]: q for q in qs}
    for m, rs in full.items():
        L += ["", f"## Answers: {m}", ""]
        for r in rs:
            L.append(f"- **{r['id']}** {by_id[r['id']]['q']}  \n  route `{r['answer_route']}` · steps `{r['steps']}` · {round(r['ms'] / 1000, 1)}s · "
                     f"{'refused' if r['refused'] else 'answered'} · coverage {r['coverage']} · correct {r['correct']}  \n  > {r['answer'][:400]!r}")
    REPORT.write_text("\n".join(L), encoding="utf-8")


def run(limit=None) -> dict:
    llm_client._client = None                                 # the shared HTTP client belongs to one event loop
    return asyncio.run(_run(limit))
