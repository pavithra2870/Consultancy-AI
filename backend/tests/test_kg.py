import pytest

from agents.knowledge_graph import GraphStore, KnowledgeGraph, Triple, extract_triples, normalize_name


def T(s, p, o, st="ORG", ot="ORG", sent="x"):
    return Triple(s, st, p, o, ot, sent)


# ── canonicalisation / resolution ────────────────────────────────────────────

@pytest.mark.parametrize("raw,key", [("Apple Inc.", "apple"), ("The Microsoft Corporation", "microsoft"),
                                      ("Tim Cook's", "tim cook"), ("  Google LLC ", "google")])
def test_normalize_name(raw, key):
    assert normalize_name(raw) == key


def test_alias_merging():
    kg = KnowledgeGraph()
    a = kg._upsert_node("Tim Cook", "PERSON")
    assert kg._upsert_node("Cook", "PERSON") == a
    ibm = kg._upsert_node("International Business Machines", "ORG")
    assert kg._upsert_node("IBM", "ORG") == ibm


def test_different_entities_do_not_merge():
    kg = KnowledgeGraph()
    assert kg._upsert_node("Apple", "ORG") != kg._upsert_node("Apple Music", "PRODUCT")
    assert kg._upsert_node("John Smith", "PERSON") != kg._upsert_node("Jane Smith", "PERSON")


# ── triple extraction ────────────────────────────────────────────────────────

def triples(text):
    return {(t.subject, t.predicate, t.object) for t in extract_triples(text)}


def test_active_triple():
    assert ("Apple", "acquire", "Beats Electronics") in triples("Apple acquired Beats Electronics in 2014.")


def test_passive_with_agent_is_flipped():
    assert ("Facebook", "acquire", "Instagram") in triples("Instagram was acquired by Facebook.")


def test_apposition():
    assert ("Tim Cook", "ceo of", "Apple") in triples("Tim Cook, CEO of Apple, spoke in Cupertino.")


def test_prepositional_predicate():
    assert any(p == "compete with" for _, p, _ in triples("Netflix competes with Disney in streaming."))


def test_pronoun_resolution_uses_nearest_prior_entity():
    ts = triples("Satya Nadella leads Microsoft. He praised Google.")
    assert any(s == "Satya Nadella" and p == "praise" for s, p, _ in ts)


def test_no_triples_from_concept_only_sentences():
    assert triples("The big dog chased the small ball.") == set()


# ── graph queries ────────────────────────────────────────────────────────────

@pytest.fixture
def kg():
    g = KnowledgeGraph("t")
    g.add_triples([T("Apple", "acquire", "Beats"), T("Beats", "found by", "Dr Dre", "ORG", "PERSON"),
                   T("Google", "compete with", "Apple"), T("Tim Cook", "ceo of", "Apple", "PERSON", "ORG"),
                   T("Sun", "orbit", "Nothing")], "d1")
    return g


def test_support_and_evidence_accumulate():
    g = KnowledgeGraph()
    g.add_triples([T("Acme Corp", "acquire", "Beta Corp", sent="s1"), T("Acme Corp", "acquire", "Beta Corp", sent="s2")])
    (u, v, d), = g.g.edges(data=True)
    assert d["support"] == 2 and [e["sentence"] for e in d["evidence"]] == ["s1", "s2"]


def test_negation_is_a_separate_edge():
    g = KnowledgeGraph()
    g.add_triples([T("Acme", "acquire", "Beta"), Triple("Acme", "ORG", "acquire", "Beta", "ORG", "no", negated=True)])
    assert g.g.number_of_edges() == 2


def test_neighbors_depth(kg):
    d1 = {n["id"] for n in kg.neighbors("Apple", 1)["nodes"]}
    d2 = {n["id"] for n in kg.neighbors("Apple", 2)["nodes"]}
    assert d1 == {"apple", "beats", "google", "tim cook"} and "dr dre" in d2


def test_shortest_path_with_evidence(kg):
    res = kg.shortest_path("Google", "Dr Dre")
    assert res["path"] == ["google", "apple", "beats", "dr dre"] and res["hops"] == 3
    assert res["steps"][1]["direction"] == "forward"


def test_path_between_disconnected_nodes(kg):
    res = kg.shortest_path("Google", "Sun")
    assert res["path"] == [] and res["hops"] is None


def test_unknown_entity_returns_none(kg):
    assert kg.neighbors("Nonexistent") is None and kg.shortest_path("Apple", "Nope") is None


def test_search_ranks_exact_first(kg):
    assert kg.search("apple")[0]["id"] == "apple"
    assert kg.find_node("cook") == "tim cook"


def test_subgraph_payload_shape(kg):
    out = kg.subgraph_json()
    assert {"graph_id", "nodes", "edges"} <= set(out)
    assert all({"id", "label", "type", "importance", "community"} <= set(n) for n in out["nodes"])
    assert all(e["evidence"] is not None for e in out["edges"])


# ── persistence ──────────────────────────────────────────────────────────────

def test_store_roundtrip(kg, tmp_path):
    store = GraphStore(tmp_path)
    store._graphs["t"] = kg
    store.save(kg)
    fresh = GraphStore(tmp_path).get("t")
    assert fresh.stats()["nodes"] == kg.stats()["nodes"] and fresh.shortest_path("Google", "Dr Dre")["hops"] == 3
    assert [g["graph_id"] for g in GraphStore(tmp_path).list()] == ["t"]
    assert GraphStore(tmp_path).delete("t") and GraphStore(tmp_path).get("t") is None


def test_store_sanitises_ids(tmp_path):
    store = GraphStore(tmp_path)
    assert store.get("../../evil", create=True).graph_id.startswith("..")  # object created…
    store.save(store.get("../../evil"))
    assert all(p.parent == tmp_path for p in tmp_path.rglob("*.json"))      # …but file stays inside the dir


def test_a_corporate_suffix_before_a_capital_ends_the_sentence():
    ts = triples("Kestrel Motors Ltd. supplies batteries to Zephyr Inc. Cobalt Corp. supplies cobalt to Kestrel Motors Ltd.")
    assert any(s.startswith("Kestrel") and p == "supply to" for s, p, _ in ts)
    assert any(s.startswith("Cobalt") and p == "supply to" for s, p, _ in ts)


def test_dates_and_job_titles_are_not_nodes():
    ts = triples("Helio Cloud Inc. launched Helio Edge in February 2023. Stratus Inc. appointed Priya Nair as chief executive officer.")
    assert not any(o in ("February", "chief executive officer") for _, _, o in ts)


def test_we_and_our_resolve_to_the_company_named_most():
    ts = triples("Zephyr Mobility Inc. Annual Report. In March 2021, we acquired Orbit Payments Inc. Our chief executive officer is Anita Rao.")
    assert any(s.startswith("Zephyr") and p == "acquire" and o.startswith("Orbit") for s, p, o in ts)
    assert any(s == "Anita Rao" and p == "chief executive officer of" for s, p, _ in ts)
