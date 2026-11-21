"""
agents/diligence_agent.py — Due Diligence Document Analyzer
══════════════════════════════════════════════════════════
A filing is long; a model that reads only its first pages invents the rest. So the analysis works from evidence:

  1. Read the PDF (PyMuPDF, then pdfplumber; scanned pages through OCR).
  2. Split the text into sections (Item 7, Note 9, ...) and index the pieces with the shared hybrid retriever
     (BM25 + dense vectors, reranked).
  3. For six topics (financial statements, debt and covenants, going concern and liquidity, legal, business risks,
     and the analyst's own focus) pull the passages that matter and ask the model about each, in parallel.
     The model must copy a quote word for word for every fact and risk it reports.
  4. Verify. A fact or risk is kept only if its quote is in the filing and every figure it states is in its quote.
     Anything else is dropped and counted.
  5. A core figure still missing (net loss, cash, equity, accumulated deficit, operating cash flow, revenue) is searched
     for directly and asked about once more.
  6. Risk severity follows the wording of its quote (CRITICAL needs a stated event, "could" caps at MEDIUM), repeats
     are merged by meaning, and at most 10 are kept.
  7. The summary and the verdict are written by rules from the verified material (going-concern doubt, cash runway,
     covenant status, sign of equity), not by the model, so they cannot misread a figure and do not change between runs.
  8. Confidence is the share of claims that verified, weighted with how many topics found evidence.

The hosted or local model is chosen in .env (DILIGENCE_LLM); see llm_client.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from typing import Dict, List, Optional

from agents.diligence_grounding import (
    Source, claim_figures, cosine_duplicates, drop_unsupported_sentences, numbers_check, quote_found,
)
from retrieval import HybridIndex, chunk_text

logger = logging.getLogger(__name__)

# ── Constants ─────────────────────────────────────────────────────────────────

SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
VALID_SEVERITIES = set(SEVERITY_ORDER)

_JUNK_ENTITIES = {
    "section", "draft", "ignore", "team", "page", "item", "note",
    "see", "ref", "table", "annex", "appendix", "schedule", "exhibit",
    "attachment", "herein", "hereof", "thereof", "thereto", "whereas",
    "n/a", "tbd", "tbc", "none", "nil",
}

_CHUNK_WORDS = 220
_CHUNK_OVERLAP = 30
_MIN_BLOCK_WORDS = 60            # a shorter block (a table heading in capitals, say) stays with the text before it
_TOP_K = 6                       # passages per topic
_TOP_K_FINANCIALS = 10           # the statements are spread over several pages
_CANDIDATES = 24
_DUPLICATE_SIMILARITY = 0.7
_MAX_RISKS = 10
_MAX_FACTS = 30
_CALL_TIMEOUT = 400
_PARALLEL_CALLS = 3

_NLP = None


def _get_nlp():
    """Return cached spaCy model, loading it once on first call."""
    global _NLP
    if _NLP is None:
        try:
            import spacy
            _NLP = spacy.load("en_core_web_sm")
            logger.info("[Diligence] spaCy model loaded (en_core_web_sm)")
        except Exception as e:
            logger.warning(f"[Diligence] spaCy load failed: {e}")
    return _NLP


# ── Verdict ───────────────────────────────────────────────────────────────────

def _normalize_verdict(v: str) -> str:
    """Normalize free-form LLM verdict strings to canonical values."""
    if not v or not str(v).strip():
        return "Caution"
    v = str(v).lower().strip()
    if any(x in v for x in ["decline", "reject", "do not proceed"]):
        return "Decline"
    if any(x in v for x in ["caution", "risk", "condition"]):
        return "Caution"
    if any(x in v for x in ["proceed", "approve"]):
        return "Proceed"
    return "Caution"


# ── PDF Parsing ───────────────────────────────────────────────────────────────

def _parse_pdf_bytes(file_bytes: bytes) -> str:
    """PDF → text, page by page; scanned pages are read with OCR (see pdf_text)."""
    from pdf_text import parse_pdf
    return parse_pdf(file_bytes)


# ── Amounts by pattern (unchecked; shown separately from the verified figures) ─

_RE_MONEY = re.compile(
    r'(?:USD|GBP|EUR|£|\$|€)\s*[\d,]+(?:\.\d+)?(?:\s*(?:million|billion|thousand|M|B|K))?'
    r'|[\d,]+(?:\.\d+)?\s*(?:million|billion)\s*(?:dollars?|pounds?|euros?)',
    re.IGNORECASE,
)
_RE_PCT = re.compile(r'\b\d+\.?\d*\s*%')
_RE_DATE = re.compile(
    r'\bQ[1-4]\s*\d{4}'
    r'|\b\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4}'
    r'|\b(?:January|February|March|April|May|June|July|August|September|October|November|December)'
    r'\s+\d{1,2},?\s*\d{4}'
)

_REVENUE_KW = re.compile(r'\b(revenues?|sales|turnover|income|receipts|gross profit)\b', re.I)
_DEBT_KW = re.compile(r'\b(debts?|loans?|borrowings?|credit facilit(?:y|ies)|notes? payable|bonds?)\b', re.I)
_LIABILITY_KW = re.compile(r'\b(liabilit(?:y|ies)|obligations?|payables?|deficits?|contingent)\b', re.I)
_COST_KW = re.compile(r'\b(costs?|expenses?|expenditures?|opex|capex|amorti[sz]ation|depreciation)\b', re.I)

_CATEGORY_KW = {"revenue": _REVENUE_KW, "debt": _DEBT_KW, "liabilities": _LIABILITY_KW, "costs": _COST_KW}


def _sentence_bounds(text: str, start: int, end: int) -> tuple:
    """Bounds of the sentence containing text[start:end] (periods inside numbers do not split)."""
    left = 0
    for sep in (". ", "; "):
        i = text.rfind(sep, 0, start)
        if i >= 0:
            left = max(left, i + 2)
    left = max(left, text.rfind("\n", 0, start) + 1)
    cuts = [i for i in (text.find(". ", end), text.find("\n", end), text.find("; ", end)) if i >= 0]
    return left, (min(cuts) + 1 if cuts else len(text))


def _classify_money_mention(context: str, pos: int = -1) -> str:
    """Category of the keyword nearest the amount (pos = amount offset inside context)."""
    best, best_d = "other", None
    anchor = pos if pos >= 0 else len(context) // 2
    for cat, rx in _CATEGORY_KW.items():
        for m in rx.finditer(context):
            d = abs(m.start() - anchor)
            if best_d is None or d < best_d:
                best, best_d = cat, d
    return best


def _extract_financial_entities(text: str) -> Dict:
    buckets: Dict[str, List[str]] = {"revenue": [], "debt": [], "liabilities": [], "costs": [], "other": []}
    seen_money: set = set()

    for m in _RE_MONEY.finditer(text):
        val = m.group().strip()
        if val in seen_money:
            continue
        seen_money.add(val)
        lo, hi = _sentence_bounds(text, m.start(), m.end())
        category = _classify_money_mention(text[lo:hi], m.start() - lo)
        buckets[category].append(val)

    return {
        "revenue": buckets["revenue"][:15],
        "debt": buckets["debt"][:10],
        "liabilities": buckets["liabilities"][:10],
        "costs": buckets["costs"][:10],
        "percentages": list(dict.fromkeys(_RE_PCT.findall(text)))[:12],
        "dates": list(dict.fromkeys(_RE_DATE.findall(text)))[:15],
    }


def _extract_nlp_entities(text: str) -> List[Dict]:
    """spaCy NER — uses globally loaded model."""
    nlp = _get_nlp()
    if nlp is None:
        return []
    try:
        doc = nlp(text[:8000])
        seen: set = set()
        entities: List[Dict] = []
        for ent in doc.ents:
            norm = ent.text.strip().lower()
            if (ent.label_ in {"ORG", "PERSON", "GPE", "MONEY", "DATE", "LAW"} and ent.text not in seen
                    and len(norm) > 2 and norm not in _JUNK_ENTITIES and not norm.isdigit()):
                seen.add(ent.text)
                entities.append({"text": ent.text.strip(), "label": ent.label_})
        return entities[:40]
    except Exception as e:
        logger.warning(f"[Diligence] spaCy NER failed: {e}")
        return []


# ── Sections and evidence ─────────────────────────────────────────────────────

_SECTION_HEAD = re.compile(r"^(?:item\s+\d+[a-c]?\b.*|note\s+\d+\b.*|part\s+[iv]+\b.*)$", re.I)


def _is_heading(line: str) -> bool:
    s = line.strip()
    if not s or len(s) > 90 or s.endswith((".", ",", ";")) and not _SECTION_HEAD.match(s):
        return False
    if _SECTION_HEAD.match(s):
        return True
    letters = [c for c in s if c.isalpha()]
    return len(letters) >= 8 and sum(c.isupper() for c in letters) / len(letters) > 0.85


def _build_chunks(text: str) -> List[Dict]:
    """Passages of ~220 words, each knowing the section it came from."""
    blocks: List[List] = []                    # [section, [lines]]
    section, lines = "Start of document", []
    for line in text.splitlines():
        if _is_heading(line):
            blocks.append([section, lines])
            section, lines = line.strip()[:80], []
        else:
            lines.append(line)
    blocks.append([section, lines])

    merged: List[List] = []                    # short blocks join the one before, so a statement is not torn apart
    for sec, body in blocks:
        words = len(" ".join(body).split())
        if merged and words < _MIN_BLOCK_WORDS:
            merged[-1][1].extend([sec] + body)
        elif words:
            merged.append([sec, list(body)])

    chunks: List[Dict] = []
    for sec, body in merged:
        for piece in chunk_text("\n".join(body), max_words=_CHUNK_WORDS, overlap=_CHUNK_OVERLAP, min_words=1):
            chunks.append({"section": sec, "text": piece, "index_text": f"{sec}. {piece}"})
    return chunks


def _new_index() -> HybridIndex:
    return HybridIndex()


_TOPICS = [
    {"key": "financials", "title": "Financial statements",
     "query": "consolidated balance sheet total assets total liabilities total stockholders equity deficit accumulated "
              "deficit cash and cash equivalents net loss net income revenues net sales cash flows operating activities",
     "task": "Extract these facts if present, for the latest fiscal year: revenue or net sales; net income or net loss; "
             "cash and cash equivalents; total assets; total liabilities; total stockholders' equity or deficit; "
             "accumulated deficit; net cash from operating activities. Report a risk only if the numbers themselves "
             "show a problem, such as a stockholders' deficit or negative operating cash flow."},
    {"key": "debt", "title": "Debt and covenants",
     "query": "debt credit facility term loan notes payable convertible senior secured interest rate maturity "
              "covenants compliance event of default waiver borrowings outstanding availability refinancing",
     "task": "Extract each borrowing (facility, loan, notes, convertible debt) with the amount outstanding, the amount "
             "available, the maturity and the interest rate, and each financial covenant, default or waiver. Report a "
             "risk for covenant breach or default, refinancing, or heavy leverage only if the excerpts support it."},
    {"key": "going_concern", "title": "Going concern and liquidity",
     "query": "substantial doubt going concern liquidity capital resources working capital cash runway additional "
              "financing raise capital auditors opinion",
     "task": "Extract any going-concern statement or auditor doubt, the cash position, working capital and planned "
             "financing. Report risks such as going-concern doubt, insufficient liquidity, or dependence on new capital."},
    {"key": "legal", "title": "Legal and contingencies",
     "query": "legal proceedings litigation lawsuit claims contingencies commitments indemnification investigation "
              "regulatory settlement",
     "task": "Extract pending litigation, investigations, claims, indemnities and commitments, with amounts if stated. "
             "Report a risk only for material legal or regulatory exposure."},
    {"key": "business", "title": "Business and operating risks",
     "query": "risk factors customer concentration dependence on suppliers competition regulation approval key "
              "personnel material weakness internal control product technology",
     "task": "Report risks the company itself describes as material: customer or supplier concentration, regulatory or "
             "approval dependence, key-person dependence, weak internal controls, competition, technology or product risk."},
]

_SCHEMA = ('{"facts": [{"label": "what the number is", "value": "the figure exactly as written", "period": "year or '
           'date it applies to", "quote": "one sentence or table row copied word for word"}], '
           '"risks": [{"category": "Financial | Legal | Operational | Governance", "risk": "short title", '
           '"severity": "CRITICAL | HIGH | MEDIUM | LOW", "quote": "one sentence copied word for word", '
           '"impact": "what could go wrong", "recommendation": "what to check or do"}]}')

_RULES = (
    "You are a due-diligence analyst. Work ONLY from the EXCERPTS below, taken from one company filing.\n"
    "Rules:\n"
    "1. Every fact and every risk needs a \"quote\": one sentence or table row copied word for word from the "
    "excerpts. Never reword a quote.\n"
    "2. Put figures in \"value\" exactly as the quote writes them. Never estimate, convert, round or calculate.\n"
    "3. If the excerpts do not contain something, leave it out. Empty lists are fine and honest.\n"
    "4. Do not invent risks from missing information. A routine balance or an accounting policy is not a risk, and "
    "is not a fact unless the TASK asks for it.\n"
    "5. Severity: CRITICAL only when the excerpts say it has already happened or the auditor or management states "
    "substantial doubt; HIGH for a threat the company states is material; risks the company only says \"could\" or "
    "\"may\" happen are MEDIUM or LOW. If the excerpts say the company is in compliance, do not rate a breach above MEDIUM.\n"
    "6. An accumulated deficit is not a stockholders' deficit: equity is a deficit only when total stockholders' "
    "equity itself is negative (shown in parentheses or as a deficit). A figure printed without units in a table "
    "marked \"in thousands\" is in thousands.\n"
    "7. At most 12 facts and 8 risks. Return ONLY valid JSON, no commentary.\n"
)


def _retrieve(chunks: List[Dict], query: str):
    """Build the index for one filing and pull the passages for every topic."""
    index = _new_index()
    index.add([c["index_text"] for c in chunks], [{"i": i} for i in range(len(chunks))])
    topics = _TOPICS + [{"key": "focus", "title": "Analyst focus", "query": query,
                         "task": f"The analyst asked: {query}. Extract the facts and risks in the excerpts that bear on it."}]
    evidence = {}
    for t in topics:
        hits = index.retrieve(t["query"], top_k=_TOP_K_FINANCIALS if t["key"] == "financials" else _TOP_K,
                              mode="hybrid", rerank=True, candidates=_CANDIDATES)
        evidence[t["key"]] = [chunks[h["i"]] for h in hits]
    return index, topics, evidence


# ── Model calls ───────────────────────────────────────────────────────────────

def _safe_parse_llm_json(raw: str) -> Dict:
    try:
        return json.loads(raw)
    except Exception:
        pass
    try:
        return json.loads(raw[raw.find("{"): raw.rfind("}") + 1])
    except Exception:
        raise ValueError("LLM OUTPUT BROKEN:\n" + (raw or "")[:300])


async def _ask(prompt: str, max_tokens: int = 2500) -> Optional[Dict]:
    import llm_client
    for attempt in range(2):
        try:
            raw = await asyncio.wait_for(
                llm_client.diligence_generate(prompt, max_tokens=max_tokens, temperature=0.1), timeout=_CALL_TIMEOUT)
            if raw:
                return _safe_parse_llm_json(raw)
        except asyncio.TimeoutError:
            logger.warning("[Diligence] model call timed out (attempt %d)", attempt + 1)
        except Exception as e:
            logger.warning("[Diligence] model call failed (attempt %d): %s", attempt + 1, e)
            prompt += "\nReturn valid JSON only."
    return None


async def _ask_topic(topic: Dict, passages: List[Dict], gate: asyncio.Semaphore) -> Optional[Dict]:
    if not passages:
        return None
    excerpts = "\n\n".join(f"[{i}] Section: {p['section']}\n{p['text']}" for i, p in enumerate(passages, 1))
    prompt = (f"{_RULES}\nTOPIC: {topic['title']}\nTASK: {topic['task']}\n\n"
              f"EXCERPTS:\n{excerpts}\n\nSCHEMA:\n{_SCHEMA}\n\nJSON:")
    async with gate:
        out = await _ask(prompt)
    if out is None:
        return None
    sections = {p["section"] for p in passages}
    for item in (out.get("facts") or []) + (out.get("risks") or []):
        if isinstance(item, dict):
            item["topic"] = topic["key"]
    out["_sections"] = sections
    return out


# ── Verification ──────────────────────────────────────────────────────────────

def _section_of(quote: str, passages: Dict[str, List[Dict]]) -> str:
    q = " ".join(quote.lower().split())[:60]
    for plist in passages.values():
        for p in plist:
            if q and q in " ".join(p["text"].lower().split()):
                return p["section"]
    return ""


def _verify_fact(fact: dict, source: Source) -> bool:
    quote, value = str(fact.get("quote") or ""), str(fact.get("value") or "")
    if not value.strip() or not quote_found(quote, source, min_words=3 if claim_figures(value) else 5):
        return False                                          # a table row such as "Net loss $ (23,253)" is a short quote
    return not numbers_check(value, Source(quote))[1]       # the figure must be in the quote, not just somewhere in the filing


def _verify_risk(risk: dict, source: Source) -> bool:
    quote = str(risk.get("quote") or "")
    if not str(risk.get("risk") or "").strip() or not quote_found(quote, source):
        return False
    q = Source(quote)
    if numbers_check(str(risk["risk"]), q)[1]:
        return False                                          # a figure in the title that the quote does not hold
    for field in ("impact", "recommendation"):
        risk[field], _ = drop_unsupported_sentences(str(risk.get(field) or ""), q)
    return True


# ── Severity follows the wording of the quote, not the model's mood ───────────

_STATED = re.compile(r"substantial doubt|going concern", re.I)
_HAPPENED = re.compile(r"in default|not in compliance|bankruptcy|insolven|delist|event of default (?:has|have) occurred", re.I)
_SHOWN = re.compile(r"net loss|accumulated deficit|used in operating|negative|deficit|material weakness(?:es)? "
                    r"(?:was|were|has|have) (?:been )?identified|identified material weakness|restate|impairment", re.I)
_HEDGED = re.compile(r"\b(could|may|might|would|no assurance|if we|if the company|in the event|potential(?:ly)?|"
                     r"there can be no)\b", re.I)


def _calibrate(severity: str, quote: str) -> str:
    """CRITICAL needs a stated event (going-concern doubt, default, insolvency); HIGH needs a stated event or a
    figure that shows trouble; a quote that only says something "could" happen is MEDIUM at most."""
    happened = bool(_STATED.search(quote) or (_HAPPENED.search(quote) and not _HEDGED.search(quote)))
    if severity == "CRITICAL" and not happened:
        severity = "HIGH"
    if severity == "HIGH" and _HEDGED.search(quote) and not (happened or _SHOWN.search(quote)):
        severity = "MEDIUM"
    return severity


def _embed(index, texts: List[str]):
    import numpy as np
    return np.asarray(index.encoder.encode(texts, normalize_embeddings=True, show_progress_bar=False), dtype="float32")


def _merge_duplicate_risks(index, risks: List[Dict]) -> List[Dict]:
    """Same meaning, different words: keep the most severe of each group (first one on a tie)."""
    if len(risks) < 2:
        return risks
    risks = sorted(risks, key=lambda r: SEVERITY_ORDER.get(r["severity"], 2))
    dup = set(cosine_duplicates(_embed(index, [f"{r['risk']}. {r['quote']}" for r in risks]), _DUPLICATE_SIMILARITY))
    return [r for i, r in enumerate(risks) if i not in dup]


def _rank_risks(risks: List[Dict]) -> List[Dict]:
    return sorted(risks, key=lambda r: SEVERITY_ORDER.get((r.get("severity") or "MEDIUM").upper(), 2))


# ── Key figures: which verified fact is the net loss, the cash, the equity ... ─

_KEYS = {   # key: (what the text just before the figure must say, what it must not say)
    "net_income": (re.compile(r"net (?:income|loss|\(loss\))"), re.compile(r"per share|before|comprehensive")),
    "revenue": (re.compile(r"net sales|total (?:net )?revenues?|net revenues?|\brevenues?\b"), re.compile(r"cost of|deferred|unearned|per share")),
    "cash": (re.compile(r"cash and cash equivalents|cash, cash equivalents|\bcash\b"),
             re.compile(r"working capital|excluding|restricted|used in|provided by|net (?:increase|decrease)|per share")),
    "total_assets": (re.compile(r"total assets"), re.compile(r"")),
    "total_liabilities": (re.compile(r"total liabilities(?! and)"), re.compile(r"")),
    "equity": (re.compile(r"total (?:stockholders|shareholders).{0,3} ?(?:equity|deficit)|(?:stockholders|shareholders).{0,3} equity"),
               re.compile(r"liabilities and")),
    "accumulated_deficit": (re.compile(r"accumulated deficit"), re.compile(r"")),
    "operating_cf": (re.compile(r"operating activities"), re.compile(r"adjustments|reconcile")),
}
_KEY_NAME = {"net_income": "Net income (loss)", "revenue": "Revenue", "cash": "Cash and cash equivalents",
             "total_assets": "Total assets", "total_liabilities": "Total liabilities",
             "equity": "Total stockholders' equity (deficit)", "accumulated_deficit": "Accumulated deficit",
             "operating_cf": "Net cash from operating activities"}
_KEY_QUERY = {"net_income": "net income net loss basic and diluted per share weighted average shares provision for income taxes",
              "revenue": "net sales total revenues consolidated statements of operations",
              "cash": "cash and cash equivalents consolidated balance sheet",
              "total_assets": "total assets consolidated balance sheet",
              "total_liabilities": "total liabilities consolidated balance sheet",
              "equity": "total stockholders equity deficit consolidated balance sheet",
              "accumulated_deficit": "accumulated deficit consolidated balance sheet stockholders equity",
              "operating_cf": "net cash used in provided by operating activities consolidated statements of cash flows"}
_CORE_KEYS = ("net_income", "cash", "equity", "accumulated_deficit", "operating_cf", "revenue")


def _before(fact: dict) -> str:
    """The 80 characters of the quote just before the fact's figure: what the figure is the figure *of*."""
    quote, value = str(fact["quote"]), str(fact["value"]).strip()
    i = quote.find(value)
    if i < 0:
        digits = re.sub(r"[^\d,.]", "", value)
        i = quote.find(digits) if digits else -1
    return quote[max(0, i - 80):i].lower() if i >= 0 else ""


