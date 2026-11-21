"""
RAG modes compared on your own documents (evals/data/rag/*.pdf + questions.json).

Four modes, same index, same questions, same model:
  baseline   refuse when the first search finds nothing good
  ladder     rewrite + search again, then look across the document, before refusing
  summaries  section / chapter / document summaries are searched with the real text
  both       summaries + ladder

Three kinds of question:
  specific       a fact in one place. Scored by the share of required facts in the answer.
  whole          asks about the whole document ("key takeaways"). Scored by the share of required topics covered.
  unanswerable   not in the documents. Correct = refused (or said it is not stated). Anything else is a guess.

Questions run one at a time with every mode in turn, so slow moments of the model API hit all modes alike.
The built index (text + summaries) is cached in evals/results/rag_cache; delete that folder to rebuild it.

  python -m evals.runner rag_modes           (uses RAG_LLM from .env: nvidia or ollama)
  RAG_EVAL_ROUTER=both python -m evals.runner rag_modes     (also runs every mode with the router off)
"""
from __future__ import annotations

import asyncio
import json
import os
import time
from pathlib import Path

import llm_client
from agents.rag_engine import MODES, KnowledgeBase
from evals.metrics import mean, percentile
from file_extract import extract_text

HERE = Path(__file__).resolve().parent.parent
DATA = HERE / "data" / "rag"
CACHE = HERE / "results" / "rag_cache"
REPORT = HERE / "results" / "rag_modes.md"

GROUPS = ("specific", "whole", "topic", "scoped", "unanswerable")

NOT_STATED_PHRASES = (
    "not stated", "does not state", "doesn't state", "not mention", "does not mention", "doesn't mention",
    "no information", "not covered", "does not cover", "cannot answer", "can't answer", "not provided", "does not provide",
    "does not contain", "do not contain", "not specified", "does not specify", "does not say", "not found",
    "not discuss", "does not discuss", "not address", "does not address", "do not mention", "do not state",
    # the chat route declining a question that is not about the documents
    "only answer", "can only help", "not about the document", "ask me anything about", "don't have general",
    "do not have general", "outside the documents", "not related to the document", "not part of the document",
)


def norm(s: str) -> str:
    return " ".join(s.lower().replace("-", " ").replace("*", " ").split())


def has(answer: str, alt: str) -> bool:
    """Substring match; very short facts ('6', '5') must match a whole word so '16' does not count."""
    a, alt = norm(answer), norm(alt)
    if len(alt) <= 2:
        return alt in {w.strip(".,;:()[]\"'") for w in a.split()}
    return alt in a


def coverage(answer: str, must: list[list[str]]) -> float:
    return mean(any(has(answer, alt) for alt in group) for group in must)


def says_not_stated(answer: str) -> bool:
    a = answer.lower().replace("’", "'")
    return any(p in a for p in NOT_STATED_PHRASES)


# ── building the index once ───────────────────────────────────────────────────

async def build(docs: list[str]) -> tuple[KnowledgeBase, dict]:
    """Parse the PDFs with the same code the upload uses, index them, and write the summaries. Cached on disk."""
    CACHE.mkdir(parents=True, exist_ok=True)
    kb = KnowledgeBase(data_dir=CACHE, mode="both", llm=llm_client.rag_chat)
    info_file = CACHE / "build.json"
    info = json.loads(info_file.read_text(encoding="utf-8")) if info_file.exists() else {}
    for name in docs:
        if name in kb.stats()["sources"] and info.get(name, {}).get("summaries") is not None:
            continue
        t = time.time()
        text = await asyncio.to_thread(extract_text, name, (DATA / name).read_bytes())
        t_extract = time.time() - t
        t = time.time()
        await asyncio.to_thread(kb.ingest, text, name)
        t_index = time.time() - t
        chunks = sum(1 for m in kb.index.metas if m.get("source") == name and m.get("kind") != "summary")
        t = time.time()
        n = await kb.add_summaries(name)
        info[name] = {"words": len(text.split()), "chunks": chunks, "summaries": n, "extract_s": round(t_extract, 1),
                      "index_s": round(t_index, 1), "summary_s": round(time.time() - t, 1)}
        info_file.write_text(json.dumps(info, indent=2), encoding="utf-8")
    return kb, info


# ── scoring ───────────────────────────────────────────────────────────────────

