"""
RAG generation quality with the real local LLM (.env OLLAMA_MODEL) on a SQuAD v2 sample.

  answer_contains_gold   gold answer string appears in the answer (answerable questions)
  citation_hit           the gold paragraph is among the passages the answer cited
  faithfulness           share of answer sentences entailed (NLI ≥ 0.5) by the passages they cite
  abstention_accuracy    out-of-corpus questions refused / answerable questions answered
"""
from __future__ import annotations

import asyncio
import re

import llm_client
from agents.rag_engine import KnowledgeBase
from evals.metrics import mean, percentile
from evals.suites.squad import load, sample
from nli import nli_probs
from retrieval import HybridIndex, split_sentences


def _norm(s: str) -> str:
    return re.sub(r"\W+", " ", s.lower()).strip()


async def _run(limit: int) -> dict:
    passages, questions = load()
    articles = sorted({p["article"] for p in passages})
    held_out = set(articles[::max(1, len(articles) // 6)][:6])
    kept = [p for p in passages if p["article"] not in held_out]

    index = HybridIndex()
    index.add([p["text"] for p in kept], [{"source": f"p{p['id']}", "pid": p["id"]} for p in kept])
    # The router is off here: this suite measures retrieval + answering on standalone questions, as before.
    kb = KnowledgeBase(index=index, llm=llm_client.ollama_chat, data_dir=None, use_router=False)

    ans_q = sample([q for q in questions if q["answerable"] and q["article"] not in held_out], max(1, limit * 3 // 4))
    ooc_q = sample([q for q in questions if q["article"] in held_out], max(1, limit // 4))

    rows, lat = [], []
    for q in ans_q + ooc_q:
        res = await kb.query(q["q"], session_id=f"eval-{len(rows)}", top_k=4)
        lat.append(res["processing_time_ms"])
        rows.append((q, res))

    contains, cit_hit, faith, refused_ooc, answered_in, refused_in = [], [], [], [], [], 0
    examples = []
    cited_total = 0
    for q, res in rows:
        if q["answerable"] and q["article"] not in held_out:
            answered_in.append(not res["abstained"])
            if res["abstained"]:
                refused_in += 1
                continue
            contains.append(any(_norm(a) in _norm(res["answer"]) for a in q["answers"]))
            cited = [res["sources"][i - 1] for i in res["cited"]]
            cited_total += bool(cited)
            gold_text = next(p["text"] for p in passages if p["id"] == q["passage_id"])
            cit_hit.append(any(c["text"] == gold_text for c in cited))
            sents = [s for s in split_sentences(res["answer"]) if len(s.split()) >= 4]
            scores = []
            for s in sents:
                refs = [int(x) for x in re.findall(r"\[(\d+)\]", s) if 1 <= int(x) <= len(res["sources"])] or res["cited"]
                claim = re.sub(r"\[\d+\]", "", s).strip()
                # NLI models are trained on sentence premises: check the claim against each sentence of the cited
                # passages and keep the best-supporting one.
                premises = [ps for r in refs[:3] for ps in split_sentences(res["sources"][r - 1]["text"])][:24]
                if premises and claim:
                    scores.append(max(p["entailment"] for p in nli_probs([(ps, claim) for ps in premises])))
            if scores:
                faith.append(mean(x >= 0.5 for x in scores))
                examples.append({"question": q["q"], "answer": res["answer"][:200], "gold": q["answers"][:2],
                                 "best_entailment": [round(x, 3) for x in scores]})
        else:
            refused_ooc.append(res["abstained"])

    return {
        "dataset": "SQuAD v2 dev sample, 6 articles held out",
        "n": len(rows),
        "metrics": {
            "llm_model": llm_client.settings()["model"],
            "answer_contains_gold": round(mean(contains), 4),
            "citation_hit_rate": round(mean(cit_hit), 4),
            "faithfulness": round(mean(faith), 4),
            "refusal_rate_out_of_corpus": round(mean(refused_ooc), 4),
            "wrongful_refusal_rate_in_corpus": round(refused_in / max(len(answered_in), 1), 4),
            "latency_p50_s": round(percentile(lat, 50) / 1000, 1),
            "latency_p95_s": round(percentile(lat, 95) / 1000, 1),
        },
        "tables": {"examples": examples[:10]},
        "notes": ["Requires Ollama. Faithfulness = NLI entailment of each answer sentence by the passages it cites.",
                  "Gold-containment is a strict string match, so it under-counts correct paraphrases."],
    }


async def _main(limit: int) -> dict:
    # one event loop for health check + generation: the shared httpx client is bound to the loop that created it
    if (await llm_client.check_ollama_health())["status"] != "online":
        raise RuntimeError("Ollama is offline — start it (`ollama serve`) to run the generation eval")
    return await _run(limit)


def run(limit=None) -> dict:
    llm_client._client = None
    return asyncio.run(_main(limit or 20))