def _key_of(fact: dict) -> Optional[str]:
    window = _before(fact)
    for key, (needs, bans) in _KEYS.items():
        near = window[-45:]
        if needs.search(near) and not (bans.pattern and bans.search(near)):
            return key
    return None


def _key_figures(facts: List[Dict]) -> Dict[str, Dict]:
    out: Dict[str, Dict] = {}
    for f in sorted(facts, key=lambda f: f.get("topic") not in ("financials", "missing")):   # statements first
        if not claim_figures(f["value"]):
            continue                                             # a sentence is not a figure
        key = _key_of(f)
        if key and key not in out:
            out[key] = f
    return out


def _number(value: str) -> Optional[float]:
    m = re.search(r"\d[\d,]*(?:\.\d+)?", str(value))
    if not m:
        return None
    n = float(m.group().replace(",", ""))
    unit = re.search(r"million|billion|thousand", str(value), re.I)
    n *= {"million": 1e6, "billion": 1e9, "thousand": 1e3}.get(unit.group().lower(), 1.0) if unit else 1.0
    return -n if str(value).strip().startswith(("(", "-", "$(")) or "$(" in str(value) or "$ (" in str(value) else n


def _fact_line(f: dict) -> str:
    return f"{f['label']}: {f['value']}" + (f" ({f['period']})" if f.get("period") else "")