def score(q: dict, res: dict) -> dict:
    answer, refused = res["answer"], res["abstained"]
    offline = answer.startswith("The language model is offline")
    row = {"id": q["id"], "group": q["group"], "route": res["route"], "steps": "+".join(res["steps"]),
           "refused": refused, "offline": offline, "ms": res["processing_time_ms"], "calls": res["llm_calls"],
           "summary_sources": sum(1 for s in res["sources"] if s.get("kind") == "summary"), "answer": answer[:600]}
    if q["group"] == "unanswerable":
        guessed = any(has(answer, g) for g in q.get("guess", []))        # the answer states a fact the documents do not contain
        row["correct"] = not guessed and (refused or says_not_stated(answer) or res["route"] == "chat")
        row["coverage"] = None
    else:
        row["coverage"] = 0.0 if refused else round(coverage(answer, q["must"]), 3)
        row["leaked"] = any(has(answer, a) for a in q.get("avoid", []))       # the answer drew on a document the question did not name
        row["correct"] = row["coverage"] == 1.0 and not row["leaked"]
    return row


def summarise(rows: list[dict]) -> dict:
    def pick(group):
        return [r for r in rows if r["group"] == group]
    spec, whole, unans = pick("specific"), pick("whole"), pick("unanswerable")
    topic, scoped = pick("topic"), pick("scoped")
    ms = [r["ms"] for r in rows]
    extra = {}
    if topic:
        extra["topic_topics"] = round(mean(r["coverage"] for r in topic), 3)
    if scoped:
        extra["scoped_topics"] = round(mean(r["coverage"] for r in scoped), 3)
        extra["scoped_clean"] = round(mean(not r["leaked"] for r in scoped), 3)            # answers that stayed in the named document
    return {
        **extra,
        "specific_facts": round(mean(r["coverage"] for r in spec), 3),
        "specific_all_correct": round(mean(r["correct"] for r in spec), 3),
        "specific_refused": round(mean(r["refused"] for r in spec), 3),
        "whole_topics": round(mean(r["coverage"] for r in whole), 3),
        "whole_refused": round(mean(r["refused"] for r in whole), 3),
        "unanswerable_correct": round(mean(r["correct"] for r in unans), 3),
        "unanswerable_guessed": round(1 - mean(r["correct"] for r in unans), 3) if unans else 0.0,
        "latency_p50_s": round(percentile(ms, 50) / 1000, 1),
        "latency_p90_s": round(percentile(ms, 90) / 1000, 1),
        "whole_latency_p50_s": round(percentile([r["ms"] for r in whole], 50) / 1000, 1),
        "model_calls_avg": round(mean(r["calls"] for r in rows), 2),
        "offline_answers": sum(r["offline"] for r in rows),
    }


def answers_table(qs: list[dict], detail: dict) -> list[dict]:
    """Every question with each variant's answer and verdict, for the Evaluations page."""
    out = []
    for q in qs:
        variants = []
        for key, rows in detail.items():
            mode, router = key.split("|")
            r = next(x for x in rows if x["id"] == q["id"])
            variants.append({"name": mode + ("" if router == "on" else " (no router)"), "answer": r["answer"][:500], "refused": r["refused"],
                             "coverage": r["coverage"], "correct": r["correct"], "route": r["route"], "steps": r["steps"], "s": round(r["ms"] / 1000, 1)})
        out.append({"id": q["id"], "group": q["group"], "q": q["q"], "variants": variants})
    return out


def load_questions(limit):
    spec = json.loads((DATA / "questions.json").read_text(encoding="utf-8"))
    qs = spec["questions"]
    if limit:
        qs = [q for g in GROUPS for q in [x for x in qs if x["group"] == g][:limit]]
    return spec["documents"], qs


