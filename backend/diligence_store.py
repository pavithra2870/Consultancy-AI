"""
diligence_store.py — every due-diligence run is saved as one JSON file, so it can be opened or deleted later.

    DILIGENCE_DATA_DIR   default backend/diligence_data

A record holds the file name, the focus text, the time and the full result. The uploaded PDF itself is not kept.
"""
from __future__ import annotations

import json
import os
import time
import uuid
from pathlib import Path
from typing import Optional

DATA_DIR = Path(os.getenv("DILIGENCE_DATA_DIR", Path(__file__).resolve().parent / "diligence_data"))
_ID_CHARS = set("0123456789abcdef-")


def _diligence_summary(rec: dict) -> dict:
    res = rec.get("result") or {}
    return {
        "id": rec["id"], "filename": rec.get("filename", ""), "query": rec.get("query", ""),
        "created_at": rec.get("created_at", ""), "verdict": res.get("verdict", ""),
        "confidence_score": res.get("confidence_score", 0), "risks": len(res.get("risks") or []),
    }


class RunStore:
    """One JSON file per run. `summarise(record)` decides what the list view shows (the compliance store reuses
    this class with its own)."""

    def __init__(self, directory: Path = DATA_DIR, summarise=None):
        self.dir = Path(directory)
        self.summarise = summarise or _diligence_summary

    def _path(self, run_id: str) -> Optional[Path]:
        if not run_id or not set(run_id) <= _ID_CHARS:        # ids are hex and dashes only: no path tricks
            return None
        return self.dir / f"{run_id}.json"

    def save(self, filename: str, query: str, result: dict) -> dict:
        self.dir.mkdir(parents=True, exist_ok=True)
        now = time.time()
        # time first (to the millisecond) so ids sort oldest to newest; the random tail only breaks exact ties
        run_id = f"{time.strftime('%Y%m%d-%H%M%S', time.localtime(now))}-{int(now * 1000) % 1000:03d}-{uuid.uuid4().hex[:6]}"
        record = {
            "id": run_id, "filename": filename or "document.pdf", "query": query,
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(now)), "result": result,
        }
        path = self._path(run_id)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)                                      # never leaves a half-written file
        return record

    def get(self, run_id: str) -> Optional[dict]:
        path = self._path(run_id)
        if path is None or not path.exists():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

    def list(self) -> list[dict]:
        """Short summaries, newest first."""
        out = []
        for path in self.dir.glob("*.json") if self.dir.exists() else []:
            try:
                rec = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            out.append(self.summarise(rec))
        return sorted(out, key=lambda r: r["id"], reverse=True)

    def delete(self, run_id: str) -> bool:
        path = self._path(run_id)
        if path is None or not path.exists():
            return False
        path.unlink()
        return True


_store: Optional[RunStore] = None


def get_run_store() -> RunStore:
    global _store
    if _store is None:
        _store = RunStore()
    return _store
