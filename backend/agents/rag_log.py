"""
agents/rag_log.py — a small capped log of what the RAG chat did for each message.

One JSON line per message: route, which search steps ran, best score, refused or not, model calls, timings.
It also keeps the first 200 characters of the question, so it is private: it lives next to the index and
can be wiped with clear(). Only the newest `cap` lines are kept.
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger(__name__)

LOG_CAP = 500
QUESTION_CHARS = 200


class RagLog:
    def __init__(self, path: Optional[Path], cap: int = LOG_CAP):
        self.path = Path(path) if path else None
        self.cap = cap

    def add(self, **fields) -> None:
        if not self.path:
            return
        if isinstance(fields.get("question"), str):
            fields["question"] = fields["question"][:QUESTION_CHARS]
        line = json.dumps({"ts": round(time.time(), 1), **fields}, ensure_ascii=False)
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as f:
                f.write(line + "\n")
            self._trim()
        except OSError as e:
            logger.warning("Could not write the RAG log: %s", e)

    def _trim(self) -> None:
        lines = self.path.read_text(encoding="utf-8").splitlines()
        if len(lines) > self.cap:
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text("\n".join(lines[-self.cap:]) + "\n", encoding="utf-8")
            tmp.replace(self.path)

    def read(self, limit: int = 100) -> List[dict]:
        """Newest first."""
        if not self.path or not self.path.exists():
            return []
        out = []
        for line in reversed(self.path.read_text(encoding="utf-8").splitlines()):
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
            if len(out) >= limit:
                break
        return out

    def clear(self) -> int:
        n = len(self.read(self.cap))
        if self.path and self.path.exists():
            self.path.unlink()
        return n
