"""
nli.py — real sentence-pair NLI (premise, hypothesis) → {entailment, neutral, contradiction}.

Used by compliance (does a clause entail the rule?), aspect sentiment, and the RAG faithfulness eval.
"""
from __future__ import annotations

import logging
import threading
from typing import Iterable

logger = logging.getLogger(__name__)

NLI_MODEL = "cross-encoder/nli-deberta-v3-small"
_lock = threading.Lock()
_tok = _model = None


def _load():
    global _tok, _model
    if _model is None:
        with _lock:
            if _model is None:
                import torch
                from transformers import AutoModelForSequenceClassification, AutoTokenizer
                _tok = AutoTokenizer.from_pretrained(NLI_MODEL)
                _model = AutoModelForSequenceClassification.from_pretrained(NLI_MODEL).eval()
                torch.set_grad_enabled(False)
                logger.info("Loaded NLI model %s", NLI_MODEL)
    return _tok, _model


def nli_probs(pairs: Iterable[tuple[str, str]], batch_size: int = 16) -> list[dict]:
    """Return one {entailment, neutral, contradiction} probability dict per (premise, hypothesis)."""
    import torch
    pairs = list(pairs)
    if not pairs:
        return []
    tok, model = _load()
    id2label = {int(i): l.lower() for i, l in model.config.id2label.items()}
    out: list[dict] = []
    for i in range(0, len(pairs), batch_size):
        batch = pairs[i:i + batch_size]
        enc = tok([p for p, _ in batch], [h for _, h in batch],
                  truncation=True, max_length=256, padding=True, return_tensors="pt")
        probs = torch.softmax(model(**enc).logits, dim=-1).tolist()
        for row in probs:
            out.append({id2label[j]: round(float(p), 4) for j, p in enumerate(row)})
    return out
