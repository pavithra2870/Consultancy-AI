"""Due diligence: the model's claims are checked against the filing; invented figures never reach the result."""
import json

import pytest

import llm_client
from agents import diligence_agent as dd
from agents.diligence_grounding import (
    Source, claim_figures, cosine_duplicates, drop_unsupported_sentences, numbers_check, quote_found,
)
from retrieval import HybridIndex
from tests.conftest import FakeEncoder, FakeReranker

FILING = """
ACME CORP ANNUAL REPORT

ITEM 1A. RISK FACTORS
We have a history of operating losses and there is substantial doubt about our ability to continue as a going concern.
Our largest customer accounted for 42% of revenue in 2019 and may reduce its orders at any time.
We depend on a small number of suppliers for key components and have no long-term supply contracts in place today.

ITEM 7. LIQUIDITY AND CAPITAL RESOURCES
For the year ended December 31, 2019 the Company reported a net loss of $1,934,133 and ended the year with an
accumulated deficit of $125,105,539. At December 31, 2019 the Company had $3,300,600 of cash and approximately
$424,000 of availability on its credit facility. The credit facility has a maximum size of $2,000,000.
Management believes that existing cash and the remaining availability under the facility will fund operations only
for a limited period, and the Company will need to raise additional capital or reduce its spending to continue.

NOTE 9. DEBT
The Heritage Bank loan agreement contains covenants that restrict the incurrence of debt, granting of liens and
the sale of assets. A violation of any covenant could result in an event of default and acceleration of amounts owed.
""" * 2 + "\n".join(f"Filler paragraph number {i} about unrelated office logistics and facilities." for i in range(80))


def source():
    return Source(FILING)


# ── the checker ──────────────────────────────────────────────────────────────

def test_figures_are_supported_at_the_precision_the_claim_states():
    s = source()
    assert numbers_check("accumulated deficit of $125.1 million", s)[1] == []          # rounded
    assert numbers_check("accumulated deficit of $125,105,539", s)[1] == []            # exact
    assert numbers_check("cash of $3.3 million", s)[1] == []
    assert numbers_check("accumulated deficit of $101 million", s)[1] == ["$101 million"]
    assert numbers_check("a net loss of $14.2 million", s)[1] == ["$14.2 million"]
    assert numbers_check("42% of revenue", s)[1] == [] and numbers_check("55% of revenue", s)[1] == ["55%"]


def test_a_small_number_is_not_read_as_millions_unless_the_filing_prints_in_thousands():
    s = Source("Revenue was 101 for the period. Total assets 2,500.")
    assert numbers_check("revenue of $101 million", s)[1] == ["$101 million"]
    k = Source("(in thousands) Total revenue 101,000 and net loss (14,200)")
    assert numbers_check("revenue of $101 million", k)[1] == [] and numbers_check("net loss of $14.2 million", k)[1] == []
    assert Source("sales of 3.6 million units").numbers.__contains__(3_600_000.0)


def test_years_days_and_small_counts_are_not_figures():
    assert claim_figures("in 2019, on December 31, across 3 segments and 12 sites") == []
    assert [f["text"] for f in claim_figures("net loss of $1,934,133 in 2019")] == ["$1,934,133"]


def test_a_quote_must_really_be_in_the_filing():
    s = source()
    assert quote_found("there is substantial doubt about our ability to continue as a going concern", s)
    assert quote_found("We have a history of operating losses and there is substantial doubt about our ability to "
                       "continue as a going concern.", s)
    assert not quote_found("The company has plenty of cash and no debt whatsoever to speak of", s)
    assert not quote_found("going concern", s)                                         # too short to prove anything


def test_a_table_row_is_a_valid_short_quote_for_a_figure_but_a_short_sentence_is_not():
    s = Source("Net loss $ (23,253) $ (13,948) Basic and diluted net loss per share $ (1.06) The company has no revenue.")
    assert quote_found("Net loss $ (23,253)", s, min_words=3)
    assert not quote_found("Net loss $ (99,999)", s, min_words=3)             # same words, a figure the filing does not hold
    assert not quote_found("Net loss $ (23,253)", s)                           # the default minimum still applies
    assert not quote_found("no revenue", s, min_words=3)                       # two words


