"""The scoring used by the RAG-modes comparison, and the question file itself."""
import json
from pathlib import Path

import pytest

from evals.suites import rag_modes as rm

Q_FILE = Path(rm.DATA) / "questions.json"


@pytest.mark.parametrize("answer,alt,want", [
    ("It has 6 degrees of freedom", "6", True), ("There are 16 of them", "6", False), ("six variables", "six", True),
    ("The **token bucket** works", "token bucket", True), ("a high-level design step", "high level design", True),
    ("HIGH LEVEL DESIGN", "high-level design", True), ("sticky sessions", "token bucket", False),
    ("It is 5.", "5", True), ("x5y", "5", False),
])
def test_has(answer, alt, want):
    assert rm.has(answer, alt) is want


def test_coverage_counts_each_required_fact_once():
    must = [["ixx"], ["iyy"], ["izz"]]
    assert rm.coverage("Ixx, Iyy and Izz", must) == 1.0
    assert rm.coverage("Only Ixx and izz here", must) == pytest.approx(2 / 3)
    assert rm.coverage("nothing", must) == 0.0
    assert rm.coverage("the server side", [["server", "servers"], ["client"]]) == 0.5       # any alternative counts


@pytest.mark.parametrize("answer,want", [
    ("The documents do not mention quantum computing.", True), ("That is not stated in the documents.", True),
    ("I can’t answer that from the indexed documents.", True), ("Canberra is the capital [1].", False),
    ("The quadcopter uses a 5000 mAh battery [2].", False),
    ("I'm a document Q&A assistant, so I can only answer questions based on the indexed documents.", True),
    ("That's a geography question, not about the documents. Ask me anything about AI agents.", True),
])
def test_says_not_stated(answer, want):
    assert rm.says_not_stated(answer) is want


def res(answer, abstained=False, steps=("search",), kinds=("text",)):
    return {"answer": answer, "abstained": abstained, "route": "question", "steps": list(steps), "processing_time_ms": 2000.0,
            "llm_calls": 2, "sources": [{"kind": k} for k in kinds]}


def test_score_specific_whole_and_unanswerable():
    s = rm.score({"id": "S", "group": "specific", "must": [["6"]]}, res("It has 6 [1]."))
    assert s["coverage"] == 1.0 and s["correct"] and s["calls"] == 2 and s["steps"] == "search"
    refused = rm.score({"id": "S", "group": "specific", "must": [["6"]]}, res("I can't answer that.", abstained=True))
    assert refused["coverage"] == 0.0 and not refused["correct"] and refused["refused"]
    w = rm.score({"id": "W", "group": "whole", "must": [["memory"], ["tool"]]}, res("It covers memory [1].", kinds=("summary", "text")))
    assert w["coverage"] == 0.5 and not w["correct"] and w["summary_sources"] == 1
    guess = rm.score({"id": "U", "group": "unanswerable"}, res("Canberra [1]."))
    ok = rm.score({"id": "U", "group": "unanswerable"}, res("x", abstained=True))
    said = rm.score({"id": "U", "group": "unanswerable"}, res("The documents do not mention it."))
    assert (guess["correct"], ok["correct"], said["correct"]) == (False, True, True) and guess["coverage"] is None
    off = rm.score({"id": "S", "group": "specific", "must": [["6"]]}, res("The language model is offline. Top retrieved", abstained=True))
    assert off["offline"]


def test_a_chat_reply_to_an_unanswerable_question_is_fine_unless_it_states_the_fact():
    q = {"id": "U", "group": "unanswerable", "guess": ["canberra"]}
    chat = dict(res("I only answer questions about your documents."), route="chat")
    assert rm.score(q, chat)["correct"]
    leaked = dict(res("Canberra, but ask me about your documents."), route="chat")
    assert not rm.score(q, leaked)["correct"]
    assert not rm.score(q, res("Canberra is the capital [1]."))["correct"]            # a document answer that is not a refusal


def test_an_answer_that_draws_on_another_document_is_not_correct_even_if_it_has_the_facts():
    q = {"id": "C", "group": "scoped", "must": [["scal"]], "avoid": ["quadcopter", "ai agent"]}
    clean = rm.score(q, res("It covers scaling [1]."))
    leaky = rm.score(q, res("It covers scaling [1] and an AI agent [2]."))
    assert clean["correct"] and not clean["leaked"] and leaky["coverage"] == 1.0 and leaky["leaked"] and not leaky["correct"]
    rows = [clean, leaky, rm.score({"id": "T", "group": "topic", "must": [["a"], ["b"]]}, res("a"))]
    s = rm.summarise(rows)
    assert s["scoped_clean"] == 0.5 and s["scoped_topics"] == 1.0 and s["topic_topics"] == 0.5


def test_summarise_groups_the_rows():
    rows = [rm.score({"id": "S1", "group": "specific", "must": [["6"]]}, res("6")),
            rm.score({"id": "W1", "group": "whole", "must": [["a"], ["b"]]}, res("a")),
            rm.score({"id": "U1", "group": "unanswerable"}, res("guess")),
            rm.score({"id": "U2", "group": "unanswerable"}, res("no", abstained=True))]
    s = rm.summarise(rows)
    assert (s["specific_facts"], s["whole_topics"], s["unanswerable_correct"], s["unanswerable_guessed"]) == (1.0, 0.5, 0.5, 0.5)
    assert s["latency_p50_s"] == 2.0 and s["model_calls_avg"] == 2 and s["offline_answers"] == 0


def test_question_file_is_well_formed():
    spec = json.loads(Q_FILE.read_text(encoding="utf-8"))
    qs = spec["questions"]
    assert len({q["id"] for q in qs}) == len(qs)
    for q in qs:
        assert q["group"] in rm.GROUPS and len(q["q"]) >= 3
        assert q["group"] == "scoped" or "avoid" not in q
        assert q["group"] != "scoped" or q["avoid"], q["id"]
        if q["group"] == "unanswerable":
            assert "must" not in q
        else:
            assert q["must"] and all(isinstance(g, list) and g and all(a == a.lower() for a in g) for g in q["must"]), q["id"]
    assert {q["group"] for q in qs} == set(rm.GROUPS)
    assert all((Path(rm.DATA) / d).exists() for d in spec["documents"])


def test_suite_is_registered_for_the_runner_and_the_api():
    from evals import runner
    assert "rag_modes" in runner.SUITES and runner.SUITES["rag_modes"][2] is True
