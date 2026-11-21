"""
agents/router.py — the conversation layer's front door. No regex, no keyword lists.

One short model call reads the message (plus the chat so far) and returns JSON:

    route       chat | question | overview | topic | multi_part
    standalone  the message rewritten so it makes sense on its own (only if it leans on earlier turns)
    parts       the separate sub-questions, for multi_part
    documents   the documents the message names or points to (empty = search all of them)
    reply       a short answer for chat messages (greetings, thanks, "what can you do?")

If the model is offline or returns something unusable, the route falls back to a plain
`question` on the original message, so retrieval still works.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from typing import Awaitable, Callable, List, Optional

logger = logging.getLogger(__name__)

ROUTES = ("chat", "question", "overview", "topic", "multi_part")
MAX_PARTS = 4

ROUTER_PROMPT = """You are the front door of a document Q&A assistant. Read the user's latest message and reply with ONE short JSON object. Leave out any key you don't need.

"route" (always):
- "chat": greetings, thanks, goodbyes, small talk, or questions about the assistant itself (who are you, what can you do). Add "reply": a short friendly answer.
- "question": one specific question that a search of the documents can answer.
- "overview": about a whole document or its value as a whole: summary, what it is about or covers, its main topics or points, key takeaways, a list of everything it discusses or designs, what the reader will learn or get from it. Naming the document does not make it a topic question.
- "topic": about one subject inside the documents (one chapter, section or theme): what they say about X, the guide on X, explain X. It needs a broader read than one fact, but not the whole document.
- "multi_part": two or more separate questions in one message. Add "parts": each as a complete question (at most 4). If any part asks about the whole document (what it covers, what the reader gets), also add "whole": true. Do not split one request into several wordings of the same ask.

"documents": only when the message itself names particular documents from the list (by title or part of it, or "it" after turns about one document). Give their names exactly as listed. Never guess: when the message does not name a document, leave it out.

"search": only with a "documents" key on a question or topic: the subject to look up on its own, written the way the document itself would write it. Use singular forms, spell out acronyms next to the acronym (LLMs -> LLM large language model), and take out the document names and the words that only point at a document (guide, book, slides, document, the).

"standalone": only when the message leans on earlier turns (it, that, they, the second one, "and for X?", "what about X?", "why?"). Rewrite it as a complete question using the topic from the recent turns. Leave it out when the message already makes sense alone.

Examples (the documents indexed are handbook.pdf and report.pdf):
"hey" -> {"route":"chat","reply":"Hi! Ask me anything about your documents."}
"what is the notice period for a breach?" -> {"route":"question"}
"so what does this doc tell" -> {"route":"overview"}
"what are the key points of the handbook" -> {"route":"overview","documents":["handbook.pdf"]}
"in the report, what is the guide on pricing" -> {"route":"topic","documents":["report.pdf"],"search":"pricing"}
"what does the handbook cover" -> {"route":"overview","documents":["handbook.pdf"]}
(recent turn was about fines for large companies) "and for small companies?" -> {"route":"question","standalone":"What are the fines for small companies?"}
"what will I get from this and how long to study it" -> {"route":"multi_part","whole":true,"parts":["What will I get from studying this document?","How long does it take to study this document?"]}
"who wrote it and when?" -> {"route":"multi_part","parts":["Who wrote the document?","When was the document written?"]}

Reply with the JSON object only."""

LLMChat = Callable[..., Awaitable[str]]


@dataclass
class Decision:
    route: str = "question"
    standalone: str = ""
    parts: List[str] = field(default_factory=list)
    reply: str = ""
    whole: bool = False             # multi_part only: one of the parts is about the document as a whole
    documents: List[str] = field(default_factory=list)     # documents the message points to; empty = search all
    search: str = ""                # the subject on its own, without the words that only point at a document
    fallback: bool = False          # True when the model gave nothing usable


def _json_object(text: str) -> Optional[dict]:
    """Parse the first {...} in the text. Tolerates code fences or chatter around it."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        obj = json.loads(text[start:end + 1])
    except ValueError:
        return None
    return obj if isinstance(obj, dict) else None


def _norm(s: str) -> str:
    return "".join(c for c in s.lower() if c.isalnum())