def test_a_fact_with_a_figure_may_quote_a_table_row_a_fact_without_one_may_not():
    s = Source("Cash and cash equivalents $ 536 $ 942 and the Company was in compliance with its covenants at year end.")
    assert dd._verify_fact({"label": "Cash", "value": "$536", "quote": "Cash and cash equivalents $ 536"}, s)
    assert not dd._verify_fact({"label": "Cash", "value": "$999", "quote": "Cash and cash equivalents $ 999"}, s)
    assert not dd._verify_fact({"label": "Status", "value": "in compliance", "quote": "in compliance with"}, s)


def test_sentences_with_unsupported_figures_are_removed_the_rest_stay():
    s = source()
    text, dropped = drop_unsupported_sentences("Net loss was $1.9 million. Cash was $14.5 million. Going concern doubt exists.", s)
    assert text == "Net loss was $1.9 million. Going concern doubt exists." and dropped == 1


def test_duplicates_are_found_by_meaning():
    import numpy as np
    v = np.array([[1, 0], [0.99, 0.14], [0, 1]], dtype="float32")
    v = v / np.linalg.norm(v, axis=1, keepdims=True)
    assert cosine_duplicates(v, 0.9) == [1]


# ── sections ─────────────────────────────────────────────────────────────────

def test_chunks_know_their_section_and_short_headings_do_not_tear_a_statement_apart():
    chunks = dd._build_chunks(FILING)
    secs = {c["section"] for c in chunks}
    assert any("RISK FACTORS" in s for s in secs) and any("LIQUIDITY" in s for s in secs)
    liquidity = [c for c in chunks if "accumulated deficit" in c["text"]]
    assert liquidity and all("LIQUIDITY" in c["section"] for c in liquidity)
    assert dd._is_heading("ITEM 7. MANAGEMENT'S DISCUSSION") and dd._is_heading("NOTE 9. DEBT")
    assert not dd._is_heading("We reported a net loss for the year.")


# ── key figures: which verified fact is the cash, the equity ... ──────────────

def fact(label, value, quote, topic="financials"):
    return {"label": label, "value": value, "period": "2019", "quote": quote, "topic": topic}


def test_a_figure_is_classified_by_what_the_text_just_before_it_says():
    cash = fact("Cash", "$ 140,233", "Cash and cash equivalents $ 140,233 $ 42,410 $ 41,504 Working capital $ 303,005")
    wc = fact("Cash and cash equivalents", "$ 162,772",
              "Working capital, excluding cash and cash equivalents $ 162,772 $ 160,783 $ 147,063")
    assert dd._key_of(cash) == "cash"
    assert dd._key_of(wc) is None                                   # a different item that merely mentions cash
    assert dd._key_of(fact("x", "4,441,849", "Total stockholders' equity 4,441,849 6,236,720")) == "equity"
    assert dd._key_of(fact("x", "(125,105,539)", "Accumulated deficit (125,105,539) (123,171,406)")) == "accumulated_deficit"
    assert dd._key_of(fact("x", "(1,875,846)", "Net Cash Used In Operating Activities (1,875,846) (3,945,742)")) == "operating_cf"
    assert dd._key_of(fact("x", "$1,591,834", "Net sales $ 1,591,834 $ 1,444,609")) == "revenue"
    assert dd._number("(12,223)") == -12223 and dd._number("$ (11,247)") == -11247 and dd._number("$3.6 million") == 3_600_000


def test_the_same_filing_gives_the_same_verdict_because_it_follows_signals():
    S = {"going_concern": False, "covenants": "unknown", "negative_equity": False, "runway_months": None}
    crit = [{"severity": "CRITICAL"}]
    assert dd._verdict({**S, "going_concern": True, "runway_months": 0.6}, crit, True)[0] == "Decline"
    assert dd._verdict({**S, "going_concern": True, "runway_months": 21.0}, crit, True)[0] == "Caution"
    assert dd._verdict({**S, "going_concern": True, "runway_months": 6.2}, crit, True)[0] == "Caution"
    assert dd._verdict({**S, "covenants": "breach", "negative_equity": True}, [], True)[0] == "Decline"
    assert dd._verdict({**S, "covenants": "compliant"}, [{"severity": "MEDIUM"}] * 9, True)[0] == "Proceed"   # many minor risks do not decide
    assert dd._verdict(S, [{"severity": "HIGH"}] * 3, True)[0] == "Caution"
    assert dd._verdict(S, [], False)[0] == "Inconclusive"
    assert "going concern" in dd._verdict({**S, "going_concern": True}, [], True)[1]


