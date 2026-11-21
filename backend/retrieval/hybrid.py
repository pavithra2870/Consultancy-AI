"""
retrieval/hybrid.py — the one retrieval pipeline used across NEXUS.

    dense (FAISS inner-product over MiniLM) ─┐
                                             ├─► Reciprocal Rank Fusion ─► optional cross-encoder rerank
    sparse (BM25Okapi)  ─────────────────────┘

`mode` ("dense" | "bm25" | "hybrid") exists so evals can ablate each stage
with the exact same code path that production uses.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any, Callable, Optional

import numpy as np

from retrieval.chunking import chunk_text

RRF_K = 60

_STOP = frozenset(
    "a an and are as at be by for from has have in is it its of on or that the this to was were will with "
    "i you he she we they them his her our your their not no do does did can could should would may might".split()
)
_TOKEN = re.compile(r"[a-z0-9]+(?:[-'][a-z0-9]+)*")


def bm25_tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text.lower()) if t not in _STOP]


def rrf_fuse(rankings: list[list[int]], k: int = RRF_K) -> list[tuple[int, float]]:
    """Reciprocal Rank Fusion over best-first lists of doc ids."""
    scores: dict[int, float] = {}
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda kv: kv[1], reverse=True)


class HybridIndex:
    """Incremental hybrid index. Thread-compatible for reads; guard writes externally."""

    def __init__(self, encoder: Any = None, reranker: Any = None):
        self._encoder = encoder
        self._reranker = reranker
        self.texts: list[str] = []
        self.metas: list[dict] = []
        self._tokens: list[list[str]] = []
        self._embs: Optional[np.ndarray] = None
        self._faiss = None
        self._bm25 = None

    # ── models (lazy so tests can inject fakes) ───────────────────────────────

    @property
    def encoder(self):
        if self._encoder is None:
            from retrieval.models import get_encoder
            self._encoder = get_encoder()
        return self._encoder

    @property
    def reranker(self):
        if self._reranker is None:
            from retrieval.models import get_reranker
            self._reranker = get_reranker()
        return self._reranker

    def _encode(self, texts: list[str]) -> np.ndarray:
        out = self.encoder.encode(texts, batch_size=64, normalize_embeddings=True, show_progress_bar=False)
        return np.asarray(out, dtype="float32")

    # ── building ──────────────────────────────────────────────────────────────

    def __len__(self) -> int:
        return len(self.texts)

    def add(self, texts: list[str], metas: Optional[list[dict]] = None) -> int:
        if not texts:
            return 0
        metas = metas or [{} for _ in texts]
        if len(metas) != len(texts):
            raise ValueError("texts and metas must be the same length")

        embs = self._encode(texts)
        if self._faiss is None:
            import faiss
            self._faiss = faiss.IndexFlatIP(embs.shape[1])
        self._faiss.add(embs)
        self._embs = embs if self._embs is None else np.vstack([self._embs, embs])

        self.texts.extend(texts)
        self.metas.extend(metas)
        self._tokens.extend(bm25_tokenize(t) for t in texts)
        self._rebuild_bm25()
        return len(texts)

    def add_document(self, text: str, source: str, max_words: int = 120, overlap: int = 20, **meta) -> int:
        chunks = chunk_text(text, max_words=max_words, overlap=overlap)
        metas = [{"source": source, "chunk": i, **meta} for i in range(len(chunks))]
        return self.add(chunks, metas)

    def _rebuild_bm25(self) -> None:
        from rank_bm25 import BM25Okapi
        self._bm25 = BM25Okapi([t or ["_"] for t in self._tokens])

    def remove_where(self, predicate: Callable[[dict], bool]) -> int:
        """Drop entries whose meta matches; rebuilds the index from stored embeddings."""
        keep = [i for i, m in enumerate(self.metas) if not predicate(m)]
        removed = len(self.texts) - len(keep)
        if removed == 0:
            return 0
        texts = [self.texts[i] for i in keep]
        metas = [self.metas[i] for i in keep]
        embs = self._embs[keep] if self._embs is not None and keep else None
        self.texts, self.metas, self._tokens = texts, metas, [bm25_tokenize(t) for t in texts]
        self._faiss, self._embs = None, None
        if embs is not None and len(embs):
            import faiss
            self._faiss = faiss.IndexFlatIP(embs.shape[1])
            self._faiss.add(embs)
            self._embs = embs
            self._rebuild_bm25()
        else:
            self._bm25 = None
        return removed

    def clear(self) -> None:
        self.__init__(self._encoder, self._reranker)

    # ── search ────────────────────────────────────────────────────────────────

    def _dense_ranking(self, query: str, k: int, allowed: Optional[np.ndarray]) -> list[int]:
        q = self._encode([query])
        n = len(self.texts)
        if allowed is None:
            _, idx = self._faiss.search(q, min(k, n))
            return [int(i) for i in idx[0] if i >= 0]
        sims = (self._embs @ q[0])
        sims = np.where(allowed, sims, -np.inf)
        order = np.argsort(-sims)[:k]
        return [int(i) for i in order if np.isfinite(sims[i])]

    def _sparse_ranking(self, query: str, k: int, allowed: Optional[np.ndarray]) -> list[int]:
        toks = bm25_tokenize(query)
        if not toks:
            return []
        scores = np.asarray(self._bm25.get_scores(toks), dtype="float64")
        if allowed is not None:
            scores = np.where(allowed, scores, -np.inf)
        order = np.argsort(-scores)[:k]
        return [int(i) for i in order if np.isfinite(scores[i]) and scores[i] > 0]

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        mode: str = "hybrid",
        rerank: bool = False,
        candidates: int = 20,
        where: Optional[Callable[[dict], bool]] = None,
    ) -> list[dict]:
        if not self.texts:
            return []
        if mode not in ("dense", "bm25", "hybrid"):
            raise ValueError(f"unknown mode {mode!r}")

        allowed = None
        if where is not None:
            allowed = np.array([bool(where(m)) for m in self.metas])
            if not allowed.any():
                return []

        k = max(candidates, top_k)
        dense = self._dense_ranking(query, k, allowed) if mode in ("dense", "hybrid") else []
        sparse = self._sparse_ranking(query, k, allowed) if mode in ("bm25", "hybrid") else []

        if mode == "hybrid":
            fused = rrf_fuse([dense, sparse])
        elif mode == "dense":
            fused = [(i, 1.0 / (RRF_K + r)) for r, i in enumerate(dense, 1)]
        else:
            fused = [(i, 1.0 / (RRF_K + r)) for r, i in enumerate(sparse, 1)]

        d_rank = {i: r for r, i in enumerate(dense, 1)}
        s_rank = {i: r for r, i in enumerate(sparse, 1)}

        pool = fused[: (candidates if rerank else top_k)]
        results = [
            {
                "doc_index": i,
                "text": self.texts[i],
                "score": float(score),
                "dense_rank": d_rank.get(i),
                "bm25_rank": s_rank.get(i),
                **self.metas[i],
            }
            for i, score in pool
        ]

        if rerank and results:
            ce_scores = self.reranker.predict([(query, r["text"]) for r in results])
            for r, s in zip(results, ce_scores):
                r["fused_score"] = r["score"]
                r["score"] = float(s)
            results.sort(key=lambda r: r["score"], reverse=True)

        return results[:top_k]

    # ── persistence ───────────────────────────────────────────────────────────

    def save(self, directory: Path) -> None:
        import faiss
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        if self._faiss is not None:
            faiss.write_index(self._faiss, str(directory / "dense.faiss"))
        elif (directory / "dense.faiss").exists():
            (directory / "dense.faiss").unlink()
        payload = {"texts": self.texts, "metas": self.metas, "saved_at": time.time()}
        (directory / "store.json").write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, directory: Path, encoder: Any = None, reranker: Any = None) -> "HybridIndex":
        import faiss
        directory = Path(directory)
        idx = cls(encoder, reranker)
        store = directory / "store.json"
        if not store.exists():
            return idx
        payload = json.loads(store.read_text(encoding="utf-8"))
        idx.texts, idx.metas = payload["texts"], payload["metas"]
        idx._tokens = [bm25_tokenize(t) for t in idx.texts]
        if idx.texts and (directory / "dense.faiss").exists():
            idx._faiss = faiss.read_index(str(directory / "dense.faiss"))
            idx._embs = np.vstack([idx._faiss.reconstruct(i) for i in range(idx._faiss.ntotal)]).astype("float32")
            idx._rebuild_bm25()
        elif idx.texts:  # embeddings missing -> recompute
            embs = idx._encode(idx.texts)
            idx._faiss = faiss.IndexFlatIP(embs.shape[1])
            idx._faiss.add(embs)
            idx._embs = embs
            idx._rebuild_bm25()
        return idx
