"""Compliance checker: the first read, the two support checks, the targeted retry, and the saved runs.
The model is scripted; the retriever uses the fake encoder, so nothing is downloaded."""
import asyncio
import re

import pytest

import compliance_store
from agents import compliance_items as ci
from agents.compliance_checker import MAX_POLICY_CHARS, run_compliance_check, split_passages
from diligence_store import RunStore
from retrieval import HybridIndex
from tests.conftest import FakeEncoder, FakeReranker

POLICY = """Acme Privacy Policy
Acme Ltd is the data controller of your personal data.
You can write to us at privacy@acme.example for any request.
We use your data to provide the service and to prevent fraud.
We keep your data for as long as your account is open.
You can ask us to delete your personal data at any time.
You may complain to your local data protection authority.
"""
CONTROLLER = "Acme Ltd is the data controller of your personal data."
CONTACT = "You can write to us at privacy@acme.example for any request."
RETENTION = "We keep your data for as long as your account is open."
COMPLAINT = "You may complain to your local data protection authority."


def index():
    return HybridIndex(encoder=FakeEncoder(), reranker=FakeReranker())


class Model:
    """A scripted model. `first`: key → quote for the first read. `retry`: key → quote for the targeted retry.
    `a` / `b`: quote → answer for the two support checks (default: yes / true)."""

    def __init__(self, first=None, retry=None, a=None, b=None):
        self.first, self.retry, self.a, self.b = first or {}, retry or {}, a or {}, b or {}
        self.prompts = []

    def _items(self, prompt, answers):
        keys = re.findall(r'id="([a-z_]+)"', prompt)
        return {"items": [{"id": k, "status": "disclosed" if k in answers else "not_found", "quote": answers.get(k, "")}
                          for k in dict.fromkeys(keys)]}

    async def __call__(self, prompt, max_tokens):
        self.prompts.append(prompt)
        if prompt.startswith("For each numbered case"):
            quotes = re.findall(r"PASSAGE: (.*)", prompt)
            return {"answers": [{"n": n, "supports": self.a.get(q, "yes")} for n, q in enumerate(quotes, 1)]}
        if prompt.startswith("Below are numbered cases"):
            quotes = re.findall(r"PASSAGE: (.*)", prompt)
            return {"answers": [{"n": n, "verdict": self.b.get(q, "true")} for n, q in enumerate(quotes, 1)]}
        if "most relevant" in prompt:
            return self._items(prompt, self.retry)
        return self._items(prompt, self.first)


def check(model, regs=("GDPR",), text=POLICY):
    return asyncio.run(run_compliance_check(text, list(regs), ask=model, index_factory=index))


def item(res, key, reg=0):
    return next(i for i in res["regulations"][reg]["items"] if i["key"] == key)


# ── the first read and the support checks ────────────────────────────────────

def test_a_quote_both_checks_accept_is_disclosed():
    res = check(Model(first={"controller": CONTROLLER}))
    i = item(res, "controller")
    assert i["status"] == "disclosed" and i["quote"] == CONTROLLER and i["found_by"] == "first read"
    assert i["checks"] == {"a": "yes", "b": "true"} and i["id"] == "gdpr.controller"


def test_a_quote_that_is_not_in_the_policy_is_thrown_away():
    res = check(Model(first={"controller": "Acme Ltd is the controller and has offices in Mars."}))
    i = item(res, "controller")
    assert i["status"] == "not_found" and i["quote"] == "" and i["rejected_quote"] == ""


def test_checks_that_disagree_make_the_item_unclear():
    res = check(Model(first={"retention": RETENTION}, a={RETENTION: "no"}))
    i = item(res, "retention")
    assert i["status"] == "unclear" and i["quote"] == RETENTION


def test_a_quote_both_checks_refuse_is_not_found_and_kept_apart():
    res = check(Model(first={"retention": RETENTION}, a={RETENTION: "no"}, b={RETENTION: "false"}))
    i = item(res, "retention")
    assert i["status"] == "not_found" and i["quote"] == "" and i["rejected_quote"] == RETENTION


def test_counts_add_up_per_regulation():
    res = check(Model(first={"controller": CONTROLLER, "retention": RETENTION}, a={RETENTION: "no"}))
    reg = res["regulations"][0]
    assert (reg["disclosed"], reg["unclear"]) == (1, 1)
    assert reg["disclosed"] + reg["unclear"] + reg["not_found"] == len(ci.GDPR)


# ── the targeted retry ───────────────────────────────────────────────────────

def test_the_retry_finds_what_the_first_read_missed():
    res = check(Model(first={}, retry={"complaint": COMPLAINT}))
    i = item(res, "complaint")
    assert i["status"] == "disclosed" and i["quote"] == COMPLAINT and i["found_by"] == "targeted search"


