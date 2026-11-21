"""
agents/law_corpus.py — the GDPR article text shipped in compliance-data/GDPR.csv, one canonical text per article.

Used by the GDPR retrieval evaluation (question → correct article). The compliance checker itself reads the policy
under test, not this corpus.
"""
from __future__ import annotations

import csv
import logging
import re
from pathlib import Path

from retrieval import chunk_text

logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parent / "compliance-data"
GDPR_CSV = DATA_DIR / "GDPR.csv"


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def load_law_corpus(gdpr_csv: Path = GDPR_CSV) -> tuple[list[str], list[dict]]:
    """Return (texts, metas): 120-word chunks of each GDPR article, tagged with the article number and name."""
    texts: list[str] = []
    metas: list[dict] = []
    if not gdpr_csv.exists():
        logger.warning("GDPR.csv missing at %s — GDPR law text unavailable", gdpr_csv)
        return texts, metas
    seen: set[str] = set()
    with open(gdpr_csv, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            num = (row.get("Article Number") or "").strip()
            content = _clean(row.get("Content", ""))
            if not content or num in seen:
                continue
            seen.add(num)
            name = (row.get("Article Name") or "").strip()
            for chunk in chunk_text(content, max_words=120, overlap=20, min_words=5):
                texts.append(chunk)
                metas.append({"law": "GDPR", "article": f"Article {num}", "section": name})
    return texts, metas
