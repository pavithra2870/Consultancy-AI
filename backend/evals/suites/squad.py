"""Shared SQuAD v2 loader for the RAG suites."""
from __future__ import annotations

import json
import random
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "squad_v2_dev.json"


def load():
    """→ passages [{id, article, text}], questions [{q, passage_id, article, answers, answerable}]."""
    if not DATA.exists():
        from evals.fetch_data import main
        main()
    raw = json.loads(DATA.read_text(encoding="utf-8"))["data"]
    passages, questions = [], []
    for art in raw:
        for para in art["paragraphs"]:
            pid = len(passages)
            passages.append({"id": pid, "article": art["title"], "text": para["context"]})
            for qa in para["qas"]:
                questions.append({
                    "q": qa["question"], "passage_id": pid, "article": art["title"],
                    "answers": sorted({a["text"] for a in qa["answers"]}), "answerable": not qa["is_impossible"],
                })
    return passages, questions


def sample(items: list, n: int | None, seed: int = 13) -> list:
    if not n or n >= len(items):
        return items
    rng = random.Random(seed)
    return rng.sample(items, n)
