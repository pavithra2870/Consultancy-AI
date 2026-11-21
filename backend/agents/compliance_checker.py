"""
agents/compliance_checker.py — does a privacy policy state what GDPR (Article 13) and the CCPA require it to state?

The model reads, a quote proves, and code decides:

  1. First read. The whole policy goes to the model with the list of items. For each item it answers "disclosed" or
     "not_found" and must copy one passage from the policy that proves it. A passage that is not in the policy text
     (checked in code) is thrown away.
  2. Support check. Every passage is judged twice, by two differently worded questions that see the passage alone,
     not the policy: does this passage by itself state the item? Both yes = disclosed. Both no = rejected.
     Disagreement = unclear (a person should look).
  3. Targeted retry. Anything not verified is searched for again: the hybrid retriever pulls the policy passages
     closest to the item, the model answers from only those, and the new passage goes through the same support check.

What it does not do: it does not say a policy is illegal. A policy text shows what a company says, not what it does,
so the answer per item is "disclosed", "unclear" or "not found".
"""
from __future__ import annotations

import asyncio
import json
import logging
import time
from typing import Awaitable, Callable, Dict, List, Optional

import llm_client
from agents import compliance_items as ci
from agents.diligence_grounding import Source, quote_found
from retrieval import HybridIndex

logger = logging.getLogger(__name__)

MAX_POLICY_CHARS = 150_000          # the first read sees at most this much; the retry searches the whole text
_PARALLEL_CALLS = 3
_CHUNK_WORDS = 150
_RETRY_TOP_K = 4
_CANDIDATES = 20

Ask = Callable[[str, int], Awaitable[dict]]


def _parse(raw: str) -> dict:
    raw = (raw or "").strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        raw = raw[raw.find("{"):]
    try:
        out = json.loads(raw)
    except ValueError:
        a, b = raw.find("{"), raw.rfind("}")
        try:
            out = json.loads(raw[a:b + 1])
        except ValueError:
            return {}
    return out if isinstance(out, dict) else {}


async def _default_ask(prompt: str, max_tokens: int) -> dict:
    return _parse(await llm_client.compliance_generate(prompt, max_tokens=max_tokens))


def split_passages(text: str, words: int = _CHUNK_WORDS) -> List[str]:
    """Consecutive lines grouped into passages of about `words` words; a line is never cut."""
    out: List[str] = []
    cur: List[str] = []
    n = 0
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        w = len(line.split())
        if cur and n + w > words:
            out.append("\n".join(cur))
            cur, n = [], 0
        cur.append(line)
        n += w
    if cur:
        out.append("\n".join(cur))
    return out


def _answers(data: dict) -> Dict[str, dict]:
    return {x.get("id"): x for x in data.get("items", []) if isinstance(x, dict)}


async def _support_check(claims: List[dict], by_key: Dict[str, ci.Item], call) -> None:
    """Judge each claim's quote twice. Sets claim["check"] to verified / rejected / unclear."""
    if not claims:
        return
    cases_a = "\n\n".join(f"Case {n}\nITEM: {by_key[c['key']].requirement}\nPASSAGE: {c['quote']}"
                          for n, c in enumerate(claims, 1))
    cases_b = "\n\n".join(f"Case {n}\nSTATEMENT: {by_key[c['key']].statement}\nPASSAGE: {c['quote']}"
                          for n, c in enumerate(claims, 1))
    ra, rb = await asyncio.gather(call(ci.CHECK_A.format(cases=cases_a), 2000),
                                  call(ci.CHECK_B.format(cases=cases_b), 2000))
    a = {x.get("n"): x.get("supports") for x in ra.get("answers", []) if isinstance(x, dict)}
    b = {x.get("n"): x.get("verdict") for x in rb.get("answers", []) if isinstance(x, dict)}
    for n, c in enumerate(claims, 1):
        yes_a, yes_b = a.get(n) == "yes", b.get(n) == "true"
        c["checks"] = {"a": a.get(n) or "", "b": b.get(n) or ""}
        c["check"] = "verified" if (yes_a and yes_b) else ("rejected" if not (yes_a or yes_b) else "unclear")


def _claim(answer: dict, key: str, src: Source) -> Optional[dict]:
    """A model answer becomes a claim only if it says "disclosed" and its quote is really in the policy."""
    quote = (answer.get("quote") or "").strip()
    if answer.get("status") == "disclosed" and quote and quote_found(quote, src):
        return {"key": key, "quote": quote}
    return None