# ── Signals and the verdict ───────────────────────────────────────────────────

_COMPLIANT = re.compile(r"in compliance with (?:all |the )?(?:of )?(?:its |our |the )?(?:financial |debt )?covenants?", re.I)
_BREACH = re.compile(r"not in compliance|(?:was|were|is|are) in (?:breach|violation|default)|has (?:breached|violated)|"
                     r"event of default (?:has|have) occurred", re.I)
_GOING_CONCERN = re.compile(r"substantial doubt", re.I)


def _signals(facts: List[Dict], risks: List[Dict], key: Dict[str, Dict]) -> Dict:
    quotes = [f["quote"] for f in facts] + [r["quote"] for r in risks]
    text = " ".join(quotes)
    covenant_quotes = [q for q in quotes if re.search(r"covenant", q, re.I)]
    breach = any(_BREACH.search(q) and not _HEDGED.search(q) for q in covenant_quotes)
    compliant = any(_COMPLIANT.search(q) for q in covenant_quotes)
    cash, burn, equity = _number(key["cash"]["value"]) if "cash" in key else None, None, None
    if "operating_cf" in key:
        cf = _number(key["operating_cf"]["value"])
        burn = -cf if cf is not None and cf < 0 else None
    if "equity" in key:
        equity = _number(key["equity"]["value"])
    runway = round(cash / burn * 12, 1) if cash and burn else None
    return {"going_concern": bool(_GOING_CONCERN.search(text) and re.search(r"going concern", text, re.I)),
            "covenants": "breach" if breach else "compliant" if compliant else "unknown",
            "negative_equity": equity is not None and equity < 0,
            "runway_months": runway}


