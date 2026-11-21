"""
agents/knowledge_graph.py — a queryable knowledge graph, not a co-occurrence picture.

  extract_triples(text)  spaCy dependency parse → (subject, predicate, object, evidence sentence)
                         active / passive / prepositional objects, conjunctions, appositions,
                         light pronoun + "the company" resolution.
  KnowledgeGraph         a workspace: networkx MultiDiGraph with alias-merging entity resolution, per-edge
                         evidence, per-document support, business relation categories (acquisition,
                         investment, partnership, competition, supply, leadership, launch), deal year /
                         amount; incremental + idempotent document add/remove; entity profiles, deal feed,
                         "what's new", filters, rule-based questions, CSV / GraphML export; JSON persistence.
  GraphStore             named graphs persisted under kg_data/.
"""
from __future__ import annotations

import json
import os
import re
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable, Optional

import networkx as nx

DATA_DIR = Path(os.getenv("KG_DATA_DIR", Path(__file__).resolve().parent.parent / "kg_data"))

_ENT_TYPES = {"PERSON", "ORG", "GPE", "LOC", "PRODUCT", "NORP", "FAC", "EVENT", "LAW", "WORK_OF_ART"}
_ORG_SUFFIX = re.compile(r"\b(inc|incorporated|corp|corporation|co|company|ltd|limited|llc|plc|gmbh|group|holdings)\b\.?", re.I)
_DET = {"the", "a", "an", "this", "that", "these", "those", "its", "their", "his", "her", "our", "my", "your"}
_PRON_PERSON = {"he", "she"}
_PRON_THING = {"it", "they", "its", "their"}
_PRON_FILER = {"we", "us", "our", "ours"}          # first person = the company that wrote the document
_NON_ENTITY_TYPES = {"DATE", "TIME", "MONEY", "PERCENT", "CARDINAL", "QUANTITY", "ORDINAL"}
# a corporate suffix followed by a capital letter almost always ends the sentence ("... Zephyr Inc. Cobalt Mining ...")
_SUFFIX_END = re.compile(r"\b(Inc|Ltd|Corp|Co|LLC|Plc)\.[ \t]+(?!(?:Inc|Ltd|Corp|Co|LLC|Plc)\b)(?=[A-Z])")
_ROLE_WORDS = {"president", "officer", "manager", "director", "counsel", "secretary", "chairman", "chair",
               "executive", "treasurer", "controller", "founder", "chief", "ceo", "cfo", "cto", "coo", "vp"}
_EDGE_PUNCT =" -–—•·\"'“”‘’()[]"
_COMPANY_NOUNS = {"company", "firm", "corporation", "startup", "business", "organization", "organisation", "vendor"}
_WEAK_VERBS = {"be", "have", "do", "say", "get", "make", "go", "see", "take"}


@dataclass
class Triple:
    subject: str
    subject_type: str
    predicate: str
    object: str
    object_type: str
    sentence: str
    negated: bool = False


# ═════════════════════════════════════════════════════════════════════════════
# Entity canonicalisation
# ═════════════════════════════════════════════════════════════════════════════

def normalize_name(name: str) -> str:
    n = re.sub(r"[\"'’`]s\b", "", name)
    n = re.sub(r"[^\w\s&.-]", " ", n)
    n = _ORG_SUFFIX.sub(" ", n)
    toks = [t for t in n.lower().split() if t not in _DET]
    return " ".join(toks).strip(" .-")


def _acronym(name: str) -> str:
    return "".join(t[0] for t in name.split() if t and t[0].isalpha())


# ═════════════════════════════════════════════════════════════════════════════
# Triple extraction
# ═════════════════════════════════════════════════════════════════════════════

_nlp = None


def _get_nlp():
    global _nlp
    if _nlp is None:
        from nlp_engine import _get_nlp as shared
        _nlp = shared()
    return _nlp


class _Resolver:
    """Maps tokens to entity spans within a sentence, with cross-sentence salience for pronouns."""

    def __init__(self, docs, paras):
        # every entity mention in document order — a pronoun resolves to the nearest earlier one
        self.bases, self.mentions, base = [], [], 0
        for d, p in zip(docs, paras):
            self.bases.append(base)
            self.mentions += [(base + e.start_char, e.text.strip(), e.label_) for e in d.ents if e.label_ in _ENT_TYPES]
            base += len(p) + 2
        self.base = 0
        # "we" / "our" = the company named most often in the document (ties go to the earliest)
        top = Counter(normalize_name(t) for s, t, l in self.mentions if l == "ORG" and normalize_name(t))
        self.filer = None
        if top:
            key = top.most_common(1)[0][0]
            self.filer = next((t, "ORG") for s, t, l in self.mentions if l == "ORG" and normalize_name(t) == key)

    def _before(self, pos: int, types: set) -> Optional[tuple[str, str]]:
        for start, text, label in reversed(self.mentions):
            if start < pos and label in types:
                return text, label
        return None

    def resolve_pronoun(self, tok) -> Optional[tuple[str, str]]:
        low = tok.lower_
        if low in _PRON_PERSON:
            return self._before(tok.idx + self.base, {"PERSON"})
        if low in _PRON_THING:
            return self._before(tok.idx + self.base, {"ORG", "PRODUCT"})
        if low in _PRON_FILER:
            return self.filer
        return None

    def resolve_company(self, tok) -> Optional[tuple[str, str]]:
        return self._before(tok.idx + self.base, {"ORG"})


