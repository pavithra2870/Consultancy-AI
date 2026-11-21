"""
evals/runner.py — registry + background runner for eval suites.

    python -m evals.runner                      # run everything
    python -m evals.runner rag_squad kg         # run some suites
    python -m evals.runner --limit 100          # cap per-suite sample size

Each suite is a function `run(limit) -> {title, dataset, n, metrics, tables, notes}`; results are written to
evals/results/<suite>.json and served by the API (`/api/evals`) to the frontend.
"""
from __future__ import annotations

import importlib
import json
import sys
import threading
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

RESULTS = Path(__file__).resolve().parent / "results"

# name -> (module, title, needs_llm)
SUITES: dict[str, tuple[str, str, bool]] = {
    "rag_squad": ("evals.suites.rag_squad", "RAG retrieval — SQuAD v2", False),
    "rag_gdpr": ("evals.suites.rag_gdpr", "RAG retrieval — GDPR articles", False),
    "rag_abstention": ("evals.suites.rag_abstention", "RAG abstention (out-of-corpus)", False),
    "rag_generation": ("evals.suites.rag_generation", "RAG answers — citations & faithfulness", True),
    "rag_modes": ("evals.suites.rag_modes", "RAG modes — baseline vs ladder vs summaries", True),
    "rag_models": ("evals.suites.rag_models", "RAG chat — which model routes and answers", True),
    "compliance": ("evals.suites.compliance", "Compliance — disclosure checks on real policies", True),
    "diligence": ("evals.suites.diligence", "Diligence financial extraction", False),
    "kg": ("evals.suites.kg", "Knowledge graph — triples & entity resolution", False),
}

_state = {"running": False, "current": None, "done": [], "error": None, "started_at": None}
_lock = threading.Lock()


def available() -> list[dict]:
    return [{"suite": k, "title": t, "needs_llm": llm} for k, (_, t, llm) in SUITES.items()]


def load_results() -> list[dict]:
    out = []
    for name in SUITES:
        p = RESULTS / f"{name}.json"
        if p.exists():
            out.append(json.loads(p.read_text(encoding="utf-8")))
    return out


def status() -> dict:
    return dict(_state)


def run_suite(name: str, limit: Optional[int] = None) -> dict:
    module, title, _ = SUITES[name]
    t0 = time.time()
    res = importlib.import_module(module).run(limit)
    res.update({
        "suite": name, "title": res.get("title", title),
        "ran_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "duration_s": round(time.time() - t0, 1),
    })
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / f"{name}.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    return res


def _worker(names: list[str], limit: Optional[int]):
    try:
        for n in names:
            _state["current"] = n
            try:
                run_suite(n, limit)
                _state["done"].append(n)
            except Exception as e:  # keep going; surface in status
                traceback.print_exc()
                _state["error"] = f"{n}: {type(e).__name__}: {e}"
    finally:
        _state.update(running=False, current=None)


def start(names: Optional[list[str]] = None, limit: Optional[int] = None) -> bool:
    names = [n for n in (names or list(SUITES)) if n in SUITES]
    with _lock:
        if _state["running"]:
            return False
        _state.update(running=True, current=None, done=[], error=None, started_at=time.time())
    threading.Thread(target=_worker, args=(names, limit), daemon=True).start()
    return True


if __name__ == "__main__":
    args = sys.argv[1:]
    lim = None
    if "--limit" in args:
        i = args.index("--limit")
        lim = int(args[i + 1])
        del args[i:i + 2]
    names = args or list(SUITES)
    for n in names:
        print(f"> running {n}", flush=True)
        r = run_suite(n, lim)
        print(json.dumps(r["metrics"], indent=2), flush=True)
