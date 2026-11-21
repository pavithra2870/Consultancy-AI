"""
retrieval/models.py — lazy singletons for the encoder and cross-encoder.

Anything that needs embeddings or reranking goes through here, so the whole
platform shares one copy of each model.
"""
from __future__ import annotations

import logging
import threading

logger = logging.getLogger(__name__)

ENCODER_NAME = "sentence-transformers/all-MiniLM-L6-v2"
RERANKER_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

_lock = threading.Lock()
_encoder = None
_reranker = None


def get_encoder():
    global _encoder
    if _encoder is None:
        with _lock:
            if _encoder is None:
                from sentence_transformers import SentenceTransformer
                _encoder = SentenceTransformer(ENCODER_NAME)
                logger.info("Loaded encoder %s", ENCODER_NAME)
    return _encoder


def get_reranker():
    global _reranker
    if _reranker is None:
        with _lock:
            if _reranker is None:
                from sentence_transformers import CrossEncoder
                _reranker = CrossEncoder(RERANKER_NAME, max_length=256)
                logger.info("Loaded reranker %s", RERANKER_NAME)
    return _reranker
