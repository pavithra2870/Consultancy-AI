"""The router advises (a chat message that matches a passage is a question), questions are scoped to the documents they
name, and topic questions read more and let summaries of every level compete."""
from agents.rag_engine import BROAD_TOP_K, TOPIC_PROMPT, KnowledgeBase
from agents.router import match_documents, parse
from retrieval import HybridIndex
from tests.conftest import FakeReranker, ScriptedLLM

DOC = ("The data subject shall have the right to erasure of personal data without undue delay. "
       "The controller must erase the data where consent is withdrawn. ") * 4
BREACH = ("Controllers must notify the supervisory authority of a personal data breach within 72 hours. "
          "The notification must describe the nature of the breach. ") * 4
LONG = " ".join(f"Part {i} explains topic{i} and how alpha{i} relates to beta{i} in this long handbook." for i in range(130))


def make_kb(encoder, llm, mode="baseline", **kw):
    return KnowledgeBase(index=HybridIndex(encoder=encoder, reranker=FakeReranker()), llm=llm, data_dir=None,
                         abstain_threshold=-1.0, mode=mode, **kw)


def route(**kw):
    return {"route": "question", "standalone": "", "parts": [], "reply": "", **kw}


# ── the router advises ───────────────────────────────────────────────────────

async def test_a_chat_message_that_matches_a_passage_is_treated_as_a_question(encoder):
    llm = ScriptedLLM(routes=[route(route="chat", reply="Hi!")])
    kb = make_kb(encoder, llm); kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("right to erasure of personal data")
    assert res["route"] == "question" and "recheck" in res["steps"] and res["cited"] == [1] and llm.of("chat") == []


async def test_a_greeting_stays_chat(encoder):
    llm = ScriptedLLM(routes=[route(route="chat", reply="Hi!")])
    kb = make_kb(encoder, llm); kb.ingest(DOC, "gdpr.txt")
    res = await kb.query("hello there")
    assert res["route"] == "chat" and res["answer"] == "Hi!" and "recheck" not in res["steps"]


# ── scoping to the documents a message names ─────────────────────────────────

async def test_a_question_naming_a_document_searches_only_that_document(encoder):
    llm = ScriptedLLM(routes=[route(documents=["gdpr.txt"])])
    kb = make_kb(encoder, llm); kb.ingest(DOC, "gdpr.txt"); kb.ingest(BREACH, "breach.txt")
    res = await kb.query("personal data in the gdpr file")
    assert res["scope"] == ["gdpr.txt"] and {s["source"] for s in res["sources"]} == {"gdpr.txt"}
    free_kb = make_kb(encoder, ScriptedLLM(routes=[route()])); free_kb.ingest(DOC, "gdpr.txt")
    assert (await free_kb.query("personal data"))["scope"] == []


async def test_an_overview_naming_a_document_reads_only_that_document(encoder):
    llm = ScriptedLLM(routes=[route(route="overview", documents=["breach.txt"])])
    kb = make_kb(encoder, llm); kb.ingest(DOC, "gdpr.txt"); kb.ingest(BREACH, "breach.txt")
    res = await kb.query("what are the important points of the breach file")
    assert res["route"] == "overview" and {s["source"] for s in res["sources"]} == {"breach.txt"}


def test_document_names_from_the_model_are_matched_to_real_sources():
    sources = ["AI-AGENTS-GUIDE.pdf", "Alex-Xu-System-Design.pdf", "Quadcopter-Dynamics.pdf"]
    assert match_documents(["Alex-Xu-System-Design.pdf"], sources) == ["Alex-Xu-System-Design.pdf"]
    assert match_documents(["system design"], sources) == ["Alex-Xu-System-Design.pdf"]            # partial name
    assert match_documents(["alex xu system design pdf"], sources) == ["Alex-Xu-System-Design.pdf"]
    assert match_documents(["nonexistent.pdf", "ai"], sources) == []                               # unknown or too short: dropped
    assert match_documents("not a list", sources) == [] and match_documents(None, sources) == []


def test_parse_keeps_documents_only_for_non_chat_routes():
    out = '{"route":"topic","documents":["guide"]}'
    msg = "what is in the agents guide"
    assert parse(out, msg, ["AI-AGENTS-GUIDE.pdf"]).documents == ["AI-AGENTS-GUIDE.pdf"]
    assert parse(out, msg, ["AI-AGENTS-GUIDE.pdf"]).route == "topic"
    assert parse('{"route":"chat","documents":["guide"],"reply":"hi"}', msg, ["guide.pdf"]).documents == []
    assert parse(out, msg).documents == []                                                          # no source list: nothing to match