async def _run(limit) -> dict:
    os.environ["OLLAMA_TEMPERATURE"] = "0.0"                  # as repeatable as the model allows
    docs, qs = load_questions(limit)
    builder, info = await build(docs)
    routers = [True, False] if os.getenv("RAG_EVAL_ROUTER", "on") == "both" else [True]
    kbs = {(m, r): KnowledgeBase(index=builder.index, llm=llm_client.rag_chat, data_dir=None, mode=m, use_router=r)
           for r in routers for m in MODES}
    rows: dict = {k: [] for k in kbs}
    for q in qs:
        for key, kb in kbs.items():                           # every mode answers this question before the next one
            res = await kb.query(q["q"], session_id="eval", top_k=5)
            kb.reset_memory()
            rows[key].append(score(q, res))

    table = [{"mode": m, "router": "on" if r else "off", **summarise(rs)} for (m, r), rs in rows.items()]
    per_question = [{"id": q["id"], "group": q["group"], "q": q["q"],
                     **{f"{m}{'' if r else ' (no router)'}": f"{'refused' if x['refused'] else x['coverage'] if x['coverage'] is not None else 'answered'}"
                        f" {x['steps']} {round(x['ms'] / 1000, 1)}s"
                        for (m, r), rs in rows.items() for x in rs if x["id"] == q["id"]}}
                    for q in qs]
    detail = {f"{m}|{'on' if r else 'off'}": rs for (m, r), rs in rows.items()}
    (CACHE / "last_rows.json").write_text(json.dumps(detail, indent=1, ensure_ascii=False), encoding="utf-8")
    write_report(table, info, qs, detail)
    s = {"summary_chunks": sum(v["summaries"] for v in info.values()), "text_chunks": sum(v["chunks"] for v in info.values()),
         "summary_build_s": round(sum(v["summary_s"] for v in info.values()), 1)}
    counts = ", ".join(g + " " + str(sum(1 for q in qs if q["group"] == g)) for g in GROUPS)
    return {
        "dataset": f"{len(docs)} PDFs, {len(qs)} questions ({counts})",
        "n": len(qs),
        "metrics": {"llm_provider": llm_client.rag_provider(),
                    "llm_model": os.getenv("NVIDIA_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b") if llm_client.rag_provider() == "nvidia" else llm_client.settings()["model"],
                    **s},
        "tables": {"modes": table, "per_question": per_question, "documents": [{"file": k, **v} for k, v in info.items()],
                   "answers": answers_table(qs, detail)},
        "notes": ["Facts and topics are matched as plain text, so a correct paraphrase can be missed: read rag_modes.md for the answers.",
                  "One run per mode at temperature 0. A gap of a few points on this many questions is noise.",
                  "Latency includes the router call, the search steps, the answer call and any memory work."],
    }


def write_report(table: list[dict], info: dict, qs: list[dict], detail: dict) -> None:
    L = ["# RAG modes: results", "",
         f"Model: {llm_client.rag_provider()} · questions: {len(qs)} · documents: {', '.join(info)}", "",
         "| mode | router | specific facts | specific all-correct | whole-doc topics | topic questions | named-document answers clean | whole-doc refused | unanswerable refused | p50 s | p90 s | whole p50 s | calls |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in table:
        L.append(f"| {r['mode']} | {r['router']} | {r['specific_facts']} | {r['specific_all_correct']} | {r['whole_topics']} | "
                 f"{r.get('topic_topics', '-')} | {r.get('scoped_clean', '-')} | "
                 f"{r['whole_refused']} | {r['unanswerable_correct']} | {r['latency_p50_s']} | {r['latency_p90_s']} | "
                 f"{r['whole_latency_p50_s']} | {r['model_calls_avg']} |")
    L += ["", "## Documents and summary cost", "", "| file | words | chunks | summaries | extract s | index s | summary s |", "|---|---|---|---|---|---|---|"]
    for k, v in info.items():
        L.append(f"| {k} | {v['words']} | {v['chunks']} | {v['summaries']} | {v['extract_s']} | {v['index_s']} | {v['summary_s']} |")
    by_id = {q["id"]: q for q in qs}
    for key, rows in detail.items():
        L += ["", f"## Answers: {key}", ""]
        for r in rows:
            L.append(f"- **{r['id']}** {by_id[r['id']]['q']}  \n  steps `{r['steps']}` · {round(r['ms'] / 1000, 1)}s · "
                     f"{'refused' if r['refused'] else 'answered'} · coverage {r['coverage']} · correct {r['correct']}  \n  > {r['answer'][:400]!r}")
    REPORT.write_text("\n".join(L), encoding="utf-8")


async def _main(limit) -> dict:
    if llm_client.rag_provider() == "ollama" and (await llm_client.check_ollama_health())["status"] != "online":
        raise RuntimeError("Ollama is offline: start it, or set RAG_LLM=nvidia")
    return await _run(limit)


def run(limit=None) -> dict:
    llm_client._client = None                                 # the shared HTTP client belongs to one event loop
    return asyncio.run(_main(limit))
