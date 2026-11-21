"""Knowledge-graph workspace API (extraction stubbed; graph logic is covered in test_kg_workspace)."""
from agents.knowledge_graph import Triple
from tests.test_api import client  # noqa: F401  (fixture)

SENT = "Microsoft acquired GitHub in 2018 for $7.5 billion."


def _file(name):
    return ("files", (name, SENT.encode(), "text/plain"))


def test_kg_workspace_api(client, monkeypatch):
    monkeypatch.setattr("agents.knowledge_graph.extract_triples",
                        lambda text: [Triple("Microsoft", "ORG", "acquire", "GitHub", "ORG", SENT)])
    r = client.post("/api/kg/ws/documents", files=[_file("a.txt"), ("files", ("x.docx", b"x", "application/zip"))]).json()
    assert r["results"][0]["new_edges"] == 1 and r["skipped"][0]["doc"] == "x.docx" and r["changes"]["doc"] == "a.txt"
    assert client.post("/api/kg/ws/documents", files=[_file("a.txt")]).json()["results"][0]["replaced"] is True
    assert client.post("/api/kg/ws/documents", files=[("files", ("x.docx", b"x", "application/zip"))]).status_code == 415

    assert [d["doc_id"] for d in client.get("/api/kg/ws/documents").json()] == ["a.txt"]
    assert client.get("/api/kg/ws/facets").json()["categories"] == {"ACQUISITION": 1}
    g = client.get("/api/kg/ws", params={"categories": "ACQUISITION", "types": "ORG"}).json()
    assert len(g["edges"]) == 1 and g["edges"][0]["year"] == 2018 and g["edges"][0]["amount"] == "$7.5 billion"
    assert client.get("/api/kg/ws", params={"categories": "COMPETITION"}).json()["edges"] == []
    assert client.get("/api/kg/ws/entity", params={"name": "Microsoft"}).json()["summary"]["acquired"] == ["GitHub"]
    assert client.get("/api/kg/ws/entity", params={"name": "Nobody"}).status_code == 404
    assert client.get("/api/kg/ws/deals").json()[0]["to"] == "GitHub"
    assert client.get("/api/kg/ws/changes").json()["doc"] == "a.txt"

    a = client.post("/api/kg/ws/ask", json={"question": "Who did Microsoft acquire?"}).json()
    assert a["grounded"] and "GitHub" in a["answer"] and a["passages"] == []

    csv = client.get("/api/kg/ws/export", params={"format": "csv"})
    assert csv.status_code == 200 and "attachment" in csv.headers["content-disposition"] and "ACQUISITION" in csv.text
    assert "<graphml" in client.get("/api/kg/ws/export", params={"format": "graphml"}).text
    assert client.get("/api/kg/ws/export", params={"format": "pdf"}).status_code == 422

    assert client.delete("/api/kg/ws/documents/a.txt").json()["stats"]["edges"] == 0
    assert client.delete("/api/kg/ws/documents/a.txt").status_code == 404
