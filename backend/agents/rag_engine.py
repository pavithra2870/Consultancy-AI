"""
agents/rag_engine.py — Knowledge RAG: a conversation layer on top of one hybrid retrieval pipeline.

    message ─▶ router (one JSON model call, uses chat memory) ─▶ route
        chat        → short reply, no retrieval
        question    → retrieve with the message and its standalone rewrite, fuse, gate, answer with citations
        overview    → excerpts sampled across the documents, summary-style answer
        multi_part  → retrieve per sub-question, answer each part, mark the parts the documents don't cover
    memory  recent turns word for word + running summary + searchable archive, saved to disk

    retrieval   BM25 + dense → RRF → cross-encoder rerank (agents/retrieval, unchanged)
    guard       abstains (no answer call) when the best rerank score is below the threshold
"""
from __future__ import annotations

import asyncio
import hashlib
import logging
import os
import time
from pathlib import Path
from typing import Awaitable, Callable, Dict, List, Optional

from agents.memory import Memory, make_summarizer, tokens
from agents.rag_log import RagLog
from agents.router import Decision, route_message, subject_is_the_title
from retrieval import HybridIndex

logger = logging.getLogger(__name__)

DATA_DIR = Path(os.getenv("RAG_DATA_DIR", Path(__file__).resolve().parent.parent / "rag_data"))
ABSTAIN_THRESHOLD = float(os.getenv("RAG_ABSTAIN_THRESHOLD", "-3.0"))  # cross-encoder logit
ABSTAIN_MESSAGE = "I can't answer that from the indexed documents."
NOT_STATED = "Not stated in the documents."
NO_DOCS_MESSAGE = "There are no documents indexed yet. Upload a file first, then ask me about it."
RRF_K = 60
PART_TOP_K = 3

# RAG_MODE: how the chat reacts when the first search finds nothing good, and what is indexed at upload.
#   baseline   refuse                                              (the original behaviour)
#   ladder     rewrite and search again, then look across the document, before refusing
#   summaries  section/chapter/document summaries are indexed at upload and searched with the real text
#   both       summaries + ladder
MODES = ("baseline", "ladder", "summaries", "both")
RAG_MODE = os.getenv("RAG_MODE", "baseline").strip().lower()
WIDE_EXCERPTS = int(os.getenv("RAG_WIDE_EXCERPTS", "12"))      # excerpts for the "look across the document" step
SECTION_CHUNKS = 6                                             # chunks per section summary (about 600 words)
GROUP_SECTIONS = 8                                             # section summaries per chapter-level summary
MIN_CHUNKS_FOR_SUMMARIES = 8                                   # shorter documents are not summarised
MAX_SUMMARY_HITS = 3
SUMMARY_CANDIDATES = 6                                         # summaries re-ranked per search (fewer than text: it saves time)
SUMMARY_PENALTY = float(os.getenv("RAG_SUMMARY_PENALTY", "1.0"))   # a summary must beat real text by this much
SUMMARY_CONCURRENCY = 3
OVERVIEW_WORDS = int(os.getenv("RAG_OVERVIEW_WORDS", "1500"))     # word budget of summaries for whole-document questions
BROAD_TOP_K = 8                                                # passages for a question about a topic or chapter
BROAD_SUMMARY_HITS = 4                                         # summaries allowed into a topic search, with no penalty
CHAT_OVERRIDE_SCORE = float(os.getenv("RAG_CHAT_OVERRIDE", "0.0"))   # a "chat" message whose best passage scores this high is a question
# (measured: "difference between a 301 and a 302 redirect" scores +8.7; greetings, thanks, "what can you do" and general
#  knowledge questions all score below -1.2)