def match_documents(named, sources: List[str]) -> List[str]:
    """Map the document names the model gave onto real sources: exact first, then one name contained in the other
    (the model may drop '.pdf' or a hyphen). Names that match nothing are dropped, so a wrong guess never hides documents."""
    out: List[str] = []
    for n in named if isinstance(named, list) else []:
        key = _norm(str(n))
        if len(key) < 3:
            continue
        hit = next((s for s in sources if _norm(s) == key), None) or next((s for s in sources if key in _norm(s) or _norm(s) in key), None)
        if hit and hit not in out:
            out.append(hit)
    return out


_FILE_WORDS = {"docx", "html", "xlsx", "pptx", "json", "text"}


def words_of(text: str) -> set:
    """The lowercase words of a text: runs of letters and digits."""
    words, cur = set(), ""
    for ch in text.lower() + ".":
        if ch.isalnum():
            cur += ch
        else:
            if cur:
                words.add(cur)
            cur = ""
    return words


def mentioned(source: str, text: str) -> bool:
    """Does the text contain a distinctive word of the document's name? A small model sometimes names a document
    the user never mentioned, and a wrong scope hides the answer, so the model's word alone is not enough."""
    name = {w for w in words_of(source) if len(w) >= 4 and w not in _FILE_WORDS}
    low = text.lower()
    return any(w in low for w in name)


def subject_is_the_title(subject: str, sources: List[str]) -> bool:
    """True when every word of the subject is a word of the document's own name: asking about "system design" in the
    document called System Design is asking about the whole document, not about a topic inside it."""
    sw = words_of(subject)
    return bool(sw) and any(sw <= words_of(src) for src in sources)


def parse(text: str, message: str, sources: Optional[List[str]] = None) -> Decision:
    obj = _json_object(text or "")
    if not obj or obj.get("route") not in ROUTES:
        return Decision(route="question", standalone=message, fallback=True)
    parts = [str(p).strip() for p in (obj.get("parts") or []) if isinstance(p, str) and str(p).strip()][:MAX_PARTS]
    route = obj["route"]
    if route == "multi_part" and len(parts) < 2:                    # one part is just a question
        route, parts = "question", []
    if route != "multi_part":
        parts = []
    standalone = obj.get("standalone")
    standalone = standalone.strip() if isinstance(standalone, str) and standalone.strip() else message
    reply = obj.get("reply")
    search = obj.get("search")
    named = match_documents(obj.get("documents"), sources or [])
    if named and route != "chat" and not any(mentioned(d, message) for d in named):
        standalone = message                                        # the model carried a document over from earlier turns: its rewrite and subject carry it too
        search = None
    return Decision(route=route, standalone=standalone, parts=parts, reply=reply.strip() if isinstance(reply, str) else "",
                    whole=route == "multi_part" and obj.get("whole") is True,
                    documents=[d for d in match_documents(obj.get("documents"), sources or [])
                               if mentioned(d, message)] if route != "chat" else [],      # the user's own words only, never the model's rewrite
                    search=search.strip() if isinstance(search, str) and route in ("question", "topic") else "")


def build_prompt(message: str, sources: List[str], summary: str, turns: List[dict], recalled: List[dict]) -> List[dict]:
    docs = ", ".join(sources[:12]) if sources else "none uploaded yet"
    lines = [f"Documents indexed: {docs}"]
    if summary:
        lines.append(f"Summary of the earlier chat: {summary}")
    if recalled:
        lines.append("Older turns that may be relevant:\n" + "\n".join(f"- User: {n['q']} | Assistant: {n['a'][:200]}" for n in recalled))
    if turns:
        lines.append("Recent turns:\n" + "\n".join(f"User: {t['q']}\nAssistant: {t['a'][:300]}" for t in turns))
    lines.append(f"Latest user message: {message}")
    return [{"role": "system", "content": ROUTER_PROMPT}, {"role": "user", "content": "\n\n".join(lines)}]


async def route_message(
    message: str,
    llm: LLMChat,
    sources: List[str],
    summary: str = "",
    turns: Optional[List[dict]] = None,
    recalled: Optional[List[dict]] = None,
    model: Optional[str] = None,
) -> Decision:
    msgs = build_prompt(message, sources, summary, turns or [], recalled or [])
    try:
        out = await llm(messages=msgs, json_mode=True, temperature=0.0, max_tokens=200, model=model)
    except Exception as e:                                          # never let routing break a chat
        logger.warning("Router call failed: %s", e)
        out = ""
    return parse(out, message, sources)
