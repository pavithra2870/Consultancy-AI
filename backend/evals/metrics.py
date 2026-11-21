"""evals/metrics.py — small, dependency-free metric helpers (unit-tested)."""
from __future__ import annotations

import math
from collections import Counter
from typing import Hashable, Iterable, Sequence


def recall_at_k(ranked: Sequence[Hashable], gold: set, k: int) -> float:
    """1.0 if any gold item is in the top-k (hit-rate form, one relevant item per query)."""
    return 1.0 if gold & set(ranked[:k]) else 0.0


def reciprocal_rank(ranked: Sequence[Hashable], gold: set, k: int = 10) -> float:
    for i, item in enumerate(ranked[:k], start=1):
        if item in gold:
            return 1.0 / i
    return 0.0


def ndcg_at_k(ranked: Sequence[Hashable], gold: set, k: int = 10) -> float:
    dcg = sum(1.0 / math.log2(i + 1) for i, item in enumerate(ranked[:k], start=1) if item in gold)
    ideal = sum(1.0 / math.log2(i + 1) for i in range(1, min(len(gold), k) + 1))
    return dcg / ideal if ideal else 0.0


def mean(xs: Iterable[float]) -> float:
    xs = list(xs)
    return sum(xs) / len(xs) if xs else 0.0


def percentile(xs: Sequence[float], q: float) -> float:
    if not xs:
        return 0.0
    s = sorted(xs)
    pos = (len(s) - 1) * q / 100
    lo, hi = math.floor(pos), math.ceil(pos)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def prf(tp: int, fp: int, fn: int) -> dict:
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return {"precision": round(p, 4), "recall": round(r, 4), "f1": round(f, 4)}


def classification_report(y_true: Sequence[str], y_pred: Sequence[str], labels: Sequence[str]) -> dict:
    per = {}
    for lab in labels:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == lab and p == lab)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != lab and p == lab)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == lab and p != lab)
        per[lab] = {**prf(tp, fp, fn), "support": sum(1 for t in y_true if t == lab)}
    acc = mean(1.0 if t == p else 0.0 for t, p in zip(y_true, y_pred))
    present = [l for l in labels if per[l]["support"]]
    return {"accuracy": round(acc, 4), "macro_f1": round(mean(per[l]["f1"] for l in present), 4), "per_class": per,
            "confusion": {f"{t}->{p}": c for (t, p), c in sorted(Counter(zip(y_true, y_pred)).items())}}


def auroc(scores_pos: Sequence[float], scores_neg: Sequence[float]) -> float:
    """P(score_pos > score_neg), ties count half."""
    if not scores_pos or not scores_neg:
        return 0.0
    wins = sum((p > n) + 0.5 * (p == n) for p in scores_pos for n in scores_neg)
    return wins / (len(scores_pos) * len(scores_neg))