def test_the_retry_only_asks_about_items_that_are_not_verified():
    model = Model(first={"controller": CONTROLLER})
    check(model)
    retry = next(p for p in model.prompts if "most relevant" in p)
    assert 'id="controller"' not in retry and 'id="complaint"' in retry


def test_a_better_quote_from_the_retry_replaces_an_unclear_one():
    weak = "You can write to us at privacy@acme.example"
    model = Model(first={"contact": weak}, retry={"contact": CONTACT}, a={weak: "no"})
    assert item(check(Model(first={"contact": weak}, a={weak: "no"})), "contact")["status"] == "unclear"
    i = item(check(model), "contact")
    assert i["status"] == "disclosed" and i["quote"] == CONTACT and i["found_by"] == "targeted search"


def test_a_retry_quote_that_fails_the_checks_does_not_become_an_answer():
    res = check(Model(first={}, retry={"complaint": COMPLAINT}, a={COMPLAINT: "no"}, b={COMPLAINT: "false"}))
    i = item(res, "complaint")
    assert i["status"] == "not_found" and i["quote"] == "" and i["rejected_quote"] == COMPLAINT


def test_the_retry_cannot_make_a_verified_item_worse():
    model = Model(first={"controller": CONTROLLER}, retry={"controller": "garbage"})
    assert item(check(model), "controller")["status"] == "disclosed"


# ── failures and shape ───────────────────────────────────────────────────────

def test_a_model_that_returns_nothing_gives_an_error_not_a_pile_of_not_found():
    async def silent(prompt, max_tokens):
        return {}
    res = check(silent)
    reg = res["regulations"][0]
    assert reg["items"] == [] and "did not return" in reg["error"]


def test_a_failing_support_check_makes_the_item_unclear_instead_of_crashing():
    class Flaky(Model):
        async def __call__(self, prompt, max_tokens):
            if prompt.startswith("For each numbered case"):
                raise RuntimeError("boom")
            return await super().__call__(prompt, max_tokens)
    i = item(check(Flaky(first={"controller": CONTROLLER})), "controller")
    assert i["status"] == "unclear"


def test_both_regulations_are_checked_and_unknown_ones_ignored():
    res = asyncio.run(run_compliance_check(POLICY, ["CCPA", "GDPR", "SOX", "GDPR"], ask=Model(), index_factory=index))
    assert [r["regulation"] for r in res["regulations"]] == ["CCPA", "GDPR"]
    ids = [i["id"] for r in res["regulations"] for i in r["items"]]
    assert len(ids) == len(set(ids)) == len(ci.CCPA) + len(ci.GDPR)           # "purposes" exists in both: ids differ


def test_a_very_long_policy_is_flagged_and_still_checked():
    res = check(Model(first={"controller": CONTROLLER}), text=POLICY + "filler line\n" * (MAX_POLICY_CHARS // 10))
    assert res["truncated"] is True and item(res, "controller")["status"] == "disclosed"


def test_item_lists_are_complete_and_their_prompts_format():
    for reg, spec in ci.REGULATIONS.items():
        keys = [i.key for i in spec["items"]]
        assert len(keys) == len(set(keys)) and all(i.title and i.citation and i.requirement and i.statement for i in spec["items"])
        listing = "\n".join(f'- id="{i.key}" ({i.citation}): {i.requirement}' for i in spec["items"])
        assert "<policy>" in ci.ANNOTATE.format(reg=spec["name"], items=listing, policy="x")
        assert "PASSAGES" in ci.RETRY.format(reg=spec["name"], blocks="PASSAGES")


def test_passages_never_cut_a_line():
    text = "\n".join(f"line {i} " + "word " * 40 for i in range(10))
    parts = split_passages(text, words=100)
    assert len(parts) > 1 and " ".join(parts).split() == text.split()           # nothing lost, nothing cut
    assert all(p.count("line ") == len(p.splitlines()) for p in parts)           # every passage holds whole lines


# ── saved runs ───────────────────────────────────────────────────────────────

def test_runs_are_saved_listed_opened_and_deleted(tmp_path):
    store = RunStore(tmp_path, summarise=compliance_store._summary)
    res = check(Model(first={"controller": CONTROLLER}))
    rec = store.save("policy.txt", "GDPR", res)
    listed = store.list()
    assert [r["filename"] for r in listed] == ["policy.txt"]
    assert listed[0]["regulations"] == [{"regulation": "GDPR", "disclosed": 1, "unclear": 0, "not_found": len(ci.GDPR) - 1}]
    assert store.get(rec["id"])["result"]["regulations"][0]["items"][0]["key"] == "controller"
    assert store.delete(rec["id"]) and store.list() == [] and not store.delete(rec["id"])


def test_a_run_id_cannot_reach_other_files(tmp_path):
    store = RunStore(tmp_path, summarise=compliance_store._summary)
    assert store.get("../../main") is None and not store.delete("not-an-id")
