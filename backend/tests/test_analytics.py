"""Diligence extraction, eval metrics."""
import math

import pytest

from agents.diligence_agent import _classify_money_mention, _extract_financial_entities, _normalize_verdict
from evals import metrics as M


# ── diligence ────────────────────────────────────────────────────────────────

def test_money_category_uses_same_sentence_nearest_keyword():
    out = _extract_financial_entities("Operating expenses were $12.5 million. Total revenue was $80.1 million.")
    assert out["costs"] == ["$12.5 million"] and out["revenue"] == ["$80.1 million"]


def test_plural_keywords_and_other_bucket():
    out = _extract_financial_entities("Net sales rose. Borrowings totalled $5 million. Liabilities were $9 million.")
    assert out["debt"] == ["$5 million"] and out["liabilities"] == ["$9 million"]


def test_percentages_and_dates_extracted():
    out = _extract_financial_entities("Margin hit 42% on March 31, 2024.")
    assert "42%" in out["percentages"][0] and out["dates"]


def test_classify_money_mention_default_other():
    assert _classify_money_mention("a payment of money") == "other"


@pytest.mark.parametrize("raw,norm", [("do not proceed", "Decline"), ("Proceed with conditions", "Caution"),
                                      ("Approve", "Proceed"), ("", "Caution"), ("???", "Caution")])
def test_verdict_normalisation(raw, norm):
    assert _normalize_verdict(raw) == norm


# ── eval metrics ─────────────────────────────────────────────────────────────

def test_ranking_metrics():
    ranked = ["a", "b", "c", "d"]
    assert M.recall_at_k(ranked, {"c"}, 2) == 0.0 and M.recall_at_k(ranked, {"c"}, 3) == 1.0
    assert M.reciprocal_rank(ranked, {"c"}) == pytest.approx(1 / 3)
    assert M.ndcg_at_k(["a"], {"a"}) == 1.0
    assert M.ndcg_at_k(["x", "a"], {"a"}) == pytest.approx(1 / math.log2(3))


def test_prf_and_report():
    assert M.prf(8, 2, 2) == {"precision": 0.8, "recall": 0.8, "f1": 0.8}
    assert M.prf(0, 0, 0)["f1"] == 0.0
    rep = M.classification_report(["a", "a", "b", "b"], ["a", "b", "b", "b"], ["a", "b"])
    assert rep["accuracy"] == 0.75 and rep["per_class"]["b"]["recall"] == 1.0


def test_auroc_and_percentile():
    assert M.auroc([2, 3], [0, 1]) == 1.0 and M.auroc([1], [1]) == 0.5 and M.auroc([], [1]) == 0.0
    assert M.percentile([1, 2, 3, 4, 5], 50) == 3 and M.percentile([], 95) == 0.0
