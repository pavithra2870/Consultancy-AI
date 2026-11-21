"""
compliance_store.py — every compliance check is saved as one JSON file, so it can be opened or deleted later.

    COMPLIANCE_DATA_DIR   default backend/compliance_data

Same store as due diligence, with a list view that shows the counts per regulation. The uploaded policy is not kept,
only the result (which holds the quotes).
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from diligence_store import RunStore

DATA_DIR = Path(os.getenv("COMPLIANCE_DATA_DIR", Path(__file__).resolve().parent / "compliance_data"))


def _summary(rec: dict) -> dict:
    res = rec.get("result") or {}
    regs = res.get("regulations") or []
    return {
        "id": rec["id"], "filename": rec.get("filename", ""), "query": rec.get("query", ""),
        "created_at": rec.get("created_at", ""),
        "regulations": [{"regulation": r.get("regulation", ""), "disclosed": r.get("disclosed", 0),
                         "unclear": r.get("unclear", 0), "not_found": r.get("not_found", 0)} for r in regs],
    }


_store: Optional[RunStore] = None


def get_compliance_store() -> RunStore:
    global _store
    if _store is None:
        _store = RunStore(DATA_DIR, summarise=_summary)
    return _store
