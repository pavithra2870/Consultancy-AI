"""
agents/memory.py — chat memory for the RAG assistant. Saved to disk, per session.

    recent turns   kept word for word (what the model sees every turn)
    summary        older turns folded into a short running summary
    archive        every folded turn, kept as a small searchable note

`recall()` looks up archived turns that match the new message, so a question that points
far back ("what did you say earlier about the second report?") can still find its answer.
`reset()` clears chat memory only. It never touches the indexed documents.
"""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Awaitable, Callable, Dict, List, Optional

logger = logging.getLogger(__name__)

RECENT_TURNS = int(os.getenv("RAG_RECENT_TURNS", "4"))     # turns shown to the model word for word
FOLD_AT = RECENT_TURNS * 2                                  # fold once this many turns pile up
FOLD_BATCH = RECENT_TURNS                                   # how many of the oldest turns to fold at once
HARD_CAP = 40                                               # if folding keeps failing, drop the oldest beyond this
ARCHIVE_CAP = 300
NOTE_CHARS = 400

Summarizer = Callable[[str, List[dict]], Awaitable[str]]


def tokens(text: str) -> List[str]:
    """Lowercase words, punctuation stripped (no regex)."""
    return "".join(c if c.isalnum() else " " for c in text.lower()).split()


class Memory:
    def __init__(self, path: Optional[Path] = None):
        self.path = Path(path) if path else None
        self.sessions: Dict[str, dict] = {}
        if self.path and self.path.exists():
            try:
                self.sessions = json.loads(self.path.read_text(encoding="utf-8"))
            except Exception as e:                                  # a corrupt file must not stop the app
                logger.warning("Could not read chat memory (%s); starting empty", e)

    # ── access ────────────────────────────────────────────────────────────────

    def get(self, sid: str) -> dict:
        return self.sessions.setdefault(sid, {"summary": "", "turns": [], "archive": []})

    def recent(self, sid: str) -> List[dict]:
        return self.get(sid)["turns"][-RECENT_TURNS:]

    def messages(self, sid: str) -> List[dict]:
        """Recent turns as chat messages."""
        out: List[dict] = []
        for t in self.recent(sid):
            out += [{"role": "user", "content": t["q"]}, {"role": "assistant", "content": t["a"]}]
        return out

    def summary(self, sid: str) -> str:
        return self.get(sid)["summary"]

    def recall(self, sid: str, message: str, k: int = 2) -> List[dict]:
        """Archived turns that share words with the message, best first."""
        archive = self.get(sid)["archive"]
        want = set(tokens(message))
        if not archive or not want:
            return []
        scored = []
        for note in archive:
            have = set(tokens(note["q"] + " " + note["a"]))
            score = len(want & have) / (len(want) ** 0.5 * max(len(have), 1) ** 0.5)
            if score > 0.12:
                scored.append((score, note))
        scored.sort(key=lambda x: -x[0])
        return [n for _, n in scored[:k]]

    # ── writing ───────────────────────────────────────────────────────────────

    async def add_turn(self, sid: str, q: str, a: str, summarize: Optional[Summarizer] = None) -> None:
        s = self.get(sid)
        s["turns"].append({"q": q, "a": a})
        if len(s["turns"]) > FOLD_AT:
            old = s["turns"][:FOLD_BATCH]
            new_summary = await summarize(s["summary"], old) if summarize else ""
            if new_summary or len(s["turns"]) > HARD_CAP:
                s["summary"] = new_summary or s["summary"]
                s["archive"] += [{"q": t["q"][:NOTE_CHARS], "a": t["a"][:NOTE_CHARS]} for t in old]
                s["archive"] = s["archive"][-ARCHIVE_CAP:]
                s["turns"] = s["turns"][FOLD_BATCH:]
        self.save()

    def reset(self, sid: Optional[str] = None) -> int:
        """Clear one session, or every session when sid is None. Returns the number of sessions cleared."""
        if sid is None:
            n = len(self.sessions)
            self.sessions.clear()
        else:
            n = 1 if self.sessions.pop(sid, None) is not None else 0
        self.save()
        return n

    def save(self) -> None:
        if not self.path:
            return
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.sessions, ensure_ascii=False), encoding="utf-8")
            tmp.replace(self.path)
        except OSError as e:
            logger.warning("Could not save chat memory: %s", e)


SUMMARY_PROMPT = (
    "You keep a short running summary of a chat between a user and a document assistant. "
    "Update the summary with the new turns. Keep names, topics, documents mentioned, numbers and anything "
    "the user said they care about. Plain sentences, at most 120 words. Reply with the summary only."
)


def make_summarizer(llm: Callable[..., Awaitable[str]]) -> Summarizer:
    async def summarize(summary: str, turns: List[dict]) -> str:
        body = "\n".join(f"User: {t['q']}\nAssistant: {t['a'][:600]}" for t in turns)
        msg = f"Current summary:\n{summary or '(empty)'}\n\nNew turns:\n{body}"
        return (await llm(messages=[{"role": "system", "content": SUMMARY_PROMPT}, {"role": "user", "content": msg}])).strip()
    return summarize
