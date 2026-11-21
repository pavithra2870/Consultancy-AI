"""Deal & market intelligence layer: categories, workspaces, profiles, filters, questions, export."""
import pytest

from agents.knowledge_graph import GraphStore, KnowledgeGraph, Triple, categorize, deal_facts


def T(s, p, o, st="ORG", ot="ORG", sent="s", neg=False):
    return Triple(s, st, p, o, ot, sent, neg)


@pytest.mark.parametrize("rel,cat", [
    ("acquire", "ACQUISITION"), ("buy", "ACQUISITION"), ("take over", "ACQUISITION"), ("invest in", "INVESTMENT"),
    ("partner with", "PARTNERSHIP"), ("work with", "PARTNERSHIP"), ("compete with", "COMPETITION"),
    ("supply to", "SUPPLY"), ("sell to", "SUPPLY"), ("ceo of", "LEADERSHIP"), ("is ceo of", "LEADERSHIP"),
    ("lead", "LEADERSHIP"), ("launch", "LAUNCH"), ("orbit", "OTHER"), ("headquarter in", "OTHER"),
])
def test_categorize(rel, cat):
    assert categorize(rel) == cat


@pytest.mark.parametrize("sent,year,amount", [
    ("Microsoft acquired GitHub in 2018 for $7.5 billion.", 2018, "$7.5 billion"),
    ("Salesforce bought Slack for 27.7 billion dollars.", None, "27.7 billion"),
    ("Apple acquired Beats Electronics in 2014.", 2014, None),
    ("Nothing numeric here.", None, None),
])
def test_deal_facts(sent, year, amount):
    assert deal_facts(sent) == (year, amount)


@pytest.fixture
def ws():
    g = KnowledgeGraph("deals")
    g.add_triples([T("Microsoft", "acquire", "GitHub", sent="Microsoft acquired GitHub in 2018 for $7.5 billion."),
                   T("Satya Nadella", "lead", "Microsoft", "PERSON", "ORG", sent="Satya Nadella leads Microsoft."),
                   T("Google", "compete with", "Microsoft", sent="Google competes with Microsoft.")], "a.txt")
    g.add_triples([T("Microsoft", "invest in", "OpenAI", sent="Microsoft invested in OpenAI in 2019."),
                   T("Microsoft", "acquire", "GitHub", sent="GitHub was bought by Microsoft."),
                   T("Nvidia", "supply to", "Microsoft", sent="Nvidia supplies chips to Microsoft.")], "b.txt")
    return g


def test_edges_carry_category_year_amount_and_per_doc_support(ws):
    d = ws.g.get_edge_data("microsoft", "github")[0]
    assert d["category"] == "ACQUISITION" and d["year"] == 2018 and d["amount"] == "$7.5 billion"
    assert d["support"] == 2 and d["docs"] == {"a.txt": 1, "b.txt": 1}


def test_remove_document_subtracts_only_that_documents_evidence(ws):
    assert ws.remove_document("b.txt") and not ws.remove_document("b.txt")
    d = ws.g.get_edge_data("microsoft", "github")[0]
    assert d["support"] == 1 and list(d["docs"]) == ["a.txt"] and all(e["doc"] == "a.txt" for e in d["evidence"])
    assert "openai" not in ws.g and "nvidia" not in ws.g                  # edges only b.txt supported are gone
    assert ws.stats()["documents"] == 1


def test_add_document_is_idempotent(monkeypatch, ws):
    monkeypatch.setattr("agents.knowledge_graph.extract_triples", lambda text: [T("Acme", "acquire", "Beta", sent=text)])
    ws.add_document("Acme acquired Beta in 2020.", "c.txt")
    before = ws.stats()
    r = ws.add_document("Acme acquired Beta in 2020.", "c.txt")
    assert r["replaced"] and ws.stats() == before
    assert ws.g.get_edge_data("acme", "beta")[0]["support"] == 1


def test_changes_reports_new_vs_reinforced(ws):
    c = ws.changes()                                                      # latest = b.txt
    assert c["doc"] == "b.txt" and c["reinforced"] == 1
    assert {r["to"] for r in c["new_relations"]} == {"OpenAI", "Microsoft"}
    assert {e["label"] for e in c["new_entities"]} == {"OpenAI", "Nvidia"}


def test_profile_groups_deals_and_people(ws):
    p = ws.profile("microsoft")
    s = p["summary"]
    assert s["acquired"] == ["GitHub"] and s["investments"] == ["OpenAI"] and s["competitors"] == ["Google"]
    assert s["people"] == ["Satya Nadella"] and s["suppliers"] == ["Nvidia"]
    assert p["documents"] == ["a.txt", "b.txt"] and p["by_category"]["ACQUISITION"] == 1
    assert ws.profile("nobody") is None


