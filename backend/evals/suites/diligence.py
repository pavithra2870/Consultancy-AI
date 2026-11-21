"""
Diligence financial extraction on generated filing paragraphs with known (amount, category) ground truth.
Each paragraph mixes money statements with distractors (percentages, dates, headcount).
"""
from __future__ import annotations

import random

from agents.diligence_agent import _extract_financial_entities
from evals.metrics import prf

TEMPLATES = {
    "revenue": ["Total revenue for fiscal year {y} was ${a} million.", "The company reported net sales of ${a} million.",
                "Annual turnover reached ${a} million.", "Gross profit for the period came to ${a} million."],
    "debt": ["The company has outstanding borrowings under its credit facility of ${a} million.",
             "Long-term debt totalled ${a} million at year end.", "A bond issue of ${a} million matures in 2027."],
    "liabilities": ["Contingent liabilities are estimated at ${a} million.", "Accounts payable obligations stood at ${a} million.",
                    "The balance sheet shows total liabilities of ${a} million."],
    "costs": ["Operating expenses were ${a} million.", "Capital expenditure for the year was ${a} million.",
              "Depreciation and amortization amounted to ${a} million."],
}
DISTRACTORS = ["Headcount grew 12% to 340 employees.", "The annual general meeting was held on March 31, 2024.",
               "Management expects margins to remain stable in Q2 2025.", "The board approved the plan on 14/02/2024.",
               "Customer retention improved to 94%."]


def run(limit=None) -> dict:
    n_docs = limit or 150
    tp = fp = fn = 0
    tp_amt = fp_amt = fn_amt = 0
    per_cat = {c: [0, 0, 0] for c in TEMPLATES}
    for seed in range(n_docs):
        rng = random.Random(seed)
        cats = rng.sample(list(TEMPLATES), 3)
        used = set()
        gold = set()
        sents = []
        for c in cats:
            a = f"{rng.randint(11, 989)}.{rng.randint(1, 9)}"
            while a in used:
                a = f"{rng.randint(11, 989)}.{rng.randint(1, 9)}"
            used.add(a)
            sents.append(rng.choice(TEMPLATES[c]).format(a=a, y=rng.choice([2022, 2023, 2024])))
            gold.add((f"${a} million", c))
            sents.append(rng.choice(DISTRACTORS))
        rng.shuffle(sents)
        out = _extract_financial_entities(" ".join(sents))
        pred = {(v, c) for c in TEMPLATES for v in out[c]}
        amounts_pred, amounts_gold = {v for v, _ in pred}, {v for v, _ in gold}
        tp += len(pred & gold); fp += len(pred - gold); fn += len(gold - pred)
        tp_amt += len(amounts_pred & amounts_gold); fp_amt += len(amounts_pred - amounts_gold); fn_amt += len(amounts_gold - amounts_pred)
        for c in TEMPLATES:
            g = {x for x in gold if x[1] == c}; p = {x for x in pred if x[1] == c}
            per_cat[c][0] += len(p & g); per_cat[c][1] += len(p - g); per_cat[c][2] += len(g - p)
    pair, amt = prf(tp, fp, fn), prf(tp_amt, fp_amt, fn_amt)
    return {
        "dataset": f"Generated filing paragraphs ({n_docs} docs, 3 money statements + distractors each)",
        "n": n_docs,
        "metrics": {
            "amount_extraction_f1": amt["f1"], "amount_recall": amt["recall"], "amount_precision": amt["precision"],
            "amount_and_category_f1": pair["f1"], "category_precision": pair["precision"], "category_recall": pair["recall"],
        },
        "tables": {"per_category": {c: prf(*v) for c, v in per_cat.items()}},
        "notes": ["Deterministic regex + context classifier (no LLM). Synthetic text, so real filings will score lower.",
                  "LLM-written risks/verdicts are not scored here — they have no ground truth."],
    }