def _verdict(signals: Dict, risks: List[Dict], has_material: bool) -> tuple[str, str]:
    """The verdict follows verified signals, so the same filing gives the same verdict every time."""
    if not has_material:
        return "Inconclusive", "Nothing could be verified for this filing."
    reasons = []
    if signals["going_concern"]:
        reasons.append("the filing states substantial doubt about continuing as a going concern")
    if signals["runway_months"] is not None and signals["runway_months"] < 12:
        reasons.append(f"year-end cash covers about {signals['runway_months']} months of the year's operating cash burn")
    if signals["covenants"] == "breach":
        reasons.append("a covenant breach is stated")
    elif signals["covenants"] == "compliant":
        reasons.append("the company states it is in compliance with its covenants")
    if signals["negative_equity"]:
        reasons.append("total stockholders' equity is negative")
    short = signals["runway_months"] is not None and signals["runway_months"] < 6
    if (signals["going_concern"] and (short or signals["covenants"] == "breach")) or \
            (signals["covenants"] == "breach" and signals["negative_equity"]):
        verdict = "Decline"
    elif signals["going_concern"] or signals["negative_equity"] or signals["covenants"] == "breach" or \
            (signals["runway_months"] is not None and signals["runway_months"] < 12) or \
            any(r["severity"] == "CRITICAL" for r in risks) or sum(r["severity"] == "HIGH" for r in risks) >= 3:
        verdict = "Caution"
    else:
        verdict = "Proceed"
    if not reasons:
        reasons.append(f"{sum(r['severity'] in ('CRITICAL', 'HIGH') for r in risks)} verified high-severity risks")
    return verdict, "Verdict from verified signals: " + "; ".join(reasons) + "."