def _paragraphs(text: str, limit: int = 60_000) -> list[str]:
    """Clean extracted text and split it into paragraphs that each parse as their own unit: drops page
    numbers and short lines that repeat (page headers), joins wrapped lines, and forces a sentence break
    after a corporate suffix such as 'Inc.' when a capitalised word follows."""
    text = text.replace("�", "").replace("•", "\n\n")
    lines = [ln.strip() for ln in text.splitlines()]
    repeated = {ln for ln, n in Counter(ln for ln in lines if 0 < len(ln) < 80).items() if n >= 3}
    paras, cur = [], []
    for ln in lines:
        if ln.isdigit() or ln in repeated:
            continue
        if ln:
            cur.append(ln)
        elif cur:
            paras.append(" ".join(cur)); cur = []
    if cur:
        paras.append(" ".join(cur))
    out, size = [], 0
    for p in paras:
        for piece in _SUFFIX_END.sub(lambda m: m.group(0).strip() + "\n\n", p).split("\n\n"):
            piece = piece.strip()
            if not piece:
                continue
            if piece[-1] not in ".!?\"”":
                piece += "."
            out.append(piece)
            size += len(piece)
        if size >= limit:
            break
    return out


def _span_for(token, ent_by_tok: dict, resolver: _Resolver) -> Optional[tuple[str, str]]:
    if token.ent_type_ in _NON_ENTITY_TYPES:
        return None   # dates, amounts and counts are facts about an edge, not nodes
    if token.lower_ in _ROLE_WORDS or any(c.lower_ in _ROLE_WORDS for c in token.lefts):
        return None   # a job title is not a node
    if token.i in ent_by_tok:
        ent = ent_by_tok[token.i]
        name = ent.text.strip(_EDGE_PUNCT)
        return (name, ent.label_) if name else None
    if token.pos_ == "PRON":
        return resolver.resolve_pronoun(token)
    if token.lemma_.lower() in _COMPANY_NOUNS and any(c.lower_ == "the" for c in token.children):
        return resolver.resolve_company(token)
    if token.pos_ == "PROPN":
        # proper noun the NER missed (common with the small model): keep it as an untyped named entity
        words = [c for c in token.lefts if c.dep_ in ("compound", "flat") and c.pos_ == "PROPN"] + [token]
        name = " ".join(w.text for w in words).strip(_EDGE_PUNCT)
        return (name, "ENTITY") if len(name) > 1 else None
    if token.pos_ == "NOUN":
        words = [c for c in token.lefts if c.dep_ in ("compound", "amod") and not c.is_stop] + [token]
        # a capitalised proper noun in front ("Atlas arm", "Helio Edge") makes it a product name, not a generic noun
        named = any(w.pos_ == "PROPN" and w.dep_ == "compound" for w in words)
        return " ".join(w.text for w in words), "ENTITY" if named else "CONCEPT"
    return None


def _conjuncts(tok) -> list:
    out = [tok]
    for c in tok.conjuncts:
        out.append(c)
    return out


def _predicate(verb, prep: Optional[str] = None) -> str:
    p = verb.lemma_.lower()
    if prep:
        p = f"{p} {prep.lower()}"
    return p


