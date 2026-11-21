"""RAG retrieval on SQuAD v2 dev: every paragraph indexed; gold = the paragraph that contains the answer."""
from __future__ import annotations

from evals.suites._retrieval import ablate
from evals.suites.squad import load, sample
from retrieval import HybridIndex


def run(limit=None) -> dict:
    passages, questions = load()
    answerable = [q for q in questions if q["answerable"]]
    qs = sample(answerable, limit or 300)

    index = HybridIndex()
    index.add([p["text"] for p in passages], [{"pid": p["id"]} for p in passages])

    table = ablate(index, [q["q"] for q in qs], lambda h: h["pid"], [{q["passage_id"]} for q in qs])
    best = max(table.items(), key=lambda kv: kv[1]["mrr@10"])
    return {
        "dataset": "SQuAD v2.0 dev (answerable questions)",
        "n": len(qs),
        "metrics": {
            "corpus_passages": len(passages),
            "hybrid_rerank_recall@5": table["hybrid + rerank"]["recall@5"],
            "hybrid_rerank_mrr@10": table["hybrid + rerank"]["mrr@10"],
            "best_config": best[0],
            "hybrid_vs_dense_recall@5_delta": round(table["hybrid (RRF)"]["recall@5"] - table["dense"]["recall@5"], 4),
            "rerank_vs_hybrid_mrr_delta": round(table["hybrid + rerank"]["mrr@10"] - table["hybrid (RRF)"]["mrr@10"], 4),
        },
        "tables": {"ablation": table},
        "notes": [f"Corpus: {len(passages)} paragraphs from {len({p['article'] for p in passages})} articles; "
                  "one gold paragraph per question.",
                  "MiniLM-L6 dense + BM25 → RRF(k=60) → ms-marco MiniLM cross-encoder over top-20."],
    }
