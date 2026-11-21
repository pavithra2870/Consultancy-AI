"""Conversation router: JSON parsing, safe fallbacks, and what the model is shown."""
import json

import pytest

from agents.router import MAX_PARTS, Decision, build_prompt, parse, route_message
from tests.conftest import ScriptedLLM

MSG = "what about small companies?"


def J(**kw):
    return json.dumps(kw)


@pytest.mark.parametrize("route", ["chat", "question", "overview"])
def test_parse_each_simple_route(route):
    d = parse(J(route=route, standalone="Q?", parts=[], reply="hi"), MSG)
    assert d.route == route and d.standalone == "Q?" and d.parts == [] and not d.fallback


def test_parse_multi_part():
    d = parse(J(route="multi_part", standalone=MSG, parts=["a?", "b?"], reply=""), MSG)
    assert d.route == "multi_part" and d.parts == ["a?", "b?"]


def test_whole_flag_only_counts_for_multi_part():
    assert parse(J(route="multi_part", parts=["a?", "b?"], whole=True), MSG).whole is True
    assert parse(J(route="multi_part", parts=["a?", "b?"], whole="yes"), MSG).whole is False
    assert parse(J(route="multi_part", parts=["a?", "b?"]), MSG).whole is False
    assert parse(J(route="question", whole=True), MSG).whole is False
    assert parse(J(route="multi_part", parts=["only"], whole=True), MSG).whole is False      # downgraded to a question


def test_parse_tolerates_code_fences_and_chatter():
    d = parse('Sure! ```json\n{"route": "overview", "standalone": "x", "parts": []}\n``` hope that helps', MSG)
    assert d.route == "overview" and not d.fallback


@pytest.mark.parametrize("bad", ["", "not json", "{", "[1, 2]", "{}", J(route="dance"), J(route=None), "}{", J(route=3)])
def test_unusable_output_falls_back_to_a_plain_question_on_the_original_message(bad):
    d = parse(bad, MSG)
    assert d == Decision(route="question", standalone=MSG, parts=[], reply="", fallback=True)


def test_multi_part_with_fewer_than_two_parts_is_just_a_question():
    assert parse(J(route="multi_part", parts=["only one?"]), MSG).route == "question"
    assert parse(J(route="multi_part", parts=[]), MSG).route == "question"
    assert parse(J(route="multi_part"), MSG).parts == []


def test_parts_are_cleaned_and_capped():
    parts = ["a?", "", "  ", 5, None, "b?", "c?", "d?", "e?", "f?"]
    d = parse(J(route="multi_part", parts=parts), MSG)
    assert d.parts == ["a?", "b?", "c?", "d?"] and len(d.parts) == MAX_PARTS


def test_parts_are_dropped_for_other_routes():
    assert parse(J(route="question", parts=["a?", "b?"]), MSG).parts == []


@pytest.mark.parametrize("standalone", [None, "", "   ", 7, ["x"]])
def test_missing_or_bad_standalone_uses_the_original_message(standalone):
    assert parse(J(route="question", standalone=standalone), MSG).standalone == MSG


def test_bad_reply_type_is_ignored():
    assert parse(J(route="chat", reply=["x"]), "hey").reply == ""


def test_prompt_shows_documents_summary_recalled_and_recent_turns():
    msgs = build_prompt("and then?", ["a.pdf", "b.txt"], "User cares about GDPR.",
                        [{"q": "what is erasure", "a": "Deleting data."}],
                        [{"q": "older question", "a": "older answer"}])
    system, user = msgs[0]["content"], msgs[1]["content"]
    assert system.startswith("You are the front door")
    for want in ("a.pdf, b.txt", "User cares about GDPR.", "what is erasure", "Deleting data.", "older question", "and then?"):
        assert want in user


def test_prompt_when_nothing_is_indexed_or_remembered():
    user = build_prompt("hey", [], "", [], [])[1]["content"]
    assert "none uploaded yet" in user and "Summary" not in user and "Recent turns" not in user


async def test_route_message_asks_for_json_with_the_configured_model():
    llm = ScriptedLLM(routes=[dict(route="overview", standalone="s", parts=[], reply="")])
    d = await route_message("so what is this", llm, ["a.pdf"], model="phi4-mini")
    kw = llm.of("router")[0]
    assert d.route == "overview" and kw["json_mode"] is True and kw["model"] == "phi4-mini" and kw["temperature"] == 0.0


async def test_route_message_survives_an_offline_or_crashing_model():
    assert (await route_message("hello", ScriptedLLM(), [])).fallback          # model returned ""

    async def boom(**_):
        raise RuntimeError("down")
    d = await route_message("hello", boom, [])
    assert d.fallback and d.route == "question" and d.standalone == "hello"
