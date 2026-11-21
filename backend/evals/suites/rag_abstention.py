"""
RAG abstention: remove 6 articles from the index. Questions about the removed articles are out-of-corpus and
must be refused; questions about indexed articles must be answered. Scored on the top cross-encoder score.
"""
from __future__ import annotations

import os

from agents.rag_engine import ABSTAIN_THRESHOLD
from evals.metrics import auroc, mean
from evals.suites.squad import load, sample
from retrieval import HybridIndex


def run(limit=None) -> dict:
    passages, questions = load()
    articles = sorted({p["article"] for p in passages})
    held_out = set(articles[::max(1, len(articles) // 6)][:6])

    index = HybridIndex()
    kept = [p for p in passages if p["article"] not in held_out]
    index.add([p["text"] for p in kept], [{"pid": p["id"]} for p in kept])

    ans = [q for q in questions if q["answerable"] and q["article"] not in held_out]
    ooc = [q for q in questions if q["article"] in held_out]
    n = (limit or 120) // 2
    ans, ooc = sample(ans, n), sample(ooc, n)

    def top_score(q: str) -> float:
        hits = index.retrieve(q, top_k=5, mode="hybrid", rerank=True, candidates=20)
        return float(hits[0]["score"]) if hits else -99.0

    s_in = [top_score(q["q"]) for q in ans]
    s_out = [top_score(q["q"]) for q in ooc]

    # threshold sweep
    sweep = []
    for t in [x / 2 for x in range(-20, 7)]:
        tpr = mean(s >= t for s in s_in)          # answered when in-corpus
        tnr = mean(s < t for s in s_out)          # refused when out-of-corpus
        sweep.append({"threshold": t, "answer_rate_in_corpus": round(tpr, 4), "refusal_rate_out_of_corpus": round(tnr, 4),
                      "balanced_accuracy": round((tpr + tnr) / 2, 4)})
    best = max(sweep, key=lambda r: r["balanced_accuracy"])
    cur = next(r for r in sweep if abs(r["threshold"] - ABSTAIN_THRESHOLD) < 1e-9) if any(
        abs(r["threshold"] - ABSTAIN_THRESHOLD) < 1e-9 for r in sweep) else \
        {"threshold": ABSTAIN_THRESHOLD, "answer_rate_in_corpus": round(mean(s >= ABSTAIN_THRESHOLD for s in s_in), 4),
         "refusal_rate_out_of_corpus": round(mean(s < ABSTAIN_THRESHOLD for s in s_out), 4),
         "balanced_accuracy": round((mean(s >= ABSTAIN_THRESHOLD for s in s_in) + mean(s < ABSTAIN_THRESHOLD for s in s_out)) / 2, 4)}
    return {
        "dataset": "SQuAD v2 dev, 6 articles held out of the index",
        "n": len(ans) + len(ooc),
        "metrics": {
            "auroc_in_vs_out_of_corpus": round(auroc(s_in, s_out), 4),
            "configured_threshold": ABSTAIN_THRESHOLD,
            "balanced_accuracy@configured": cur["balanced_accuracy"],
            "answer_rate@configured": cur["answer_rate_in_corpus"],
            "refusal_rate@configured": cur["refusal_rate_out_of_corpus"],
            "best_threshold": best["threshold"],
            "best_balanced_accuracy": best["balanced_accuracy"],
        },
        "tables": {"threshold_sweep": sweep},
        "notes": ["Score = top cross-encoder logit of the hybrid+rerank result.",
                  "Set RAG_ABSTAIN_THRESHOLD in .env to the best_threshold for your corpus."],
    }