SECTION_PROMPT = (
    "You write a short summary of one section of a document, to be used in a search index. "
    "Write 2 to 3 plain sentences that name the topics, main ideas and key terms in the section, using the section's own words. "
    "Add nothing that is not in the section. Reply with the summary only."
)
GROUP_PROMPT = (
    "You write a short summary of a larger part of a document from the summaries of its sections, to be used in a search index. "
    "Write 3 to 4 plain sentences covering the main topics and ideas. Add nothing that is not in the summaries. Reply with the summary only."
)
REWRITE_PROMPT = (
    "You write one search query for a document search engine. The user's question did not match any passage well. "
    "Using the document names and the opening of each document, rewrite the question as a short query that uses the "
    "words the documents would use. Reply with the query only."
)
ENOUGH_PROMPT = (
    "You check whether excerpts from a user's documents contain information that answers a question, fully or in part. "
    "Judge only from the excerpts, never from what you know yourself. "
    "Reply with one word: yes (the excerpts answer it), partly (they answer some of it), or no (they say nothing that answers it)."
)
LADDER_PROMPT = (
    "The numbered excerpts below are the closest material found in the user's document(s), but the search did not match the "
    "question closely. Use ONLY these excerpts. Cite every claim with its number in square brackets, e.g. [1] or [2][3]. "
    "If the excerpts answer all or part of the question, give that part and say plainly what the excerpts do not state. "
    f"If the excerpts contain nothing relevant to the question, reply with only this sentence: \"{ABSTAIN_MESSAGE}\" "
    "Do not use outside knowledge and do not guess."
)

TOPIC_PROMPT = (
    "The numbered passages below are from the user's document(s). Some are marked 'summary': they give the overview of a "
    "section; the others are the document's own text. Explain what the documents say about the subject of the question, "
    "in a few clear points, using ONLY these passages. Cite every claim with its number in square brackets, e.g. [1] or [2][3]. "
    "If the passages cover only part of it, say plainly what they do not state. "
    f"If they contain nothing relevant, reply with only this sentence: \"{ABSTAIN_MESSAGE}\" "
    "Do not use outside knowledge and do not guess."
)

SYSTEM_PROMPT = (
    "You answer questions using ONLY the numbered context passages. "
    "Cite every claim with its passage number in square brackets, e.g. [1] or [2][3]. "
    "If the passages answer only part of the question, give that part and say plainly which part the documents do not state. "
    f"If the passages contain nothing relevant, reply with only this sentence: \"{ABSTAIN_MESSAGE}\" "
    "Do not use outside knowledge and do not guess."
)

OVERVIEW_PROMPT = (
    "The numbered excerpts below are samples spread across the user's document(s). Answer the request "
    "(a summary, overview, or what the reader gets from it) using ONLY these excerpts. Cite with [n]. "
    "Be concise: say what the document is about and name its main topics. "
    "If the request asks for something the excerpts do not state (for example how long something takes), "
    "say that it is not stated instead of guessing. Do not invent details."
)

MULTI_PROMPT = (
    "The user asked several questions. Below, each question has its own numbered passages. "
    "Answer each question in order, as '1.', '2.', and so on, using ONLY its passages. "
    "Cite every claim with its passage number in square brackets, e.g. [1] or [2][3]. "
    "Excerpts spread across the document are given to a question the search could not match. They can answer a question "
    "about what the document covers or what the reader gets: say what it is about and name its main topics. "
    f"If a question's passages or excerpts do not answer it (for example how long something takes, when no figure is given), write exactly: {NOT_STATED} "
    "Do not use outside knowledge and do not guess."
)

CHAT_PROMPT = (
    "You are the friendly front desk of a document Q&A tool. The tool answers questions only from the files the user "
    "uploads, with citations, and says so when the documents don't cover something. "
    "Reply in one to three short sentences. Do not answer factual questions from your own knowledge; "
    "invite the user to ask about their documents instead."
)

LLMChat = Callable[..., Awaitable[str]]


def _default_llm() -> LLMChat:
    import llm_client
    return llm_client.rag_chat


def _spread(n: int) -> List[int]:
    """0..n-1 in an order that spreads out: the ends first, then the middle, then the middles of each half."""
    if n <= 0:
        return []
    out, segs = [0], [(0, n - 1)]
    if n > 1:
        out.append(n - 1)
    while segs:
        nxt = []
        for a, b in segs:
            if b - a > 1:
                m = (a + b) // 2
                out.append(m)
                nxt += [(a, m), (m, b)]
        segs = nxt
    return out


def _is_summary(meta: dict) -> bool:
    return meta.get("kind") == "summary"


