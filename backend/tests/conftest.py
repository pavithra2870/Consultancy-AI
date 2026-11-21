"""Shared fakes: a deterministic hashing encoder and fake reranker/LLM/NLI so unit tests need no model downloads."""
from __future__ import annotations

import hashlib
import os
import re

# Tests must not depend on the developer's .env: no hosted model, and the original single-search mode unless a test asks otherwise.
os.environ["RAG_MODE"] = "baseline"
os.environ["RAG_LLM"] = "ollama"
os.environ["DILIGENCE_LLM"] = "ollama"
os.environ["COMPLIANCE_LLM"] = "ollama"
# faiss and torch each bring their own OpenMP runtime on Windows. The tests use fake encoders and tiny inputs,
# so allow both instead of aborting the whole run when one test touches faiss and a later one touches spaCy/torch.
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

import numpy as np
import pytest

from retrieval import HybridIndex


class FakeEncoder:
    """Hashing bag-of-words embedding: texts sharing words have higher cosine similarity."""
    dim = 128

    def encode(self, texts, batch_size=32, normalize_embeddings=True, show_progress_bar=False, **_):
        if isinstance(texts, str):
            texts = [texts]
        out = np.zeros((len(texts), self.dim), dtype="float32")
        for i, t in enumerate(texts):
            for w in re.findall(r"[a-z0-9]+", t.lower()):
                h = int(hashlib.md5(w.encode()).hexdigest(), 16)
                out[i, h % self.dim] += 1.0
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        return out / np.where(norms == 0, 1, norms)


class FakeReranker:
    """Score = number of shared words between query and passage (minus a bias so unrelated < 0)."""
    def predict(self, pairs):
        out = []
        for q, p in pairs:
            qs, ps = set(re.findall(r"[a-z0-9]+", q.lower())), set(re.findall(r"[a-z0-9]+", p.lower()))
            out.append(float(len(qs & ps)) - 2.0)
        return np.array(out)


@pytest.fixture
def encoder():
    return FakeEncoder()


@pytest.fixture
def make_index(encoder):
    def _make(texts=None, metas=None, reranker=None):
        idx = HybridIndex(encoder=encoder, reranker=reranker or FakeReranker())
        if texts:
            idx.add(texts, metas)
        return idx
    return _make


CORPUS = [
    "The data subject shall have the right to erasure of personal data without undue delay.",
    "Controllers must notify the supervisory authority of a personal data breach within 72 hours.",
    "Encryption and pseudonymisation of personal data are appropriate technical measures.",
    "The Eiffel Tower is located in Paris and was completed in 1889.",
    "Python is a programming language that emphasises code readability.",
    "Mount Everest is the highest mountain above sea level.",
]


@pytest.fixture
def corpus():
    return list(CORPUS)


class ScriptedLLM:
    """Fake chat model for the conversation layer. Tells the three kinds of call apart by their system prompt.

        router     → the next item of `routes` (a dict or a raw string; the last one repeats), or "" when empty
        summarizer → `summary`
        anything else (answers, chat replies) → `answer`
    Every call is recorded in `calls` as (kind, kwargs).
    """

    def __init__(self, routes=None, answer="Personal data must be erased without undue delay [1].", summary="SUMMARY",
                 rewrite="erasure of personal data", enough="yes"):
        import json
        self._json = json
        self.routes = list(routes or [])
        self.answer, self.summary, self.rewrite, self.enough = answer, summary, rewrite, enough
        self.calls = []

    def of(self, kind):
        return [kw for k, kw in self.calls if k == kind]

    async def __call__(self, messages, **kw):
        system = messages[0]["content"]
        if system.startswith("You are the front door"):
            kind = "router"
            item = (self.routes.pop(0) if len(self.routes) > 1 else (self.routes[0] if self.routes else ""))
            out = item if isinstance(item, str) else self._json.dumps(item)
        elif system.startswith("You keep a short running summary"):
            kind, out = "summary", self.summary
        elif system.startswith("You are the friendly front desk"):
            kind, out = "chat", "Hello from the front desk."
        elif system.startswith("You check whether excerpts"):
            kind, out = "check", self.enough
        elif system.startswith("You write one search query"):
            kind, out = "rewrite", self.rewrite
        elif system.startswith("You write a short summary of one section"):
            kind, out = "section", "SECTION SUMMARY"
        elif system.startswith("You write a short summary of a larger part"):
            kind, out = "group", "GROUP SUMMARY"
        else:
            kind, out = "answer", self.answer
        self.calls.append((kind, {"messages": messages, **kw}))
        return out
