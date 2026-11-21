"""
nlp_engine.py — shared model handles.

  _get_nlp()          the spaCy pipeline (used by the knowledge graph)
  _get_bi_encoder()   the MiniLM sentence encoder (owned by retrieval.models)
"""
from __future__ import annotations

import logging
from typing import Optional

import spacy

from retrieval import models as _retrieval_models

logger = logging.getLogger(__name__)

_nlp: Optional[spacy.Language] = None


def _get_nlp() -> spacy.Language:
    """Prefer the transformer / large spaCy model; fall back to the small one, then a blank pipeline."""
    global _nlp
    if _nlp is None:
        for model_name in ("en_core_web_trf", "en_core_web_lg", "en_core_web_sm"):
            try:
                # NB: never exclude tok2vec — tagger/parser/ner depend on it and silently emit garbage without it.
                _nlp = spacy.load(model_name)
                logger.info(f"Loaded spaCy model: {model_name}")
                break
            except OSError:
                continue
        if _nlp is None:
            _nlp = spacy.blank("en")
    return _nlp


def _get_bi_encoder():
    """Shared all-MiniLM-L6-v2 encoder (owned by retrieval.models)."""
    return _retrieval_models.get_encoder()