def extract_triples(text: str) -> list[Triple]:
    nlp = _get_nlp()
    paras = _paragraphs(text)
    docs = list(nlp.pipe(paras))
    resolver = _Resolver(docs, paras)
    triples: list[Triple] = []

    for sent, base in ((s, b) for d, b in zip(docs, resolver.bases) for s in d.sents):
        resolver.base = base
        ent_by_tok = {}
        for ent in sent.ents:
            if ent.label_ in _ENT_TYPES:
                for t in ent:
                    ent_by_tok[t.i] = ent
        # entity head token (so we map by root of the NP too)
        for ent in sent.ents:
            if ent.label_ in _ENT_TYPES:
                ent_by_tok[ent.root.i] = ent

        sent_text = sent.text.strip()
        found: list[Triple] = []

        def emit(s, o, pred, negated=False):
            if not s or not o or s[0].lower() == o[0].lower() and s[1] == o[1]:
                return
            if s[1] == "CONCEPT" or o[1] == "CONCEPT":
                return  # both ends must be named things; generic nouns and roles stay in the evidence sentence
            found.append(Triple(s[0], s[1], pred, o[0], o[1], sent_text, negated))

        for verb in sent:
            if verb.pos_ not in ("VERB", "AUX"):
                continue
            neg = any(c.dep_ == "neg" for c in verb.children)
            subs = [c for c in verb.children if c.dep_ in ("nsubj", "nsubjpass")]
            if not subs and verb.dep_ in ("conj", "xcomp") and verb.head.pos_ in ("VERB", "AUX"):
                subs = [c for c in verb.head.children if c.dep_ in ("nsubj", "nsubjpass")]
            if not subs:
                continue
            passive = subs[0].dep_ == "nsubjpass"
            subjects = [_span_for(t, ent_by_tok, resolver) for t in _conjuncts(subs[0])]

            objects: list[tuple[tuple[str, str], str]] = []  # (span, predicate)
            agents: list[tuple[str, str]] = []
            for c in verb.children:
                if c.dep_ == "agent":
                    for p in c.children:
                        if p.dep_ == "pobj":
                            agents += [sp for t in _conjuncts(p) if (sp := _span_for(t, ent_by_tok, resolver))]
                    continue
                if c.dep_ in ("dobj", "attr", "dative") and not (verb.lemma_ == "be" and c.dep_ == "attr" and c.pos_ not in ("PROPN", "NOUN")):
                    for t in _conjuncts(c):
                        sp = _span_for(t, ent_by_tok, resolver)
                        if sp:
                            pred = "is" if verb.lemma_ == "be" else _predicate(verb)
                            if verb.lemma_ == "be" and t.pos_ == "NOUN":
                                pred = f"is {t.lemma_.lower()} of" if any(p.dep_ == "prep" and p.lower_ == "of" for p in t.children) else "is"
                            objects.append((sp, pred))
                        if t.ent_type_ not in _ENT_TYPES and t.pos_ != "PROPN":
                            # "supplies batteries to X", "invested $25 million in X": the parser hangs the
                            # preposition on the object noun, but it belongs to the verb
                            for p in t.children:
                                if p.dep_ == "prep":
                                    for po in (x for x in p.children if x.dep_ == "pobj"):
                                        for tt in _conjuncts(po):
                                            sp2 = _span_for(tt, ent_by_tok, resolver)
                                            if sp2:
                                                objects.append((sp2, _predicate(verb, p.lower_)))
                elif c.dep_ == "prep":
                    prep = c.lower_
                    for p in c.children:
                        if p.dep_ == "pobj":
                            for t in _conjuncts(p):
                                sp = _span_for(t, ent_by_tok, resolver)
                                if sp:
                                    objects.append((sp, _predicate(verb, prep)))

            if verb.lemma_ == "be" and not passive:
                # "Our chief executive officer is Anita Rao" → (Anita Rao, chief executive officer of, <our company>)
                owned = False
                for st in _conjuncts(subs[0]):
                    owner = next((c for c in st.children if c.dep_ == "poss" and c.pos_ == "PRON"), None)
                    if owner is None or st.pos_ != "NOUN":
                        continue
                    owned = True
                    company = _span_for(owner, ent_by_tok, resolver)
                    role = " ".join([w.lower_ for w in st.lefts if w.dep_ in ("compound", "amod")] + [st.lemma_.lower()])
                    for obj, _ in objects:
                        emit(obj, company, f"{role} of")
                if owned:
                    continue

            if verb.lemma_ in _WEAK_VERBS and verb.lemma_ != "be" and not objects and not agents:
                continue

            for sub in subjects:
                if not sub:
                    continue
                if passive:
                    # "X was acquired by Y" → (Y, acquire, X)
                    for ag in agents:
                        emit(ag, sub, verb.lemma_.lower(), neg)
                    continue
                for obj, pred in objects:
                    emit(sub, obj, pred, neg)

        # apposition: "Tim Cook, CEO of Apple" → (Tim Cook, ceo of, Apple)
        for tok in sent:
            if tok.dep_ == "appos" and tok.pos_ in ("NOUN", "PROPN"):
                for p in tok.children:
                    if p.dep_ == "prep" and p.lower_ in ("of", "at", "for"):
                        for o in p.children:
                            if o.dep_ == "pobj":
                                s = _span_for(tok.head, ent_by_tok, resolver)
                                ob = _span_for(o, ent_by_tok, resolver)
                                if s and ob:
                                    role = " ".join([w.lower_ for w in tok.lefts if w.dep_ in ("compound", "amod")]
                                                    + [tok.lemma_.lower()])
                                    emit(s, ob, f"{role} {p.lower_}")

        triples.extend(found)

    # dedupe
    seen, out = set(), []
    for t in triples:
        k = (t.subject.lower(), t.predicate, t.object.lower(), t.sentence)
        if k not in seen:
            seen.add(k)
            out.append(t)
    return out


# ═════════════════════════════════════════════════════════════════════════════
# Business semantics: relation categories, deal facts
# ═════════════════════════════════════════════════════════════════════════════

_CAT_WORDS = {
    "ACQUISITION": {"acquire", "buy", "purchase", "merge", "absorb", "takeover"},
    "INVESTMENT": {"invest", "fund", "back", "finance"},
    "PARTNERSHIP": {"partner", "collaborate", "ally", "cooperate", "team"},
    "COMPETITION": {"compete", "rival", "challenge", "outsell", "overtake"},
    "SUPPLY": {"supply", "provide", "sell", "deliver", "license"},
    "LEADERSHIP": {"ceo", "cfo", "cto", "coo", "chairman", "chair", "president", "founder", "found", "lead",
                   "head", "appoint", "hire", "chief", "director", "manage"},
    "LAUNCH": {"launch", "release", "announce", "unveil", "introduce", "debut"},
}
_CAT_PHRASES = {"take over": "ACQUISITION", "took over": "ACQUISITION", "work with": "PARTNERSHIP",
                "join forces": "PARTNERSHIP", "team up": "PARTNERSHIP", "sign with": "PARTNERSHIP"}
CATEGORIES = tuple(_CAT_WORDS) + ("OTHER",)
DEAL_CATEGORIES = ("ACQUISITION", "INVESTMENT", "PARTNERSHIP")

_YEAR = re.compile(r"\b(19[5-9]\d|20[0-4]\d)\b")
_AMOUNT = re.compile(
    r"(?:[$€£₹]\s?\d[\d,]*(?:\.\d+)?\s?(?:billion|million|trillion|bn|mn|crore|lakh|[mbk])?\b)"
    r"|(?:\b\d[\d,]*(?:\.\d+)?\s?(?:billion|million|trillion)\b)", re.I)


