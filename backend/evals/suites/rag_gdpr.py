"""RAG retrieval on the GDPR Q&A pairs shipped in compliance-data/GDPR.csv: question → correct article."""
from __future__ import annotations

import csv

from agents.law_corpus import GDPR_CSV, load_law_corpus
from evals.suites._retrieval import ablate
from evals.suites.squad import sample
from retrieval import HybridIndex


def run(limit=None) -> dict:
    texts, metas = load_law_corpus()
    keep = [i for i, m in enumerate(metas) if m["law"] == "GDPR"]
    index = HybridIndex()
    index.add([texts[i] for i in keep], [metas[i] for i in keep])

    with open(GDPR_CSV, newline="", encoding="utf-8") as f:
        rows = [(r["Question"].strip(), f"Article {r['Article Number'].strip()}") for r in csv.DictReader(f)
                if r["Question"].strip()]
    rows = list({q: (q, a) for q, a in rows}.values())     # unique questions
    rows = sample(rows, limit or 300)

    table = ablate(index, [q for q, _ in rows], lambda h: h["article"], [{a} for _, a in rows])
    return {
        "dataset": "GDPR Q&A (GDPR.csv): 99 articles",
        "n": len(rows),
        "metrics": {
            "law_chunks": len(index),
            "hybrid_rerank_article_hit@1": table["hybrid + rerank"]["recall@1"],
            "hybrid_rerank_article_hit@5": table["hybrid + rerank"]["recall@5"],
            "hybrid_rerank_mrr@10": table["hybrid + rerank"]["mrr@10"],
            "hybrid_vs_dense_hit@5_delta": round(table["hybrid (RRF)"]["recall@5"] - table["dense"]["recall@5"], 4),
        },
        "tables": {"ablation": table},
        "notes": ["Gold = the article a question was written about; hits are compared at article level."],
    }