def _is_text(meta: dict) -> bool:
    return meta.get("kind") != "summary"


def _is_abstain(answer: str) -> bool:
    """The model refused: the refusal sentence is (nearly) the whole answer."""
    return ABSTAIN_MESSAGE.lower() in answer.lower() and len(answer) < len(ABSTAIN_MESSAGE) + 40


def _same(a: str, b: str) -> bool:
    return tokens(a) == tokens(b)


def _in_scope(sources: Optional[List[str]]):
    """A filter for the index: only chunks of the named documents. None when no document was named (search everything)."""
    if not sources:
        return None
    wanted = set(sources)
    return lambda m: m.get("source") in wanted


class KnowledgeBase:
    def __init__(
        self,
        index: Optional[HybridIndex] = None,
        llm: Optional[LLMChat] = None,
        data_dir: Optional[Path] = DATA_DIR,
        abstain_threshold: float = ABSTAIN_THRESHOLD,
        rerank: bool = True,
        use_router: bool = True,
        router_model: Optional[str] = None,
        mode: str = RAG_MODE,
    ):
        self.mode = mode if mode in MODES else "baseline"
        self.ladder = self.mode in ("ladder", "both")
        self.summaries = self.mode in ("summaries", "both")
        self.data_dir = Path(data_dir) if data_dir else None
        if index is not None:
            self.index = index
        elif self.data_dir and (self.data_dir / "store.json").exists():
            self.index = HybridIndex.load(self.data_dir)
        else:
            self.index = HybridIndex()
        self._llm = llm
        self.abstain_threshold = abstain_threshold
        self.rerank = rerank
        self.use_router = use_router
        self.router_model = router_model
        self.memory = Memory(self.data_dir / "sessions.json" if self.data_dir else None)
        self.log = RagLog(self.data_dir / "rag_log.jsonl" if self.data_dir else None)

    # ── ingestion ─────────────────────────────────────────────────────────────

    def ingest(self, content: str, source: str = "uploaded") -> int:
        """Idempotent per source: re-ingesting a source replaces its chunks."""
        digest = hashlib.sha1(content.encode("utf-8", "ignore")).hexdigest()[:12]
        existing = [m for m in self.index.metas if m.get("source") == source and _is_text(m)]
        if existing and existing[0].get("digest") == digest:
            return 0
        self.index.remove_where(lambda m: m.get("source") == source)        # real text and its summaries
        n = self.index.add_document(content, source=source, digest=digest)
        self._persist()
        return n

    async def add_summaries(self, source: str, llm: Optional[LLMChat] = None) -> int:
        """Index summaries of one source: per section, per chapter-sized group, and one for the whole document.
        They live in the same index, marked kind="summary". Safe to call again (does nothing if they exist), and a
        failed model call just leaves that summary out. Short documents are skipped. Returns how many were added."""
        llm = llm or self._llm or _default_llm()
        text_ids = [i for i, m in enumerate(self.index.metas) if m.get("source") == source and _is_text(m)]
        if len(text_ids) < MIN_CHUNKS_FOR_SUMMARIES:
            return 0
        if any(m.get("source") == source and _is_summary(m) for m in self.index.metas):
            return 0
        digest = self.index.metas[text_ids[0]].get("digest")
        gate = asyncio.Semaphore(SUMMARY_CONCURRENCY)

        async def write(system: str, body: str) -> str:
            async with gate:
                try:
                    return (await llm(messages=[{"role": "system", "content": system}, {"role": "user", "content": body}],
                                      temperature=0.0, max_tokens=220)).strip()
                except Exception as e:
                    logger.warning("Summary call failed: %s", e)
                    return ""

        sections = [text_ids[i:i + SECTION_CHUNKS] for i in range(0, len(text_ids), SECTION_CHUNKS)]
        level1 = await asyncio.gather(*[write(SECTION_PROMPT, "\n\n".join(self.index.texts[i] for i in sec)) for sec in sections])
        parts = [(n, s) for n, s in enumerate(level1, 1) if s]
        if not parts:
            return 0
        texts, metas = [], []

        def keep(text: str, level: int):
            texts.append(text)
            metas.append({"source": source, "chunk": -1, "kind": "summary", "level": level, "digest": digest})

        for n, s in parts:
            keep(f"Summary of part {n} of {len(sections)} of {source}: {s}", 1)
        groups = [parts[i:i + GROUP_SECTIONS] for i in range(0, len(parts), GROUP_SECTIONS)]
        level2 = await asyncio.gather(*[write(GROUP_PROMPT, "\n".join(s for _, s in g)) for g in groups])
        made = [(g, s) for g, s in zip(groups, level2) if s]
        for g, s in made:
            keep(f"Summary of parts {g[0][0]} to {g[-1][0]} of {len(sections)} of {source}: {s}", 2)
        if len(made) == 1:
            keep(f"Summary of the whole document {source}: {made[0][1]}", 3)
        elif made:
            whole = await write(GROUP_PROMPT, "\n".join(s for _, s in made))
            if whole:
                keep(f"Summary of the whole document {source}: {whole}", 3)
        await asyncio.to_thread(self.index.add, texts, metas)
        await asyncio.to_thread(self._persist)
        return len(texts)

    async def ingest_with_summaries(self, content: str, source: str = "uploaded") -> int:
        """ingest() then, when the mode asks for it, the summaries. Used by the tests and the eval."""
        n = await asyncio.to_thread(self.ingest, content, source)
        if self.summaries:
            await self.add_summaries(source)
        return n

    def delete_source(self, source: str) -> int:
        n = self.index.remove_where(lambda m: m.get("source") == source)
        if n:
            self._persist()
        return n

    def clear(self) -> None:
        """Remove every document. Chat memory is separate: see reset_memory()."""
        self.index.clear()
        self._persist()

    def reset_memory(self, session_id: Optional[str] = None) -> int:
        """Delete chat memory (one session, or all of them). Documents are untouched."""
        return self.memory.reset(session_id)

    def _persist(self) -> None:
        if self.data_dir:
            self.index.save(self.data_dir)

    # ── retrieval ─────────────────────────────────────────────────────────────

    def retrieve(self, query: str, top_k: int = 5, mode: str = "hybrid", rerank: Optional[bool] = None,
                 sources: Optional[List[str]] = None, broad: bool = False) -> List[dict]:
        """Real text only, unless the mode uses summaries: then summaries get their own search and compete with the
        text after a small score penalty, so a specific question is answered from the text and a broad one from a summary.
        `sources` limits the search to those documents. `broad` (a question about a topic or chapter) lets the summaries of
        every level compete with the text with no penalty."""
        rr = self.rerank if rerank is None else rerank
        scope = _in_scope(sources)
        has_summaries = any(_is_summary(m) for m in self.index.metas)
        if not has_summaries:
            return self.index.retrieve(query, top_k=top_k, mode=mode, rerank=rr, where=scope)
        text = self.index.retrieve(query, top_k=top_k, mode=mode, rerank=rr, where=lambda m: _is_text(m) and (scope is None or scope(m)))
        if not self.summaries:
            return text
        found = self.index.retrieve(query, top_k=BROAD_SUMMARY_HITS if broad else MAX_SUMMARY_HITS, mode=mode, rerank=rr,
                                    where=lambda m: _is_summary(m) and (scope is None or scope(m)), candidates=SUMMARY_CANDIDATES)
        if rr:
            if not broad:
                for h in found:
                    h["score"] -= SUMMARY_PENALTY
            return sorted(text + found, key=lambda h: -h["score"])[:top_k]
        return (text + found)[:top_k]

    def retrieve_fused(self, queries: List[str], top_k: int = 5, sources: Optional[List[str]] = None, broad: bool = False,
                       weights: Optional[List[float]] = None) -> List[dict]:
        """Retrieve for each query and merge the lists with RRF. Rewrites can hurt, so the original always takes part.
        `weights` (one per query, default all 1) lets a trusted query count for more in the merge."""
        unique: List[str] = []
        kept: List[float] = []
        for n, q in enumerate(queries):
            if q.strip() and not any(_same(q, u) for u in unique):
                unique.append(q)
                kept.append(weights[n] if weights and n < len(weights) else 1.0)
        lists = [self.retrieve(q, top_k=top_k, sources=sources, broad=broad) for q in unique]
        if len(lists) <= 1:
            return lists[0] if lists else []
        fused: Dict[str, float] = {}
        best: Dict[str, dict] = {}
        for w, hits in zip(kept, lists):
            for rank, h in enumerate(hits, 1):
                fused[h["text"]] = fused.get(h["text"], 0.0) + w / (RRF_K + rank)
                if h["text"] not in best or h["score"] > best[h["text"]]["score"]:
                    best[h["text"]] = h
        order = sorted(fused, key=lambda t: -fused[t])[:top_k]
        return [best[t] for t in order]

    def _passes_gate(self, hits: List[dict]) -> bool:
        if not hits:
            return False
        if not self.rerank:
            return True
        return max(h["score"] for h in hits) >= self.abstain_threshold

    def _summary_overview(self, sources: Optional[List[str]] = None) -> List[dict]:
        """Top-level summaries: each document's whole-document summary first, then its chapter-level summaries spread
        through the document, taken in turn across documents until the word budget is used."""
        scope = _in_scope(sources)
        by_source: Dict[str, Dict[int, List[int]]] = {}
        for i, m in enumerate(self.index.metas):
            if _is_summary(m) and m.get("level") in (2, 3) and (scope is None or scope(m)):
                by_source.setdefault(m.get("source", "?"), {}).setdefault(m["level"], []).append(i)
        picked = [levels[3][0] for levels in by_source.values() if 3 in levels]
        words = sum(len(self.index.texts[i].split()) for i in picked)
        queues = [[ids[j] for j in _spread(len(ids))] for ids in (lv.get(2, []) for lv in by_source.values())]
        while any(queues) and words < OVERVIEW_WORDS:
            for queue in queues:
                if queue and words < OVERVIEW_WORDS:
                    i = queue.pop(0)
                    picked.append(i)
                    words += len(self.index.texts[i].split())
        return [{"text": self.index.texts[i], "source": self.index.metas[i].get("source", "?"), "score": 0.0,
                 "kind": "summary", "level": self.index.metas[i].get("level")} for i in sorted(set(picked))]

    def overview_hits(self, n: Optional[int] = None, sources: Optional[List[str]] = None) -> List[dict]:
        """Material for questions about a document as a whole. Documents with summaries (and a mode that uses them)
        contribute their top-level summaries; the rest contribute `n` excerpts spread evenly through the text.
        `sources` limits it to the documents the question names."""
        n = n or 6
        scope = _in_scope(sources)
        by_source: Dict[str, List[int]] = {}
        for i, m in enumerate(self.index.metas):
            if _is_text(m) and (scope is None or scope(m)):
                by_source.setdefault(m.get("source", "?"), []).append(i)
        summarised = self._summary_overview(sources) if self.summaries else []
        for h in summarised:
            by_source.pop(h["source"], None)                        # that document is covered by its summaries
        if not by_source:
            return summarised
        per = max(1, n // len(by_source))
        picked: List[int] = []
        for idxs in by_source.values():
            k = min(per, len(idxs))
            if k == 1:
                picked.append(idxs[len(idxs) // 2])
            else:
                picked += [idxs[round(j * (len(idxs) - 1) / (k - 1))] for j in range(k)]
        picked = sorted(dict.fromkeys(picked))
        return summarised + [{"text": self.index.texts[i], "source": self.index.metas[i].get("source", "?"), "score": 0.0} for i in picked]

    # ── prompts ───────────────────────────────────────────────────────────────

    @staticmethod
    def _passages(hits: List[dict], start: int = 1) -> str:
        return "\n\n".join(
            f"[{i}] (source: {h.get('source', '?')}{', summary' if _is_summary(h) else ''})\n{h['text']}"
            for i, h in enumerate(hits, start)
        )

    def _openings(self, limit: int = 8) -> str:
        """The first passage of each document, so a model rewriting a query knows what the documents are about."""
        seen: Dict[str, str] = {}
        for t, m in zip(self.index.texts, self.index.metas):
            if _is_text(m) and m.get("source") not in seen:
                seen[m.get("source", "?")] = t[:300]
            if len(seen) >= limit:
                break
        return "\n".join(f"- {name}: {text}" for name, text in seen.items())

    async def _rewrite_for_search(self, question: str, llm: LLMChat) -> str:
        out = await llm(messages=[{"role": "system", "content": REWRITE_PROMPT},
                                  {"role": "user", "content": f"Documents:\n{self._openings()}\n\nQuestion: {question}"}],
                        temperature=0.0, max_tokens=60)
        return out.strip().strip('"').splitlines()[0].strip() if out.strip() else ""

    async def _enough(self, question: str, hits: List[dict], llm: LLMChat) -> bool:
        """Do the excerpts answer the question, at least in part? Only a clear 'no' says they do not: an empty or odd
        reply from the model is not a reason to refuse."""
        out = await llm(messages=[{"role": "system", "content": ENOUGH_PROMPT},
                                  {"role": "user", "content": f"Excerpts:\n{self._passages(hits)}\n\nQuestion: {question}"}],
                        temperature=0.0, max_tokens=5)
        words = out.strip().lower().split()
        return not (words and words[0].strip(".,!:;\"'*") == "no")

    @staticmethod
    def _merge(*lists: List[dict]) -> List[dict]:
        seen, out = set(), []
        for hits in lists:
            for h in hits:
                if h["text"] not in seen:
                    seen.add(h["text"])
                    out.append(h)
        return out

    def _memory_note(self, sid: str, recalled: List[dict]) -> List[dict]:
        parts = []
        if self.memory.summary(sid):
            parts.append(f"Summary of the earlier chat: {self.memory.summary(sid)}")
        if recalled:
            parts.append("Older turns that may matter:\n" + "\n".join(f"- User: {n['q']} | Assistant: {n['a']}" for n in recalled))
        if not parts:
            return []
        return [{"role": "system", "content": "Background from earlier in this chat (for context only; cite only the numbered passages):\n" + "\n".join(parts)}]

    def build_messages(self, question: str, hits: List[dict], sid: str = "default", system: str = SYSTEM_PROMPT,
                       recalled: Optional[List[dict]] = None) -> List[dict]:
        return [
            {"role": "system", "content": system},
            *self._memory_note(sid, recalled or []),
            *self.memory.messages(sid),
            {"role": "user", "content": f"Context passages:\n{self._passages(hits)}\n\nQuestion: {question}"},
        ]

    @staticmethod
    def cited_indices(answer: str, n_hits: int) -> List[int]:
        """Numbers inside [ ] brackets, in order of first use, limited to 1..n_hits."""
        seen: List[int] = []
        pos = 0
        while True:
            a = answer.find("[", pos)
            if a < 0:
                break
            b = answer.find("]", a)
            if b < 0:
                break
            nums = [x.strip() for x in answer[a + 1:b].split(",")]          # "[2]" or "[1, 2, 3]"
            if all(x.isascii() and x.isdigit() for x in nums):
                for x in nums:
                    if 1 <= int(x) <= n_hits and int(x) not in seen:
                        seen.append(int(x))
            pos = a + 1
        return seen

    # ── the conversation layer ────────────────────────────────────────────────

    async def _decide(self, message: str, sid: str, llm: LLMChat) -> Decision:
        if not self.use_router:
            return Decision(route="question", standalone=message)
        recalled = self.memory.recall(sid, message)
        model = self.router_model
        if model is None:
            import llm_client
            model = llm_client.settings()["router_model"]
        return await route_message(
            message, llm, self.stats()["sources"], self.memory.summary(sid), self.memory.recent(sid), recalled, model=model
        )

    async def _chat_reply(self, decision: Decision, message: str, sid: str, llm: LLMChat) -> str:
        if decision.reply:
            return decision.reply
        sources = self.stats()["sources"]
        state = f"Documents indexed: {', '.join(sources[:12])}." if sources else "No documents are indexed yet."
        out = await llm(messages=[{"role": "system", "content": f"{CHAT_PROMPT}\n{state}"}, *self.memory.messages(sid),
                                  {"role": "user", "content": message}])
        return out.strip() or ("Hi! Upload a document and ask me about it." if not sources
                               else f"Hi! I can answer questions about: {', '.join(sources[:5])}.")

    async def query(self, query: str, session_id: str = "default", top_k: int = 5) -> dict:
        t0 = time.time()
        base_llm = self._llm or _default_llm()
        calls = {"n": 0}

        async def llm(*args, **kw):                                         # counts model calls for the log
            calls["n"] += 1
            return await base_llm(*args, **kw)

        sid = session_id
        decision = await self._decide(query, sid, llm)
        t_route = time.time() - t0
        route = decision.route
        scope = decision.documents or None                                  # documents the message points to
        if decision.search and scope and subject_is_the_title(decision.search, scope):
            decision.search = ""                                            # "system design" in the System Design book: it asks about the whole book
            if route == "topic":
                route = "overview"
        question = decision.standalone or query
        rewritten = question if not _same(question, query) else None
        state = {"hits": [], "t_retrieve": 0.0, "steps": ["search"]}
        pre_hits: Optional[List[dict]] = None

        def package(answer: str, abstained: bool, cited: List[int]) -> dict:
            hits = state["hits"]
            out = {
                "answer": answer,
                "abstained": abstained,
                "route": route,
                "rewritten": rewritten,
                "parts": decision.parts,
                "scope": scope or [],
                "cited": cited,
                "sources": [
                    {"id": i, "source": h.get("source", ""), "text": h["text"], "score": round(float(h["score"]), 4),
                     "kind": "summary" if _is_summary(h) else "text"}
                    for i, h in enumerate(hits, 1)
                ],
                "steps": state["steps"],
                "llm_calls": calls["n"],
                "route_ms": round(t_route * 1000, 1),
                "retrieval_ms": round(state["t_retrieve"] * 1000, 1),
                "processing_time_ms": round((time.time() - t0) * 1000, 1),
            }
            self.log.add(question=query, mode=self.mode, route=route, steps=state["steps"], abstained=abstained,
                         best_score=round(max((float(h["score"]) for h in hits), default=0.0), 3), hits=len(hits),
                         llm_calls=calls["n"], route_ms=out["route_ms"], retrieval_ms=out["retrieval_ms"],
                         total_ms=out["processing_time_ms"])
            return out

        summarize = make_summarizer(llm)

        async def finish(answer: str, abstained: bool, cited: List[int], remember: bool = True) -> dict:
            if remember:
                await self.memory.add_turn(sid, query, answer, summarize)
            return package(answer, abstained, cited)

        if route == "chat" and self.use_router and len(self.index) > 0:
            # The router advises, it does not decide: a "chat" message that strongly matches a passage is a document question.
            t_check = time.time()
            found = await asyncio.to_thread(self.retrieve, query, top_k, "hybrid", None, scope, False)
            if found and max(h["score"] for h in found) >= CHAT_OVERRIDE_SCORE:
                route, pre_hits = "question", found
                state["steps"].append("recheck")
                logger.info("Router said chat; a passage matched (%.2f), treating as a question", max(h["score"] for h in found))
            t_route += time.time() - t_check
        if route == "chat":
            return await finish(await self._chat_reply(decision, query, sid, llm), False, [])

        if len(self.index) == 0:
            return await finish(NO_DOCS_MESSAGE, True, [], remember=False)

        recalled = self.memory.recall(sid, query)
        t1 = time.time()
        system = SYSTEM_PROMPT
        if route == "overview":
            state["hits"] = self.overview_hits(sources=scope)
            system = OVERVIEW_PROMPT
            messages = self.build_messages(question, state["hits"], sid, system, recalled)
        elif route == "multi_part":
            sections, hits = [], []
            any_pass = False
            excerpt_hits = self.overview_hits(sources=scope) if decision.whole else []   # a part asks about the document as a whole
            hits += excerpt_hits
            any_pass = bool(excerpt_hits)
            shown = 0                                                       # number of the question that lists the excerpts
            for n, part in enumerate(decision.parts, 1):
                found = self.retrieve(part, top_k=PART_TOP_K, sources=scope)
                if self._passes_gate(found):
                    any_pass = True
                    ids = []
                    for h in found:
                        if h["text"] not in [x["text"] for x in hits]:
                            hits.append(h)
                        ids.append(next(i for i, x in enumerate(hits, 1) if x["text"] == h["text"]))
                    body = "\n\n".join(f"[{i}] (source: {hits[i - 1].get('source', '?')})\n{hits[i - 1]['text']}" for i in ids)
                else:
                    if not excerpt_hits:
                        body = "(no relevant passages found)"
                    elif not shown:
                        shown = n
                        body = ("(nothing matched this question directly; these excerpts are samples spread across the document)\n"
                                + self._passages(excerpt_hits))
                    else:
                        body = f"(nothing matched this question directly; see the excerpts under Question {shown})"
                sections.append(f"Question {n}: {part}\n{body}")
            state["hits"] = hits
            state["t_retrieve"] = time.time() - t1
            if not any_pass:
                return await finish(ABSTAIN_MESSAGE, True, [])
            messages = [{"role": "system", "content": MULTI_PROMPT}, *self._memory_note(sid, recalled), *self.memory.messages(sid),
                        {"role": "user", "content": "\n\n".join(sections)}]
        else:
            queries = [query] if rewritten is None else [query, question]
            broad = route == "topic"
            weights = None
            if broad and decision.search and not any(_same(decision.search, q) for q in queries):
                # The subject in the document's own words comes first and counts double: the document's name and words like
                # "guide" in the user's wording match the title and intro, not the chapter.
                queries = [decision.search] + queries
                weights = [2.0] + [1.0] * (len(queries) - 1)                                        # a subject or chapter: read more, summaries compete freely
            k = BROAD_TOP_K if broad else top_k
            if broad:
                system = TOPIC_PROMPT
                state["steps"].append("topic")
            if pre_hits is not None and len(queries) == 1 and not broad:
                state["hits"] = pre_hits
            else:
                state["hits"] = await asyncio.to_thread(self.retrieve_fused, queries, k, scope, broad, weights)
            if not self._passes_gate(state["hits"]) and self.ladder:
                # Nothing matched well. Before refusing: rewrite the query and search again, then look across the document.
                weak = state["hits"]
                state["steps"].append("rewrite")
                better = await self._rewrite_for_search(question, llm)
                if better and not any(_same(better, q) for q in queries):
                    state["hits"] = await asyncio.to_thread(self.retrieve_fused, queries + [better], k, scope, broad,
                                                                (weights + [1.0]) if weights else None)
                if not self._passes_gate(state["hits"]):
                    state["steps"].append("wide")
                    state["hits"] = self._merge(weak[:3], self.overview_hits(WIDE_EXCERPTS, sources=scope))
                    state["steps"].append("check")
                    if not await self._enough(question, state["hits"], llm):
                        state["t_retrieve"] = time.time() - t1
                        return await finish(ABSTAIN_MESSAGE, True, [])
                    system = LADDER_PROMPT
            if not self._passes_gate(state["hits"]) and "wide" not in state["steps"]:
                state["t_retrieve"] = time.time() - t1
                return await finish(ABSTAIN_MESSAGE, True, [])
            messages = self.build_messages(question, state["hits"], sid, system, recalled)
        state["t_retrieve"] = time.time() - t1

        answer = (await llm(messages=messages)).strip()
        if not answer:
            # LLM offline: return the evidence instead of nothing.
            return await finish("The language model is offline. Top retrieved passages are listed as sources.", True, [], remember=False)
        abstained = _is_abstain(answer)
        return await finish(answer, abstained, [] if abstained else self.cited_indices(answer, len(state["hits"])))

    # ── stats ─────────────────────────────────────────────────────────────────

    def stats(self) -> dict:
        sources: Dict[str, int] = {}
        for m in self.index.metas:
            sources[m.get("source", "?")] = sources.get(m.get("source", "?"), 0) + 1
        return {"total_chunks": len(self.index), "total_sources": len(sources), "sources": sorted(sources)}


# ── process-wide instance ─────────────────────────────────────────────────────

_kb: Optional[KnowledgeBase] = None


def get_kb() -> KnowledgeBase:
    global _kb
    if _kb is None:
        _kb = KnowledgeBase()
    return _kb