def test_deals_feed_is_sorted_newest_first_and_only_deal_types(ws):
    deals = ws.deals()
    assert [d["category"] for d in deals] == ["INVESTMENT", "ACQUISITION"] and deals[0]["year"] == 2019
    assert [d["to"] for d in ws.deals("COMPETITION")] == ["Microsoft"]
    assert {d["to"] for d in ws.deals(doc="b.txt")} == {"OpenAI", "GitHub"}


def test_filters_on_graph_view(ws):
    only_acq = ws.subgraph_json(categories={"ACQUISITION"})
    assert {n["id"] for n in only_acq["nodes"]} == {"microsoft", "github"} and len(only_acq["edges"]) == 1
    people = ws.subgraph_json(types={"PERSON", "ORG"}, categories={"LEADERSHIP"})
    assert {n["id"] for n in people["nodes"]} == {"satya nadella", "microsoft"}
    assert {e["relation"] for e in ws.subgraph_json(doc="b.txt")["edges"]} == {"invest in", "acquire", "supply to"}
    assert [e["relation"] for e in ws.subgraph_json(min_support=2)["edges"]] == ["acquire"]


@pytest.mark.parametrize("q,expect", [
    ("Who did Microsoft acquire?", "GitHub"), ("Who competes with Microsoft?", "Google"),
    ("Who invested in OpenAI?", "Microsoft"), ("Who leads Microsoft?", "Satya Nadella"),
    ("How is Nvidia connected to Google?", "Microsoft"),
])
def test_ask_answers_from_graph_facts(ws, q, expect):
    out = ws.ask(q)
    assert out["grounded"] and expect in out["answer"] and all(f["doc"] for f in out["facts"])


def test_ask_filters_by_year_and_refuses_when_unsupported(ws):
    assert [f["to"] for f in ws.ask("What acquisitions happened in 2018?")["facts"]] == ["GitHub"]
    assert not ws.ask("What did Microsoft acquire in 1999?")["grounded"]
    assert not ws.ask("What is the weather like?")["grounded"]


def test_export_csv_and_graphml(ws):
    rows = ws.export_csv().strip().splitlines()
    assert rows[0].startswith("source,source_type,relation,category") and len(rows) == 1 + ws.g.number_of_edges()
    assert "ACQUISITION" in ws.export_csv() and "$7.5 billion" in ws.export_csv()
    xml = ws.export_graphml()
    assert xml.lstrip().startswith("<?xml") and "<graph" in xml and "microsoft" in xml


def test_persistence_roundtrip_keeps_workspace_state(ws, tmp_path):
    store = GraphStore(tmp_path)
    store.save(ws)
    again = GraphStore(tmp_path).get("deals")
    assert again.documents() == ws.documents() and again.changes()["doc"] == "b.txt"
    assert again.g.get_edge_data("microsoft", "github")[0]["docs"] == {"a.txt": 1, "b.txt": 1}


def test_loading_a_pre_workspace_save_backfills_fields():
    old = {"graph_id": "old", "docs": ["d1"],
           "nodes": [{"key": "a", "label": "A", "type": "ORG", "aliases": ["A"], "mentions": 1},
                     {"key": "b", "label": "B", "type": "ORG", "aliases": ["B"], "mentions": 1}],
           "edges": [{"u": "a", "v": "b", "relation": "acquire", "negated": False, "support": 1,
                      "evidence": [{"sentence": "A acquired B in 2010.", "doc": "d1"}]}]}
    kg = KnowledgeGraph.from_dict(old)
    d = kg.g.get_edge_data("a", "b")[0]
    assert d["category"] == "ACQUISITION" and d["docs"] == {"d1": 1} and kg.documents()[0]["doc_id"] == "d1"


def test_same_relation_in_different_years_is_a_separate_deal():
    g = KnowledgeGraph("y")
    g.add_triples([T("Microsoft", "invest in", "OpenAI", sent="Microsoft invested $1 billion in OpenAI in 2019."),
                   T("Microsoft", "invest in", "OpenAI", sent="Microsoft invested $10 billion in OpenAI in 2023."),
                   T("Microsoft", "invest in", "OpenAI", sent="Microsoft backed OpenAI again in 2023.")], "a")
    assert sorted((d["year"], d["support"]) for d in g.deals()) == [(2019, 1), (2023, 2)]
