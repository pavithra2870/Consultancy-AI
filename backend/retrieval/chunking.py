"""
retrieval/chunking.py — sentence-aware, word-budgeted chunking.

Chunks never cut a sentence in half unless the sentence alone exceeds the
budget. Consecutive chunks share `overlap` words of trailing context.
"""
from __future__ import annotations

import re

_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(\[])|\n{2,}")


def split_sentences(text: str) -> list[str]:
    parts = [p.strip() for p in _SENT_SPLIT.split(text.replace("\r", "")) if p and p.strip()]
    return parts


def chunk_text(
    text: str,
    max_words: int = 120,
    overlap: int = 20,
    min_words: int = 8,
) -> list[str]:
    """Greedy sentence packing into <= max_words chunks with word overlap."""
    if max_words <= overlap:
        raise ValueError("max_words must be greater than overlap")

    sentences = split_sentences(text)
    if not sentences:
        return []

    # Break over-long sentences on word boundaries.
    units: list[str] = []
    for s in sentences:
        words = s.split()
        if len(words) <= max_words:
            units.append(s)
        else:
            step = max_words - overlap
            units.extend(" ".join(words[i:i + max_words]) for i in range(0, len(words), step))

    chunks: list[str] = []
    current: list[str] = []
    count = 0
    for unit in units:
        n = len(unit.split())
        if current and count + n > max_words:
            chunks.append(" ".join(current))
            tail = " ".join(" ".join(current).split()[-overlap:]) if overlap else ""
            current = [tail] if tail else []
            count = len(tail.split())
        current.append(unit)
        count += n
    if current:
        chunks.append(" ".join(current))

    return [c for c in chunks if len(c.split()) >= min_words] or chunks[:1]
