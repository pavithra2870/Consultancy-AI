"""Shared retrieval ablation: BM25 vs dense vs hybrid(RRF) vs hybrid+rerank, scored with identical code."""
from __future__ import annotations

import time
from typing import Callable, Sequence

from evals.metrics import mean, ndcg_at_k, percentile, recall_at_k, reciprocal_rank
from retrieval import HybridIndex

CONFIGS = [
    ("bm25", dict(mode="bm25", rerank=False)),
    ("dense", dict(mode="dense", rerank=False)),
    ("hybrid (RRF)", dict(mode="hybrid", rerank=False)),
    ("hybrid + rerank", dict(mode="hybrid", rerank=True)),
]


def ablate(
    index: HybridIndex,
    queries: Sequence[str],
    gold_of: Callable[[dict], object],
    gold_sets: Sequence[set],
    ks=(1, 3, 5, 10),
) -> dict:
    """gold_of(hit) maps a retrieved hit to the id compared against gold_sets[i]."""
    table: dict[str, dict] = {}
    for name, cfg in CONFIGS:
        recalls = {k: [] for k in ks}
        rr, nd, lat = [], [], []
        for q, gold in zip(queries, gold_sets):
            t = time.perf_counter()
            hits = index.retrieve(q, top_k=max(ks), candidates=20, **cfg)
            lat.append((time.perf_counter() - t) * 1000)
            ranked = []
            for h in hits:                      # dedupe to ids, keep order
                gid = gold_of(h)
                if gid not in ranked:
                    ranked.append(gid)
            for k in ks:
                recalls[k].append(recall_at_k(ranked, gold, k))
            rr.append(reciprocal_rank(ranked, gold, 10))
            nd.append(ndcg_at_k(ranked, gold, 10))
        table[name] = {
            **{f"recall@{k}": round(mean(recalls[k]), 4) for k in ks},
            "mrr@10": round(mean(rr), 4), "ndcg@10": round(mean(nd), 4),
            "latency_p50_ms": round(percentile(lat, 50), 1), "latency_p95_ms": round(percentile(lat, 95), 1),
        }
    return table