def _summary(key: Dict[str, Dict], facts: List[Dict], risks: List[Dict], signals: Dict, in_thousands: bool) -> str:
    """Written from the verified figures only, so it cannot misread them."""
    parts = []
    shown = [f"{_KEY_NAME[k].lower()} {key[k]['value']}" for k in _CORE_KEYS if k in key]
    if shown:
        note = " Figures are shown as printed; the tables in this filing are marked 'in thousands'." if in_thousands else ""
        parts.append("Key figures from the filing: " + "; ".join(shown) + "." + note)
    debt = [f for f in facts if f.get("topic") == "debt" and "%" not in f["value"] and claim_figures(f["value"])
            and re.search(r"outstanding|term loan|convertible|notes|credit facility|borrowing|loan", f["label"], re.I)
            and not re.search(r"stock|share|rate|interest|covenant|maturity|date", f["label"], re.I)][:3]
    if debt:
        parts.append("Debt: " + "; ".join(_fact_line(f) for f in debt) + ".")
    parts.append("The filing states substantial doubt about the company's ability to continue as a going concern."
                 if signals["going_concern"] else "No going-concern doubt was found in the passages reviewed.")
    parts.append({"compliant": "The company states it is in compliance with its financial covenants.",
                  "breach": "The filing states a covenant breach.",
                  "unknown": "No covenant compliance statement was found in the passages reviewed."}[signals["covenants"]])
    if risks:
        parts.append("Top verified risks: " + "; ".join(r["risk"] for r in risks[:3]) + ".")
    return " ".join(parts)