def categorize(relation: str) -> str:
    rel = re.sub(r"^(is|was|are|were)\s+", "", relation.lower().strip())
    for phrase, cat in _CAT_PHRASES.items():
        if rel.startswith(phrase):
            return cat
    for word in rel.split():   # every word counts: "chief executive officer of" is leadership
        for cat, words in _CAT_WORDS.items():
            if word in words:
                return cat
    return "OTHER"


def deal_facts(sentence: str) -> tuple[Optional[int], Optional[str]]:
    y = _YEAR.search(sentence)
    a = _AMOUNT.search(sentence)
    return (int(y.group(1)) if y else None), (a.group(0).strip() if a else None)


def _fact_text(fact: dict) -> str:
    bits = [str(fact["year"]) if fact.get("year") else "", fact.get("amount") or ""]
    extra = f" ({', '.join(b for b in bits if b)})" if any(bits) else ""
    return f"{fact['from']} → {'NOT ' if fact.get('negated') else ''}{fact['relation']} → {fact['to']}{extra}"


_INTENTS = [
    ("ACQUISITION", re.compile(r"\b(acqui\w*|bought|buy\w*|purchas\w*|take[sn]? over|took over|merg\w*)\b")),
    ("INVESTMENT", re.compile(r"\b(invest\w*|fund\w*|back(?:ed|s)?)\b")),
    ("PARTNERSHIP", re.compile(r"\b(partner\w*|collaborat\w*|work(?:s|ed)? with|allies|ally)\b")),
    ("COMPETITION", re.compile(r"\b(compet\w*|rival\w*)\b")),
    ("SUPPLY", re.compile(r"\b(suppl\w*|provid\w*|sell\w*|sold)\b")),
    ("LEADERSHIP", re.compile(r"\b(ceo|cfo|cto|lead\w*|runs?|head\w*|founde\w*|found|chair\w*|president)\b")),
    ("LAUNCH", re.compile(r"\b(launch\w*|releas\w*|announc\w*|unveil\w*)\b")),
]
_CONNECT = re.compile(r"\b(connect\w*|relat\w*|link\w*|between|path|how is|how are)\b")


# ═════════════════════════════════════════════════════════════════════════════
# Graph
# ═════════════════════════════════════════════════════════════════════════════