def test_signals_come_from_verified_quotes_and_figures():
    facts = [fact("Cash", "$ 536", "Cash and cash equivalents $ 536 $ 942"),
             fact("Equity", "(12,223)", "Total stockholders' equity (deficit) (12,223) 5,016"),
             fact("Op cash", "$ (11,247)", "Total net cash used in operating activities $ (11,247) $ (12,388)"),
             fact("Compliance", "in compliance", "the Company was in compliance with all financial covenants.", "debt")]
    key = dd._key_figures(facts)
    sig = dd._signals(facts, [{"quote": "there is substantial doubt about the Company's ability to continue as a going concern"}], key)
    assert sig["going_concern"] and sig["negative_equity"] and sig["covenants"] == "compliant"
    assert sig["runway_months"] == pytest.approx(0.6, abs=0.1)
    hedge = dd._signals([], [{"quote": "A violation of any of these covenants could result in an event of default."}], {})
    assert hedge["covenants"] == "unknown" and not hedge["going_concern"]       # "could" is not a breach


def test_severity_follows_what_the_quote_says_happened():
    assert dd._calibrate("CRITICAL", "there is substantial doubt about our ability to continue as a going concern") == "CRITICAL"
    assert dd._calibrate("CRITICAL", "A violation of any covenant could result in an event of default") == "MEDIUM"
    assert dd._calibrate("CRITICAL", "Accumulated deficit (125,105,539) (123,171,406)") == "HIGH"
    assert dd._calibrate("HIGH", "Our customers may reduce their orders at any time") == "MEDIUM"
    assert dd._calibrate("LOW", "anything") == "LOW"


def test_a_covenant_breach_needs_a_covenant_and_a_statement_not_a_possibility():
    food = {"quote": "we are subject to food safety rules and if we are not in compliance we may face fines"}
    hedge = {"quote": "A violation of any covenant could mean we are in default under the credit facility"}
    other = {"quote": "The company is not in compliance with applicable food safety regulations"}      # no covenant involved
    stated = {"quote": "As of year end the Company was not in compliance with its financial covenants and is in default"}
    ok = {"quote": "As of December 27, 2019, we were in compliance with all financial covenants."}
    assert dd._signals([], [food, hedge, other], {})["covenants"] == "unknown"
    assert dd._signals([], [stated], {})["covenants"] == "breach"
    assert dd._signals([], [ok, hedge], {})["covenants"] == "compliant"                                # a hypothetical does not undo a statement


def test_critical_needs_a_stated_event_and_a_hedged_default_is_not_one():
    assert dd._calibrate("CRITICAL", "If we are in default under our credit facility, lenders could accelerate repayment") == "MEDIUM"
    assert dd._calibrate("CRITICAL", "The Company was in default on its senior note at year end") == "CRITICAL"
    assert dd._calibrate("CRITICAL", "We may not be able to continue as a going concern if we cannot raise capital") == "CRITICAL"


def test_a_sentence_is_never_used_as_a_key_figure_and_the_debt_line_lists_debt_only():
    text = fact("Cash resources", "cash resources will provide sufficient funding into early 2021",
                "revenue and cash resources will provide sufficient funding into early 2021")
    assert dd._key_figures([text]) == {}
    loan = {"label": "Term loan outstanding", "value": "$238,129", "period": "2019", "topic": "debt", "quote": "q"}
    junk = [{"label": "Common stock issued and outstanding", "value": "23,174,228", "period": "", "topic": "debt", "quote": "q"},
            {"label": "Weighted average borrowing rate", "value": "4.75%", "period": "", "topic": "debt", "quote": "q"},
            {"label": "Maturity date", "value": "$2024", "period": "", "topic": "debt", "quote": "q"}]
    line = dd._summary({}, [loan] + junk, [], {"going_concern": False, "covenants": "unknown"}, False)
    assert "Term loan outstanding" in line and "Common stock" not in line and "4.75" not in line and "Maturity" not in line


# ── the whole pipeline with a model that sometimes lies ───────────────────────

GOOD_LOSS = {"label": "Net loss", "value": "$1,934,133", "period": "2019",
             "quote": "the Company reported a net loss of $1,934,133 and ended the year with an accumulated deficit of $125,105,539"}
INVENTED_DEFICIT = {"label": "Accumulated deficit", "value": "$101 million", "period": "2019",
                    "quote": "an accumulated deficit of approximately $101 million as of December 31, 2019"}
