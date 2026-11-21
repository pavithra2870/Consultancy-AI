"""The model-comparison suite: how routing is judged and how a model is switched in and out."""
import os

from evals.suites import rag_models as rmod


def test_routing_is_judged_only_on_answerable_questions():
    spec, whole, unans = {"group": "specific"}, {"group": "whole"}, {"group": "unanswerable"}
    assert rmod.routed_ok(spec, "question") is True and rmod.routed_ok(spec, "chat") is False
    assert rmod.routed_ok(whole, "overview") is True and rmod.routed_ok(whole, "chat") is False
    assert rmod.routed_ok(unans, "chat") is None and rmod.routed_ok(unans, "question") is None


def test_routing_summary_counts():
    rows = [
        {"id": "S1", "group": "specific", "route": "question", "fallback": False, "ok": True, "ms": 1000.0},
        {"id": "S2", "group": "specific", "route": "chat", "fallback": False, "ok": False, "ms": 3000.0},
        {"id": "W1", "group": "whole", "route": "overview", "fallback": False, "ok": True, "ms": 2000.0},
        {"id": "W2", "group": "whole", "route": "question", "fallback": True, "ok": True, "ms": 2000.0},
        {"id": "U1", "group": "unanswerable", "route": "chat", "fallback": False, "ok": None, "ms": 1000.0},
    ]
    s = rmod.routing_summary(rows)
    assert s["answerable_sent_to_documents"] == 0.75 and s["answerable_sent_to_chat"] == 1
    assert s["whole_doc_overview_route"] == 0.5 and s["unanswerable_sent_to_chat"] == 1 and s["unusable_router_output"] == 1


def test_use_model_switches_and_restores_the_environment(monkeypatch):
    monkeypatch.setenv("RAG_LLM", "nvidia")
    monkeypatch.setenv("OLLAMA_MODEL", "gemma3:4b")
    monkeypatch.setenv("ROUTER_MODEL", "gemma3:4b")
    monkeypatch.delenv("OLLAMA_TIMEOUT", raising=False)
    with rmod.use_model("phi4-mini:latest"):
        assert (os.environ["RAG_LLM"], os.environ["OLLAMA_MODEL"], os.environ["ROUTER_MODEL"]) == ("ollama", "phi4-mini:latest", "phi4-mini:latest")
    assert (os.environ["RAG_LLM"], os.environ["OLLAMA_MODEL"], os.environ["ROUTER_MODEL"]) == ("nvidia", "gemma3:4b", "gemma3:4b")
    assert "OLLAMA_TIMEOUT" not in os.environ
    with rmod.use_model("nvidia"):
        assert os.environ["RAG_LLM"] == "nvidia"


def test_answers_tables_hold_each_variants_answer_for_the_page():
    from evals.suites import rag_modes as rm
    qs = [{"id": "S1", "group": "specific", "q": "How many?"}]
    row = {"id": "S1", "answer": "x" * 900, "refused": False, "coverage": 1.0, "correct": True, "route": "question", "steps": "search", "ms": 2500.0}
    modes = rm.answers_table(qs, {"both|on": [row], "both|off": [row]})
    assert [v["name"] for v in modes[0]["variants"]] == ["both", "both (no router)"]
    assert len(modes[0]["variants"][0]["answer"]) == 500 and modes[0]["variants"][0]["s"] == 2.5
    models = rmod.answers_table(qs, {"gemma3:4b": [dict(row, answer_route="chat")]})
    assert models[0]["variants"][0]["name"] == "gemma3:4b" and models[0]["variants"][0]["route"] == "chat"


def test_suite_is_registered():
    from evals import runner
    assert "rag_models" in runner.SUITES and runner.SUITES["rag_models"][2] is True