class KnowledgeGraph:
    """A workspace: documents accumulate into one graph; every edge remembers which documents support it."""

    def __init__(self, graph_id: str = "default"):
        self.graph_id = graph_id
        self.g = nx.MultiDiGraph()
        self.doc_meta: dict[str, dict] = {}
        self.seq = 0

    @property
    def docs(self) -> set[str]:
        return set(self.doc_meta)

    # ── entity resolution ────────────────────────────────────────────────────

    def _resolve(self, name: str, etype: str) -> str:
        key = normalize_name(name)
        if not key:
            return ""
        if key in self.g:
            return key
        toks = key.split()
        for other, data in list(self.g.nodes(data=True)):
            if "CONCEPT" in (data["type"], etype) or "ENTITY" in (data["type"], etype):
                continue
            if data["type"] != etype and not {data["type"], etype} <= {"ORG", "PRODUCT"}:
                continue
            otoks = other.split()
            # "Apple" ↔ "Apple Inc" (suffix stripped → same key handled above); "Cook" ↔ "Tim Cook"
            if etype == "PERSON" and ((len(toks) == 1 and toks[0] == otoks[-1]) or (len(otoks) == 1 and otoks[0] == toks[-1])):
                return other
            # NB: no "first token" rule for ORG/PRODUCT — "Apple" must not collapse into "Apple Music".
            if etype == "ORG" and len(toks) == 1 and len(toks[0]) >= 2 and toks[0] == _acronym(other) and len(otoks) > 1:
                return other
            if etype == "ORG" and len(otoks) == 1 and len(otoks[0]) >= 2 and otoks[0] == _acronym(key) and len(toks) > 1:
                return other
        return key

    def _upsert_node(self, name: str, etype: str, doc_id: str = "") -> str:
        key = self._resolve(name, etype)
        if not key:
            return ""
        if key not in self.g:
            self.g.add_node(key, label=name.strip(), type=etype, aliases=[name.strip()], mentions=0, first_doc=doc_id)
        node = self.g.nodes[key]
        node["mentions"] += 1
        if name.strip() not in node["aliases"]:
            node["aliases"].append(name.strip())
        if node["type"] in ("CONCEPT", "ENTITY") and etype not in ("CONCEPT", "ENTITY"):
            node["type"] = etype
        elif node["type"] == "CONCEPT" and etype == "ENTITY":
            node["type"] = etype
        if len(name.strip()) > len(node["label"]) and etype != "CONCEPT":
            node["label"] = name.strip()
        return key

    # ── building ─────────────────────────────────────────────────────────────

    def add_triples(self, triples: Iterable[Triple], doc_id: str = "doc") -> int:
        added = 0
        for t in triples:
            s = self._upsert_node(t.subject, t.subject_type, doc_id)
            o = self._upsert_node(t.object, t.object_type, doc_id)
            if not s or not o or s == o:
                continue
            year, amount = deal_facts(t.sentence)
            existing = self.g.get_edge_data(s, o) or {}
            # same relation between the same pair is one fact, unless the sentences date it to different years (separate deals)
            hit = next((k for k, d in existing.items() if d["relation"] == t.predicate and d["negated"] == t.negated
                        and not (d.get("year") and year and d["year"] != year)), None)
            if hit is None:
                self.g.add_edge(s, o, relation=t.predicate, category=categorize(t.predicate), negated=t.negated,
                                support=1, year=year, amount=amount, docs={doc_id: 1}, first_doc=doc_id,
                                evidence=[{"sentence": t.sentence, "doc": doc_id}])
                added += 1
            else:
                d = existing[hit]
                d["support"] += 1
                d["docs"][doc_id] = d["docs"].get(doc_id, 0) + 1
                d["year"] = d.get("year") or year
                d["amount"] = d.get("amount") or amount
                if len(d["evidence"]) < 8 and not any(e["sentence"] == t.sentence for e in d["evidence"]):
                    d["evidence"].append({"sentence": t.sentence, "doc": doc_id})
        if doc_id not in self.doc_meta:
            self.seq += 1
            self.doc_meta[doc_id] = {"added": time.time(), "seq": self.seq, "triples": 0, "new_edges": 0}
        return added

    def add_text(self, text: str, doc_id: str = "doc") -> dict:
        t0 = time.time()
        triples = extract_triples(text)
        added = self.add_triples(triples, doc_id)
        meta = self.doc_meta[doc_id]
        meta["triples"] += len(triples)
        meta["new_edges"] += added
        return {"triples": len(triples), "new_edges": added, "ms": round((time.time() - t0) * 1000, 1)}

    def add_document(self, text: str, doc_id: str) -> dict:
        """Idempotent per document: re-adding replaces that document's earlier contribution."""
        replaced = self.remove_document(doc_id)
        out = self.add_text(text, doc_id)
        out["replaced"] = replaced
        out["new_entities"] = sum(1 for _, d in self.g.nodes(data=True) if d.get("first_doc") == doc_id)
        return out

    def remove_document(self, doc_id: str) -> bool:
        if doc_id not in self.doc_meta:
            return False
        for u, v, k, d in list(self.g.edges(keys=True, data=True)):
            n = d["docs"].pop(doc_id, 0)
            if not n:
                continue
            d["support"] -= n
            d["evidence"] = [e for e in d["evidence"] if e["doc"] != doc_id]
            if not d["docs"]:
                self.g.remove_edge(u, v, k)
            elif d.get("first_doc") == doc_id:
                d["first_doc"] = next(iter(d["docs"]))
        self.g.remove_nodes_from([n for n in list(self.g.nodes) if self.g.degree(n) == 0])
        del self.doc_meta[doc_id]
        return True

    def documents(self) -> list[dict]:
        per_doc: dict[str, int] = defaultdict(int)
        for _, _, d in self.g.edges(data=True):
            for doc in d["docs"]:
                per_doc[doc] += 1
        return [{"doc_id": k, "added": m["added"], "seq": m["seq"], "triples": m["triples"], "relations": per_doc.get(k, 0)}
                for k, m in sorted(self.doc_meta.items(), key=lambda kv: kv[1]["seq"])]

    # ── queries ──────────────────────────────────────────────────────────────

    def find_node(self, query: str) -> Optional[str]:
        q = normalize_name(query)
        if q in self.g:
            return q
        cands = [(n, d) for n, d in self.g.nodes(data=True)
                 if q and (q in n or n in q or any(q == normalize_name(a) for a in d["aliases"]))]
        if not cands:
            return None
        return max(cands, key=lambda nd: (nd[1]["mentions"], -len(nd[0])))[0]

    def search(self, query: str, limit: int = 10) -> list[dict]:
        q = normalize_name(query)
        qt = set(q.split())
        scored = []
        for n, d in self.g.nodes(data=True):
            nt = set(n.split())
            if not qt:
                continue
            score = (2.0 if q == n else 0.0) + (1.0 if q in n else 0.0) + len(qt & nt) / len(qt | nt)
            if score > 0:
                scored.append((score + 0.01 * d["mentions"], n))
        scored.sort(reverse=True)
        return [self._node_json(n) for _, n in scored[:limit]]

    def neighbors(self, entity: str, depth: int = 1) -> Optional[dict]:
        root = self.find_node(entity)
        if root is None:
            return None
        und = self.g.to_undirected(as_view=True)
        reach = nx.single_source_shortest_path_length(und, root, cutoff=max(1, min(depth, 3)))
        return self.subgraph_json(set(reach), focus=root)

    def shortest_path(self, source: str, target: str) -> Optional[dict]:
        a, b = self.find_node(source), self.find_node(target)
        if a is None or b is None:
            return None
        try:
            path = nx.shortest_path(self.g.to_undirected(as_view=True), a, b)
        except nx.NetworkXNoPath:
            return {"path": [], "hops": None, "graph": self.subgraph_json({a, b}, focus=a)}
        steps = []
        for u, v in zip(path, path[1:]):
            d = self.g.get_edge_data(u, v) or self.g.get_edge_data(v, u)
            e = max(d.values(), key=lambda x: x["support"])
            fwd = self.g.has_edge(u, v)
            steps.append({"from": u, "to": v, "relation": e["relation"], "category": e.get("category", "OTHER"),
                          "direction": "forward" if fwd else "reverse",
                          "evidence": e["evidence"][0]["sentence"] if e["evidence"] else "",
                          "doc": e["evidence"][0]["doc"] if e["evidence"] else ""})
        return {"path": path, "hops": len(steps), "steps": steps, "graph": self.subgraph_json(set(path), focus=a)}

    def communities(self) -> list[list[str]]:
        und = nx.Graph(self.g.to_undirected())
        if und.number_of_edges() == 0:
            return []
        comms = nx.algorithms.community.greedy_modularity_communities(und)
        return [sorted(c, key=lambda n: -self.g.nodes[n]["mentions"]) for c in comms if len(c) > 1]

    # ── business views ───────────────────────────────────────────────────────

    def _fact(self, u: str, v: str, d: dict) -> dict:
        ev = d["evidence"][0] if d["evidence"] else {"sentence": "", "doc": ""}
        return {"from": self.g.nodes[u]["label"], "from_id": u, "from_type": self.g.nodes[u]["type"],
                "to": self.g.nodes[v]["label"], "to_id": v, "to_type": self.g.nodes[v]["type"],
                "relation": d["relation"], "category": d.get("category", "OTHER"), "negated": d["negated"],
                "year": d.get("year"), "amount": d.get("amount"), "support": d["support"],
                "docs": sorted(d["docs"]), "sentence": ev["sentence"], "doc": ev["doc"],
                "evidence": d["evidence"]}

    def facts(self, category: Optional[str] = None, doc: Optional[str] = None, entity: Optional[str] = None,
              year: Optional[int] = None, deals_only: bool = False) -> list[dict]:
        out = []
        for u, v, d in self.g.edges(data=True):
            cat = d.get("category", "OTHER")
            if category and cat != category:
                continue
            if deals_only and (cat not in DEAL_CATEGORIES or "CONCEPT" in (self.g.nodes[u]["type"], self.g.nodes[v]["type"])):
                continue
            if doc and doc not in d["docs"]:
                continue
            if entity and entity not in (u, v):
                continue
            if year and d.get("year") != year:
                continue
            out.append(self._fact(u, v, d))
        out.sort(key=lambda f: (f["year"] is None, -(f["year"] or 0), -f["support"]))
        return out

    def deals(self, category: Optional[str] = None, doc: Optional[str] = None) -> list[dict]:
        return self.facts(category=category, doc=doc, deals_only=category is None)

    def profile(self, entity: str) -> Optional[dict]:
        n = self.find_node(entity)
        if n is None:
            return None
        rel = []
        for u, v, d in self.g.out_edges(n, data=True):
            rel.append({**self._fact(u, v, d), "direction": "out", "other": self.g.nodes[v]["label"], "other_id": v,
                        "other_type": self.g.nodes[v]["type"]})
        for u, v, d in self.g.in_edges(n, data=True):
            rel.append({**self._fact(u, v, d), "direction": "in", "other": self.g.nodes[u]["label"], "other_id": u,
                        "other_type": self.g.nodes[u]["type"]})
        rel.sort(key=lambda r: (-r["support"], r["category"]))

        def names(pred) -> list[str]:
            return list(dict.fromkeys(r["other"] for r in rel if pred(r) and not r["negated"] and r["other_type"] != "CONCEPT"))
        summary = {
            "acquired": names(lambda r: r["category"] == "ACQUISITION" and r["direction"] == "out"),
            "acquired_by": names(lambda r: r["category"] == "ACQUISITION" and r["direction"] == "in"),
            "investments": names(lambda r: r["category"] == "INVESTMENT" and r["direction"] == "out"),
            "investors": names(lambda r: r["category"] == "INVESTMENT" and r["direction"] == "in"),
            "partners": names(lambda r: r["category"] == "PARTNERSHIP"),
            "competitors": names(lambda r: r["category"] == "COMPETITION"),
            "customers": names(lambda r: r["category"] == "SUPPLY" and r["direction"] == "out"),
            "suppliers": names(lambda r: r["category"] == "SUPPLY" and r["direction"] == "in"),
            "people": names(lambda r: r["category"] == "LEADERSHIP" and r["other_type"] == "PERSON"),
            "launches": names(lambda r: r["category"] == "LAUNCH" and r["direction"] == "out"),
        }
        by_cat: dict[str, int] = defaultdict(int)
        for r in rel:
            by_cat[r["category"]] += 1
        node = self._node_json(n)
        return {"entity": node, "summary": summary, "by_category": dict(by_cat), "relations": rel,
                "documents": sorted({doc for r in rel for doc in r["docs"]})}

    def changes(self, doc_id: Optional[str] = None) -> dict:
        """What the given document (default: the most recently added) contributed that was not there before."""
        if doc_id is None and self.doc_meta:
            doc_id = max(self.doc_meta, key=lambda k: self.doc_meta[k]["seq"])
        if doc_id not in self.doc_meta:
            return {"doc": None, "new_entities": [], "new_relations": [], "reinforced": 0}
        new_rel = [self._fact(u, v, d) for u, v, d in self.g.edges(data=True) if d.get("first_doc") == doc_id]
        reinforced = sum(1 for _, _, d in self.g.edges(data=True) if doc_id in d["docs"] and d.get("first_doc") != doc_id)
        ents = [self._node_json(n) for n, d in self.g.nodes(data=True) if d.get("first_doc") == doc_id]
        new_rel.sort(key=lambda f: (f["category"] not in DEAL_CATEGORIES, -f["support"]))
        return {"doc": doc_id, "new_entities": ents, "new_relations": new_rel, "reinforced": reinforced}

    def facets(self) -> dict:
        types: dict[str, int] = defaultdict(int)
        for _, d in self.g.nodes(data=True):
            types[d["type"]] += 1
        cats: dict[str, int] = defaultdict(int)
        for _, _, d in self.g.edges(data=True):
            cats[d.get("category", "OTHER")] += 1
        return {"types": dict(types), "categories": dict(cats), "documents": self.documents()}

    # ── natural-language questions over the graph ────────────────────────────

    def mentioned(self, question: str) -> list[str]:
        qn = f" {normalize_name(question)} "
        found: list[tuple[str, int]] = []
        for n, d in self.g.nodes(data=True):
            if d["type"] == "CONCEPT":
                continue
            names = {n} | {normalize_name(a) for a in d["aliases"]}
            for nm in names:
                if len(nm) >= 2 and f" {nm} " in qn:
                    found.append((n, len(nm)))
                    break
        found.sort(key=lambda x: -x[1])
        picked: list[str] = []
        for n, _ in found:
            if not any(n in p or p in n for p in picked):
                picked.append(n)
        # keep question order
        return sorted(picked, key=lambda n: qn.find(f" {n} ") if f" {n} " in qn else 10**6)

    def ask(self, question: str) -> dict:
        q = question.lower()
        ents = self.mentioned(question)
        intent = next((c for c, rx in _INTENTS if rx.search(q)), None)
        year_m = _YEAR.search(q)
        year = int(year_m.group(1)) if year_m else None
        facts: list[dict] = []
        path = None
        if len(ents) >= 2 and (_CONNECT.search(q) or intent is None):
            res = self.shortest_path(ents[0], ents[1])
            if res and res["hops"]:
                path = res["path"]
                for s in res["steps"]:
                    u, v = (s["from"], s["to"]) if s["direction"] == "forward" else (s["to"], s["from"])
                    key = next(k for k, d in self.g.get_edge_data(u, v).items() if d["relation"] == s["relation"])
                    facts.append(self._fact(u, v, self.g.get_edge_data(u, v)[key]))
        elif ents:
            for e in ents[:2]:
                facts += self.facts(category=intent, entity=e, year=year)
        elif intent or year:
            facts = self.facts(category=intent, year=year, deals_only=intent is None)
        seen, uniq = set(), []
        for f in sorted(facts, key=lambda f: (-f["support"], f["year"] is None)):
            k = (f["from_id"], f["relation"], f["to_id"], f["negated"], f["year"])
            if k not in seen:
                seen.add(k); uniq.append(f)
        uniq = uniq[:15] if path is None else facts
        for f in uniq:
            f["text"] = _fact_text(f)
        if uniq:
            who = ", ".join(self.g.nodes[e]["label"] for e in ents[:2])
            head = (f"{who} are connected in {len(uniq)} step(s):" if path else
                    f"Found {len(uniq)} fact(s)" + (f" about {who}" if who else "") + (f" in {year}" if year else "") + ":")
            answer = head + "\n" + "\n".join(f"{i}. {f['text']}  [{f['doc']}]" for i, f in enumerate(uniq, 1))
        elif len(ents) >= 2 and path is None and (_CONNECT.search(q) or intent is None):
            answer = "No connection between these entities in the graph."
        else:
            answer = "The graph has no facts that answer this. Try naming a company or person it contains."
        return {"answer": answer, "facts": uniq, "entities": [self.g.nodes[e]["label"] for e in ents],
                "intent": intent, "path": path, "grounded": bool(uniq)}

    # ── export ───────────────────────────────────────────────────────────────

    def export_csv(self) -> str:
        import csv, io
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["source", "source_type", "relation", "category", "target", "target_type", "negated", "year",
                    "amount", "support", "documents", "evidence"])
        for f in self.facts():
            w.writerow([f["from"], f["from_type"], f["relation"], f["category"], f["to"], f["to_type"], f["negated"],
                        f["year"] or "", f["amount"] or "", f["support"], "; ".join(f["docs"]), f["sentence"]])
        return buf.getvalue()

    def export_graphml(self) -> str:
        h = nx.MultiDiGraph()
        for n, d in self.g.nodes(data=True):
            h.add_node(n, label=d["label"], type=d["type"], mentions=d["mentions"], aliases="; ".join(d["aliases"]))
        for u, v, d in self.g.edges(data=True):
            attrs = {"relation": d["relation"], "category": d.get("category", "OTHER"), "negated": d["negated"],
                     "support": d["support"], "documents": "; ".join(sorted(d["docs"])),
                     "evidence": d["evidence"][0]["sentence"] if d["evidence"] else ""}
            if d.get("year"):
                attrs["year"] = d["year"]
            if d.get("amount"):
                attrs["amount"] = d["amount"]
            h.add_edge(u, v, **attrs)
        return '<?xml version="1.0" encoding="UTF-8"?>\n' + "\n".join(nx.generate_graphml(h))

    # ── serialisation ────────────────────────────────────────────────────────

    def _node_json(self, n: str, rank: Optional[dict] = None) -> dict:
        d = self.g.nodes[n]
        return {"id": n, "label": d["label"], "type": d["type"], "mentions": d["mentions"],
                "aliases": d["aliases"][:6], "degree": self.g.degree(n),
                "importance": round(rank.get(n, 0.0), 4) if rank else 0.0}

    def subgraph_json(self, nodes: Optional[set] = None, focus: Optional[str] = None, max_nodes: int = 150,
                      types: Optional[set] = None, categories: Optional[set] = None, doc: Optional[str] = None,
                      min_support: int = 1) -> dict:
        sub = self.g if nodes is None else self.g.subgraph(nodes)
        filtered = bool(types or categories or doc or min_support > 1)
        if filtered:
            keep_e = [(u, v, k) for u, v, k, d in sub.edges(keys=True, data=True)
                      if (not categories or d.get("category", "OTHER") in categories)
                      and (not doc or doc in d["docs"]) and d["support"] >= min_support
                      and (not types or (self.g.nodes[u]["type"] in types and self.g.nodes[v]["type"] in types))]
            sub = self.g.edge_subgraph(keep_e)
        rank = nx.pagerank(nx.DiGraph(sub)) if sub.number_of_nodes() else {}
        keep = sorted(sub.nodes, key=lambda n: -rank.get(n, 0))[:max_nodes]
        if focus and focus in self.g and focus not in keep:
            keep.append(focus)
        keep_set = set(keep)
        comm_of = {}
        for i, comm in enumerate(self.communities()):
            for n in comm:
                comm_of[n] = i
        nodes_json = []
        for n in keep:
            nj = self._node_json(n, rank)
            nj["community"] = comm_of.get(n, -1)
            nodes_json.append(nj)
        edges = [
            {"source": u, "target": v, "relation": d["relation"], "negated": d["negated"],
             "category": d.get("category", "OTHER"), "year": d.get("year"), "amount": d.get("amount"),
             "docs": sorted(d["docs"]), "support": d["support"], "evidence": d["evidence"]}
            for u, v, d in sub.edges(data=True) if u in keep_set and v in keep_set
        ]
        return {"graph_id": self.graph_id, "focus": focus, "nodes": nodes_json, "edges": edges}

    def stats(self) -> dict:
        return {"graph_id": self.graph_id, "nodes": self.g.number_of_nodes(), "edges": self.g.number_of_edges(),
                "documents": len(self.doc_meta), "communities": len(self.communities())}

    def to_dict(self) -> dict:
        return {"graph_id": self.graph_id, "docs": sorted(self.doc_meta), "doc_meta": self.doc_meta, "seq": self.seq,
                "nodes": [{"key": n, **d} for n, d in self.g.nodes(data=True)],
                "edges": [{"u": u, "v": v, **d} for u, v, d in self.g.edges(data=True)]}

    @classmethod
    def from_dict(cls, payload: dict) -> "KnowledgeGraph":
        kg = cls(payload["graph_id"])
        docs = payload.get("docs", [])
        kg.doc_meta = payload.get("doc_meta") or {d: {"added": 0.0, "seq": i + 1, "triples": 0, "new_edges": 0}
                                                 for i, d in enumerate(docs)}
        kg.seq = payload.get("seq", len(kg.doc_meta))
        for n in payload["nodes"]:
            key = n.pop("key")
            n.setdefault("first_doc", "")
            kg.g.add_node(key, **n)
        for e in payload["edges"]:
            u, v = e.pop("u"), e.pop("v")
            if "docs" not in e:                                   # graphs saved before workspaces
                counts: dict[str, int] = defaultdict(int)
                for ev in e.get("evidence", []):
                    counts[ev["doc"]] += 1
                e["docs"] = dict(counts) or {"doc": e.get("support", 1)}
            e.setdefault("category", categorize(e["relation"]))
            e.setdefault("first_doc", next(iter(e["docs"])))
            e.setdefault("year", None); e.setdefault("amount", None)
            kg.g.add_edge(u, v, **e)
        return kg


