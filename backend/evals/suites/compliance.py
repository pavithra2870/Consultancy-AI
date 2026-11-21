"""Compliance eval: the full pipeline on real privacy policies, scored against a hand-made answer key.

For every (policy, item) cell the key says whether the policy text states the item. The pipeline's answer counts as a
positive only when it ends "disclosed" (a quote that passed both support checks). "unclear" and "not_found" count as not
disclosed. Seven policies are the ones the prompts were developed on ("seen"); four were added after the prompts were
frozen ("unseen"), and those are the fair number.

Needs the hosted model (COMPLIANCE_LLM=nvidia): about 5 minutes for all eleven policies.
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

import llm_client
from agents.compliance_checker import run_compliance_check

DATA = Path(__file__).resolve().parent.parent / "data" / "compliance"
REGS = ["GDPR", "CCPA"]


def _prf(rows: list) -> dict:
    tp = sum(r["status"] == "disclosed" and r["truth"] == "disclosed" for r in rows)
    fp = sum(r["status"] == "disclosed" and r["truth"] == "not_found" for r in rows)
    fn = sum(r["status"] != "disclosed" and r["truth"] == "disclosed" for r in rows)
    tn = sum(r["status"] != "disclosed" and r["truth"] == "not_found" for r in rows)
    p = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * p * rec / (p + rec) if p + rec else 0.0
    return {"cells": len(rows), "precision": round(p, 3), "recall": round(rec, 3), "f1": round(f1, 3),
            "accuracy": round((tp + tn) / len(rows), 3) if rows else 0.0,
            "false_passes": fp, "misses": fn, "unclear": sum(r["status"] == "unclear" for r in rows)}


async def _check_all(names: list, texts: dict) -> dict:
    out = {}
    for name in names:                                    # one policy at a time: kind to the hosted API
        out[name] = await run_compliance_check(texts[name], REGS)
    return out


def run(limit=None) -> dict:
    key = json.loads((DATA / "labels.json").read_text(encoding="utf-8"))
    names = sorted(key["policies"])[:limit] if limit else sorted(key["policies"])
    missing = [n for n in names if not (DATA / "policies" / f"{n}.txt").exists()]
    if missing:
        raise FileNotFoundError(
            "The privacy policies are not stored in the repository. Save each policy's text as "
            f"{DATA / 'policies'}/<name>.txt for: {', '.join(missing)} (names are the keys in labels.json).")
    texts = {n: (DATA / "policies" / f"{n}.txt").read_text(encoding="utf-8", errors="replace") for n in names}
    llm_client._client = None                             # a client left over from another event loop would fail
    results = asyncio.run(_check_all(names, texts))

    rows, failed = [], []
    for name in names:
        for reg in results[name]["regulations"]:
            if reg["error"]:
                failed.append(f"{name} {reg['regulation']}: {reg['error']}")
            for it in reg["items"]:
                truth = key["policies"][name]["items"].get(it["id"])
                if truth is None:
                    continue                              # a cell the answer key leaves out
                rows.append({"policy": name, "set": key["policies"][name]["set"], "item": it["id"], "status": it["status"],
                             "truth": truth, "quote": it["quote"] or it["rejected_quote"], "found_by": it["found_by"]})

    groups = {"all": rows}
    for s in ("seen", "unseen"):
        groups[s] = [r for r in rows if r["set"] == s]
    for reg in REGS:
        groups[reg] = [r for r in rows if r["item"].startswith(reg.lower() + ".")]
    groups["unseen " + "GDPR"] = [r for r in groups["unseen"] if r["item"].startswith("gdpr.")]
    groups["unseen " + "CCPA"] = [r for r in groups["unseen"] if r["item"].startswith("ccpa.")]
    table = {g: _prf(v) for g, v in groups.items() if v}

    errors = [{"policy": r["policy"], "item": r["item"], "pipeline": r["status"], "truth": r["truth"],
               "quote": r["quote"][:160]} for r in rows
              if (r["status"] == "disclosed") != (r["truth"] == "disclosed")]
    retried = sum(r["found_by"] == "targeted search" for r in rows if r["status"] == "disclosed")
    allm, unseen = table["all"], table.get("unseen", {})
    return {
        "dataset": f"{len(names)} real privacy policies, {len(rows)} labelled cells (GDPR Art 13 and CCPA items)",
        "n": len(rows),
        "metrics": {
            "unseen_precision": unseen.get("precision"), "unseen_recall": unseen.get("recall"), "unseen_f1": unseen.get("f1"),
            "precision": allm["precision"], "recall": allm["recall"], "f1": allm["f1"],
            "false_passes": allm["false_passes"], "misses": allm["misses"], "unclear_cells": allm["unclear"],
            "found_by_retry": retried,
        },
        "tables": {"by_group": table, "errors": errors[:40]},
        "notes": [
            "Pipeline: first read of the whole policy with a quote per item, two support checks on each quote, then a targeted retry for anything not verified.",
            "Answer key: one reviewer. Every pipeline quote was read, and every item it did not find was searched for in the policy text. 12 cells I could not call are left out.",
            "'Unseen' policies were downloaded after the prompts were frozen; 'seen' ones were used to write them, so their numbers are optimistic.",
            "Unclear counts as not disclosed here. The score says nothing about whether a company follows its policy.",
        ] + failed,
    }