WRONG_NUMBER_RIGHT_QUOTE = {"label": "Cash", "value": "$14.5 million", "period": "2019",
                            "quote": "At December 31, 2019 the Company had $3,300,600 of cash and approximately $424,000 of availability on its credit facility"}
GOING_CONCERN = {"category": "Financial", "risk": "Going concern doubt", "severity": "CRITICAL",
                 "quote": "there is substantial doubt about our ability to continue as a going concern",
                 "impact": "Cash is limited. Losses reach $14.2 million.", "recommendation": "Review the financing plan."}
GOING_CONCERN_AGAIN = {**GOING_CONCERN, "risk": "Substantial doubt about continuing as a going concern", "impact": ""}
INVENTED_RISK = {"category": "Legal", "risk": "Pending class action", "severity": "HIGH",
                 "quote": "a class action was filed against the Company in the Southern District of New York last spring",
                 "impact": "", "recommendation": ""}
CONCENTRATION = {"category": "Operational", "risk": "Customer concentration", "severity": "CRITICAL",
                 "quote": "Our largest customer accounted for 42% of revenue in 2019 and may reduce its orders at any time.",
                 "impact": "Revenue could fall sharply.", "recommendation": "Check the contract."}
SUPPLIERS = {"category": "Operational", "risk": "Supplier dependence", "severity": "HIGH",
             "quote": "We depend on a small number of suppliers for key components and have no long-term supply contracts in place today.",
             "impact": "", "recommendation": ""}


class Scripted:
    """Answers each topic call from a table (keyed by the topic title); every prompt is recorded."""

    def __init__(self, by_topic):
        self.by_topic, self.prompts = by_topic, []

    async def __call__(self, prompt, temperature=None, max_tokens=None):
        self.prompts.append(prompt)
        for title, payload in self.by_topic.items():
            if f"TOPIC: {title}" in prompt:
                return json.dumps(payload)
        return json.dumps({"facts": [], "risks": []})


@pytest.fixture
def pipeline(monkeypatch):
    monkeypatch.setattr(dd, "_new_index", lambda: HybridIndex(encoder=FakeEncoder(), reranker=FakeReranker()))
    monkeypatch.setattr(dd, "_extract_nlp_entities", lambda text: [])

    def run(by_topic, query="going concern and liquidity"):
        import asyncio
        fake = Scripted(by_topic)
        monkeypatch.setattr(llm_client, "diligence_generate", fake)
        return asyncio.run(dd._run_pipeline(FILING, query)), fake
    return run


def test_invented_figures_and_quotes_never_reach_the_result(pipeline):
    result, _ = pipeline({"Financial statements": {"facts": [GOOD_LOSS, INVENTED_DEFICIT, WRONG_NUMBER_RIGHT_QUOTE], "risks": []},
                          "Going concern and liquidity": {"facts": [], "risks": [GOING_CONCERN, INVENTED_RISK]}})
    assert [f["label"] for f in result["facts"]] == ["Net loss"]                    # the other two were dropped
    risks = result["analysis"]["risks"]
    assert [r["risk"] for r in risks] == ["Going concern doubt"]                    # the invented class action is gone
    assert "14.2" not in risks[0]["impact"] and risks[0]["recommendation"] == "Review the financing plan."
    assert result["analysis"]["financial_highlights"] == ["Net loss: $1,934,133 (2019)"]
    v = result["verification"]
    assert v["verified"] == 2 and v["dropped"] == v["claims"] - 2 and v["dropped"] >= 3
    assert 0 < result["confidence"] < 1                                             # not 100% when claims were dropped


def test_the_summary_is_built_from_verified_figures_and_cannot_misread_them(pipeline):
    result, _ = pipeline({"Financial statements": {"facts": [GOOD_LOSS, WRONG_NUMBER_RIGHT_QUOTE], "risks": []},
                          "Going concern and liquidity": {"facts": [], "risks": [GOING_CONCERN]}})
    a = result["analysis"]
    assert "net income (loss) $1,934,133" in a["summary"] and "substantial doubt" in a["summary"]
    assert "14.5" not in a["summary"] and "deficit of" not in a["summary"]
    assert "14.2" not in a["worst_case_scenario"] and a["worst_case_scenario"].startswith('If "Going concern doubt"')
    assert a["verdict"] == "Caution" and "going concern" in a["verdict_reasoning"]