def test_a_document_the_message_never_mentions_is_dropped():
    out = '{"route":"question","documents":["AI-AGENTS-GUIDE.pdf"]}'
    src = ["AI-AGENTS-GUIDE.pdf", "Alex-Xu-System-Design.pdf"]
    assert parse(out, "How many bits does each part of a Snowflake-style unique ID use?", src).documents == []   # made-up scope
    assert parse(out, "How many bits does each part use?", src).documents == []
    assert parse(out, "what do the agents say about memory", src).documents == ["AI-AGENTS-GUIDE.pdf"]
    rewrite = '{"route":"topic","standalone":"How to scale from zero to millions of users in the AI Agents Guide?","documents":["AI-AGENTS-GUIDE.pdf"]}'
    d = parse(rewrite, "scale from zero to millions of users", src)
    assert d.documents == [] and d.standalone == "scale from zero to millions of users"                      # the model's rewrite is not the user naming it


def test_parse_reads_the_subject_search_only_for_question_and_topic():
    assert parse('{"route":"topic","documents":["handbook.pdf"],"search":" pricing "}', "in the handbook, pricing", ["handbook.pdf"]).search == "pricing"
    assert parse('{"route":"overview","search":"pricing"}', "m").search == "" and parse('{"route":"topic","search":5}', "m").search == ""


async def test_the_subject_alone_is_searched_too(encoder):
    llm = ScriptedLLM(routes=[route(route="topic", documents=["gdpr.txt"], search="breach notification")])
    kb = make_kb(encoder, llm); kb.ingest(DOC, "gdpr.txt"); kb.ingest(BREACH, "gdpr.txt")
    seen = []
    real = kb.retrieve
    kb.retrieve = lambda q, *a, **k: (seen.append(q), real(q, *a, **k))[1]
    await kb.query("in the gdpr file what is the guide on breach notification")
    assert "breach notification" in seen and any("guide" in q for q in seen)


# ── topic route ──────────────────────────────────────────────────────────────

async def test_a_topic_question_reads_more_and_uses_the_topic_prompt(encoder):
    llm = ScriptedLLM(routes=[route(route="topic")], answer="It explains topic3 [1].")
    kb = make_kb(encoder, llm, "both"); await kb.ingest_with_summaries(LONG, "handbook.pdf")
    res = await kb.query("what does the handbook say about topic3 and alpha3")
    assert res["route"] == "topic" and "topic" in res["steps"] and len(res["sources"]) <= BROAD_TOP_K
    assert llm.of("answer")[-1]["messages"][0]["content"] == TOPIC_PROMPT


def test_broad_search_lets_summaries_compete_without_a_penalty(encoder):
    kb = make_kb(encoder, ScriptedLLM(routes=[route()]), "both")
    kb.index.add(["handbook explains topic3 alpha3 beta3 and topic3 again"], [{"source": "h", "chunk": 0}])
    kb.index.add(["Summary: topic3 alpha3 beta3 handbook explains topic3"], [{"source": "h", "chunk": -1, "kind": "summary", "level": 1}])
    narrow = {h["text"]: h["score"] for h in kb.retrieve("topic3 alpha3 beta3 handbook", top_k=5)}
    broad = {h["text"]: h["score"] for h in kb.retrieve("topic3 alpha3 beta3 handbook", top_k=5, broad=True)}
    s = next(t for t in broad if t.startswith("Summary"))
    assert broad[s] > narrow[s]                                                                     # same summary, no penalty when broad


def test_a_weighted_query_counts_for_more_in_the_merge(encoder):
    kb = make_kb(encoder, ScriptedLLM(routes=[route()]))
    kb.ingest(DOC, "a.txt"); kb.ingest(BREACH, "b.txt")
    qa, qb = "erasure of personal data without undue delay", "notify the supervisory authority of a personal data breach"
    first_a = kb.retrieve_fused([qa, qb], top_k=1, weights=[3.0, 1.0])[0]["source"]
    first_b = kb.retrieve_fused([qa, qb], top_k=1, weights=[1.0, 3.0])[0]["source"]
    assert (first_a, first_b) == ("a.txt", "b.txt")


async def test_a_topic_whose_subject_is_the_documents_own_title_is_an_overview(encoder):
    llm = ScriptedLLM(routes=[route(route="topic", documents=["gdpr.txt"], search="gdpr")])
    kb = make_kb(encoder, llm); kb.ingest(DOC, "gdpr.txt"); kb.ingest(BREACH, "breach.txt")
    res = await kb.query("give me the important points from the gdpr file")
    assert res["route"] == "overview" and {s["source"] for s in res["sources"]} == {"gdpr.txt"}
    other = ScriptedLLM(routes=[route(route="topic", documents=["gdpr.txt"], search="erasure")])
    kb2 = make_kb(encoder, other); kb2.ingest(DOC, "gdpr.txt")
    assert (await kb2.query("what does the gdpr file say about erasure"))["route"] == "topic"        # a real subject stays a topic