# ═════════════════════════════════════════════════════════════════════════════
# Store
# ═════════════════════════════════════════════════════════════════════════════

class GraphStore:
    def __init__(self, directory: Optional[Path] = DATA_DIR):
        self.dir = Path(directory) if directory else None
        self._graphs: dict[str, KnowledgeGraph] = {}
        if self.dir:
            self.dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _safe(graph_id: str) -> str:
        return re.sub(r"[^\w.-]", "_", graph_id)[:64] or "default"

    def get(self, graph_id: str, create: bool = False) -> Optional[KnowledgeGraph]:
        gid = self._safe(graph_id)
        if gid in self._graphs:
            return self._graphs[gid]
        if self.dir and (self.dir / f"{gid}.json").exists():
            kg = KnowledgeGraph.from_dict(json.loads((self.dir / f"{gid}.json").read_text(encoding="utf-8")))
            self._graphs[gid] = kg
            return kg
        if create:
            self._graphs[gid] = KnowledgeGraph(gid)
            return self._graphs[gid]
        return None

    def save(self, kg: KnowledgeGraph) -> None:
        if self.dir:
            self.dir.mkdir(parents=True, exist_ok=True)
            (self.dir / f"{kg.graph_id}.json").write_text(json.dumps(kg.to_dict(), ensure_ascii=False), encoding="utf-8")

    def delete(self, graph_id: str) -> bool:
        gid = self._safe(graph_id)
        existed = self._graphs.pop(gid, None) is not None
        if self.dir and (self.dir / f"{gid}.json").exists():
            (self.dir / f"{gid}.json").unlink()
            existed = True
        return existed

    def list(self) -> list[dict]:
        ids = set(self._graphs)
        if self.dir:
            ids |= {p.stem for p in self.dir.glob("*.json")}
        return [self.get(i).stats() for i in sorted(ids)]


_store: Optional[GraphStore] = None


def get_store() -> GraphStore:
    global _store
    if _store is None:
        _store = GraphStore()
    return _store