# ── Pipeline ──────────────────────────────────────────────────────────────────

def _retrieve_missing(index, chunks: List[Dict], keys: List[str]) -> List[Dict]:
    seen, out = set(), []
    for k in keys:
        for h in index.retrieve(_KEY_QUERY[k], top_k=5, mode="hybrid", rerank=True, candidates=_CANDIDATES):
            if h["i"] not in seen:
                seen.add(h["i"])
                out.append(chunks[h["i"]])
    return out


async def _run_pipeline(pdf_text: str, query: str) -> Dict:
    try:
        financial = _extract_financial_entities(pdf_text)
    except Exception as e:
        logger.error(f"[Diligence] Financial extraction error: {e}")
        financial = {"revenue": [], "debt": [], "liabilities": [], "costs": [], "percentages": [], "dates": []}

    source = Source(pdf_text)
    chunks = _build_chunks(pdf_text)
    index, topics, evidence = await asyncio.to_thread(_retrieve, chunks, query)

    gate = asyncio.Semaphore(_PARALLEL_CALLS)
    answers = await asyncio.gather(*[_ask_topic(t, evidence[t["key"]], gate) for t in topics], return_exceptions=True)
    answers = [a for a in answers if isinstance(a, dict)]

    proposed_facts = [f for a in answers for f in (a.get("facts") or []) if isinstance(f, dict)]
    proposed_risks = [r for a in answers for r in (a.get("risks") or []) if isinstance(r, dict)]

    def keep_facts(raw: List[Dict], pool: Dict[str, List[Dict]]) -> List[Dict]:
        kept, seen = [], set()
        for f in raw:
            if not _verify_fact(f, source):
                continue
            k = (str(f["label"]).lower().strip(), str(f["value"]).strip(), str(f.get("period") or "").strip())
            if k not in seen:
                seen.add(k)
                kept.append({"label": str(f["label"]).strip(), "value": str(f["value"]).strip(),
                             "period": str(f.get("period") or "").strip(), "quote": str(f["quote"]).strip(),
                             "section": _section_of(str(f["quote"]), pool), "topic": f.get("topic", "")})
        return kept

    facts = keep_facts(proposed_facts, evidence)

    # a core figure the first pass did not find: search for it directly and ask again
    key = _key_figures(facts)
    missing = [k for k in _CORE_KEYS if k not in key]
    if answers and missing:
        extra = await asyncio.to_thread(_retrieve_missing, index, chunks, missing)
        if extra:
            wanted = "; ".join(_KEY_NAME[k] for k in missing)
            topic = {"key": "missing", "title": "Missing figures",
                     "task": f"Extract only these figures, for the latest fiscal year, if the excerpts show them: {wanted}."}
            more = await _ask_topic(topic, extra, gate)
            if isinstance(more, dict):
                new = [f for f in (more.get("facts") or []) if isinstance(f, dict)]
                proposed_facts += new
                evidence["missing"] = extra
                facts = keep_facts(proposed_facts, evidence)
                key = _key_figures(facts)

    verified_risks = []
    for r in proposed_risks:
        if not _verify_risk(r, source):
            continue
        sev = str(r.get("severity") or "MEDIUM").upper()
        sev = _calibrate(sev if sev in VALID_SEVERITIES else "MEDIUM", str(r["quote"]))
        verified_risks.append({
            "category": str(r.get("category") or "Operational"), "risk": str(r["risk"]).strip(), "severity": sev,
            "quote": str(r["quote"]).strip(), "evidence": str(r["quote"]).strip(), "impact": str(r.get("impact") or ""),
            "recommendation": str(r.get("recommendation") or ""),
            "section": _section_of(str(r["quote"]), evidence), "topic": r.get("topic", "")})
    risks = _rank_risks(await asyncio.to_thread(_merge_duplicate_risks, index, verified_risks))[:_MAX_RISKS]

    claims = len(proposed_facts) + len(proposed_risks)
    verified = len(facts) + len(verified_risks)
    coverage = sum(1 for a in answers if a.get("facts") or a.get("risks")) / max(len(topics), 1)
    confidence = round(0.7 * (verified / claims) + 0.3 * coverage, 2) if claims else 0.0

    signals = _signals(facts, risks, key)
    if not answers:
        analysis = {"summary": "The analysis could not be completed: the language model returned nothing. "
                               "The amounts listed below were found by pattern only and have not been checked.",
                    "financial_highlights": [], "risks": [], "verdict": "Inconclusive",
                    "verdict_reasoning": "No model output to verify.", "worst_case_scenario": ""}
    else:
        has_material = bool(facts or risks)
        verdict, reasoning = _verdict(signals, risks, has_material)
        top = risks[0] if risks else None
        worst = (f"If \"{top['risk']}\" materialises: {top['impact']}" if top and top["impact"].strip() else "")
        in_thousands = bool(re.search(r"in thousands|\(000s?\)", pdf_text, re.I))
        displayed = list(key.values()) + [f for f in facts if f not in key.values() and claim_figures(f["value"])]
        analysis = {"summary": _summary(key, facts, risks, signals, in_thousands) if has_material
                    else "Nothing in the filing could be verified for this focus.",
                    "financial_highlights": [_fact_line(f) for f in key.values()][:12], "risks": risks,
                    "verdict": verdict, "verdict_reasoning": reasoning, "worst_case_scenario": worst}
        facts = displayed[:_MAX_FACTS]

    read_chars = sum(len(p["text"]) for p in {id(p): p for plist in evidence.values() for p in plist}.values())
    verification = {"claims": claims, "verified": verified, "dropped": claims - verified,
                    "evidence_chars": read_chars, "filing_chars": len(pdf_text),
                    "sections": sorted({s for a in answers for s in a.get("_sections", set())})[:30],
                    "signals": signals}
    try:
        ner_entities = _extract_nlp_entities(pdf_text)
    except Exception as e:
        logger.error(f"[Diligence] NER error: {e}")
        ner_entities = []

    return {"financial": financial, "ner_entities": ner_entities, "analysis": analysis, "facts": facts,
            "verification": verification, "confidence": confidence}