async def _check_regulation(reg: str, text: str, src: Source, call, index_factory) -> dict:
    spec = ci.REGULATIONS[reg]
    items = spec["items"]
    by_key = {i.key: i for i in items}
    listing = "\n".join(f'- id="{i.key}" ({i.citation}): {i.requirement}' for i in items)

    first = await call(ci.ANNOTATE.format(reg=spec["name"], items=listing, policy=text[:MAX_POLICY_CHARS]), 5000)
    got = _answers(first)
    rows: Dict[str, dict] = {i.key: {"status": "not_found", "quote": "", "rejected_quote": "", "found_by": "", "checks": {}}
                             for i in items}
    if not got:
        return {"regulation": reg, "name": spec["name"], "items": [], "disclosed": 0, "unclear": 0, "not_found": 0,
                "error": "The model did not return an answer. Check the model settings and try again."}

    claims = [c for c in (_claim(got.get(i.key, {}), i.key, src) for i in items) if c]
    await _support_check(claims, by_key, call)
    for c in claims:
        r = rows[c["key"]]
        r["checks"] = c["checks"]
        if c["check"] == "verified":
            r.update(status="disclosed", quote=c["quote"], found_by="first read")
        elif c["check"] == "unclear":
            r.update(status="unclear", quote=c["quote"], found_by="first read")
        else:
            r.update(rejected_quote=c["quote"])

    todo = [i for i in items if rows[i.key]["status"] != "disclosed"]
    if todo:
        passages = split_passages(text)
        index = index_factory()
        index.add(passages, [{"i": k} for k in range(len(passages))])
        blocks = []
        for i in todo:
            hits = index.retrieve(i.requirement, top_k=_RETRY_TOP_K, mode="hybrid", rerank=True, candidates=_CANDIDATES)
            shown = "\n---\n".join(passages[h["i"]] for h in hits)
            blocks.append(f'ITEM id="{i.key}" ({i.citation}): {i.requirement}\nPASSAGES:\n{shown}')
        second = _answers(await call(ci.RETRY.format(reg=spec["name"], blocks="\n\n=====\n\n".join(blocks)), 5000))
        retry = [c for c in (_claim(second.get(i.key, {}), i.key, src) for i in todo) if c]
        await _support_check(retry, by_key, call)
        for c in retry:
            r = rows[c["key"]]
            if c["check"] == "verified":
                r.update(status="disclosed", quote=c["quote"], rejected_quote="", found_by="targeted search", checks=c["checks"])
            elif r["status"] == "not_found":             # nothing better than before: keep what the retry found
                if c["check"] == "unclear":
                    r.update(status="unclear", quote=c["quote"], rejected_quote="", found_by="targeted search", checks=c["checks"])
                else:
                    r.update(rejected_quote=c["quote"], checks=c["checks"])

    out = []
    for i in items:
        r = rows[i.key]
        out.append({"key": i.key, "id": ci.item_id(reg, i.key), "regulation": reg, "title": i.title,
                    "citation": i.citation, "requirement": i.requirement, **r})
    counts = {s: sum(1 for x in out if x["status"] == s) for s in ("disclosed", "unclear", "not_found")}
    return {"regulation": reg, "name": spec["name"], "items": out, "error": "", **counts}


async def run_compliance_check(
    text: str,
    regulations: List[str],
    ask: Optional[Ask] = None,
    index_factory: Callable[[], HybridIndex] = HybridIndex,
) -> dict:
    """Check one policy against each regulation. `ask(prompt, max_tokens)` returns the model's JSON as a dict."""
    t0 = time.time()
    raw_ask = ask or _default_ask
    sem = asyncio.Semaphore(_PARALLEL_CALLS)

    async def call(prompt: str, max_tokens: int) -> dict:
        async with sem:
            try:
                return await raw_ask(prompt, max_tokens)
            except Exception as e:                      # one failed call must not lose the others
                logger.error("Compliance model call failed: %s", e)
                return {}

    src = Source(text)
    regs = [r for r in dict.fromkeys(regulations) if r in ci.REGULATIONS]
    results = []
    for reg in regs:                                    # one regulation at a time keeps the hosted API calm
        results.append(await _check_regulation(reg, text, src, call, index_factory))
    return {
        "regulations": results,
        "document_chars": len(text),
        "truncated": len(text) > MAX_POLICY_CHARS,
        "processing_time_ms": round((time.time() - t0) * 1000, 1),
    }