def test_repeated_risks_are_merged_and_severity_follows_the_quote(pipeline):
    result, _ = pipeline({"Going concern and liquidity": {"facts": [], "risks": [GOING_CONCERN, GOING_CONCERN_AGAIN]},
                          "Business and operating risks": {"facts": [], "risks": [CONCENTRATION, SUPPLIERS]}})
    risks = {r["risk"]: r["severity"] for r in result["analysis"]["risks"]}
    assert set(risks) == {"Going concern doubt", "Customer concentration", "Supplier dependence"}
    assert risks["Going concern doubt"] == "CRITICAL"                               # a stated event keeps its severity
    assert risks["Customer concentration"] == "MEDIUM"                              # "may reduce" is not an event: CRITICAL -> MEDIUM
    assert risks["Supplier dependence"] in ("HIGH", "MEDIUM")


def test_other_figures_are_listed_after_the_key_ones_and_debt_appears_in_the_summary(pipeline):
    credit = {"label": "Credit facility limit", "value": "$2,000,000", "period": "2014",
              "quote": "The credit facility has a maximum size of $2,000,000."}
    no_figure = {"label": "Compliance", "value": "in compliance", "period": "2019",
                 "quote": "The Heritage Bank loan agreement contains covenants that restrict the incurrence of debt, granting of liens"}
    result, _ = pipeline({"Financial statements": {"facts": [GOOD_LOSS], "risks": []},
                          "Debt and covenants": {"facts": [credit, no_figure], "risks": []}})
    assert [f["label"] for f in result["facts"]] == ["Net loss", "Credit facility limit"]   # a fact without a figure is not listed
    assert "Debt: Credit facility limit: $2,000,000" in result["analysis"]["summary"]


def test_the_risk_list_is_capped(pipeline, monkeypatch):
    monkeypatch.setattr(dd, "_MAX_RISKS", 1)
    result, _ = pipeline({"Business and operating risks": {"facts": [], "risks": [CONCENTRATION, SUPPLIERS]}})
    assert len(result["analysis"]["risks"]) == 1


def test_a_missing_core_figure_is_searched_for_and_asked_again(pipeline):
    result, fake = pipeline({"Financial statements": {"facts": [], "risks": []},
                             "Missing figures": {"facts": [GOOD_LOSS], "risks": []}})
    asked = [p for p in fake.prompts if "TOPIC: Missing figures" in p]
    assert len(asked) == 1 and "Net income (loss)" in asked[0] and "Cash and cash equivalents" in asked[0]
    assert [f["label"] for f in result["facts"]] == ["Net loss"]


def test_each_topic_is_asked_with_its_own_passages_and_the_analyst_focus(pipeline):
    _, fake = pipeline({}, query="covenant headroom")
    titles = ["Financial statements", "Debt and covenants", "Going concern and liquidity", "Legal and contingencies",
              "Business and operating risks", "Analyst focus"]
    for t in titles:
        assert sum(f"TOPIC: {t}" in p for p in fake.prompts) == 1
    assert any("covenant headroom" in p and "TOPIC: Analyst focus" in p for p in fake.prompts)
    debt = next(p for p in fake.prompts if "TOPIC: Debt and covenants" in p)
    assert "Heritage Bank" in debt and "Section: NOTE 9. DEBT" in debt


def test_when_nothing_verifies_the_result_says_so_instead_of_inventing(pipeline):
    result, _ = pipeline({})
    a = result["analysis"]
    assert a["verdict"] == "Inconclusive" and a["risks"] == [] and result["facts"] == [] and result["confidence"] == 0.0
    assert "Nothing in the filing could be verified" in a["summary"]


def test_a_total_model_failure_is_reported_not_hidden(monkeypatch):
    async def dead(prompt, temperature=None, max_tokens=None):
        return ""
    monkeypatch.setattr(dd, "_new_index", lambda: HybridIndex(encoder=FakeEncoder(), reranker=FakeReranker()))
    monkeypatch.setattr(dd, "_extract_nlp_entities", lambda text: [])
    monkeypatch.setattr(llm_client, "diligence_generate", dead)
    import asyncio
    result = asyncio.run(dd._run_pipeline(FILING, "x"))
    assert result["analysis"]["verdict"] == "Inconclusive" and "could not be completed" in result["analysis"]["summary"]
    assert result["confidence"] == 0.0 and result["analysis"]["risks"] == []     # no placeholder risk is added