# ── Public entry point ────────────────────────────────────────────────────────

_EMPTY_ENTITIES = {"revenue": [], "debt": [], "liabilities": [], "costs": [], "percentages": [], "dates": []}


def _failure(t0: float, summary: str, highlight: str, reasoning: str, worst: str) -> Dict:
    return {"summary": summary, "financial_highlights": [highlight] if highlight else [],
            "extracted_entities": dict(_EMPTY_ENTITIES), "ner_entities": [], "risks": [], "facts": [],
            "verdict": "Inconclusive", "verdict_reasoning": reasoning, "worst_case_scenario": worst,
            "rag_context": [], "confidence_score": 0.0, "verification": {},
            "processing_time_ms": round((time.time() - t0) * 1000, 2)}


async def run_diligence_analysis(file_bytes: bytes, query: str) -> Dict:
    """
    Full due-diligence pipeline for an uploaded PDF.

    Returns summary (built from verified figures), financial_highlights and facts (verified, each with its quote),
    risks (verified, severity calibrated to the quote, de-duplicated, at most 10), verdict and verdict_reasoning (from
    verified signals), worst_case_scenario, confidence_score, verification (claims checked / verified / dropped,
    how much of the filing was read, the signals behind the verdict), extracted_entities (amounts found by pattern,
    unchecked), ner_entities, processing_time_ms.
    """
    t0 = time.time()
    try:
        pdf_text = _parse_pdf_bytes(file_bytes)
    except Exception as e:
        logger.error(f"[Diligence] PDF parsing crashed: {e}")
        pdf_text = ""
    logger.info(f"[Diligence] Extracted text length: {len(pdf_text)}")

    if not pdf_text.strip():
        return _failure(t0, "Could not extract text from the uploaded document. Please ensure the PDF contains "
                            "selectable (non-scanned) text.", "No text could be extracted from this document.",
                        "Insufficient data to render a verdict.", "Unable to assess — document text unreadable.")
    try:
        result = await _run_pipeline(pdf_text, query)
    except Exception as e:
        logger.error(f"[Diligence] Pipeline error: {e}", exc_info=True)
        return _failure(t0, "An internal error occurred during analysis. Please retry.", "",
                        "Pipeline error — unable to render a verdict.",
                        "Analysis could not be completed due to an internal error.")

    analysis = result["analysis"]
    risk_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for r in analysis["risks"]:
        risk_counts[r["severity"]] += 1
    return {
        "summary": analysis["summary"],
        "financial_highlights": analysis["financial_highlights"],
        "facts": result["facts"],
        "extracted_entities": result["financial"],
        "ner_entities": result["ner_entities"],
        "risks": analysis["risks"],
        "verdict": analysis["verdict"],
        "verdict_reasoning": analysis["verdict_reasoning"],
        "worst_case_scenario": analysis["worst_case_scenario"],
        "rag_context": [],
        "confidence_score": result["confidence"],
        "verification": result["verification"],
        "risk_counts": risk_counts,
        "processing_time_ms": round((time.time() - t0) * 1000, 2),
    }
