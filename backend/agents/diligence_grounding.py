"""
agents/diligence_grounding.py — check what the model says against the filing. No models, no network.

    Source          one filing: its normalised text, word-shingles for quote checks, every number it contains
    quote_found     is this quote really in the filing (word for word, or nearly)
    numbers_check   every figure in a claim must appear in the filing, in any scale (units, thousands, millions)
    drop_unsupported_sentences   remove the sentences of a text whose figures the filing does not support

A figure counts as supported when the filing holds a number equal to it within the rounding the claim implies
("$125.1 million" matches 125,105,539 and also 125,105 in a table marked "in thousands").
"""
from __future__ import annotations

import bisect
import re

_WORD = re.compile(r"[a-z0-9]+")
_SHINGLE = 5
_QUOTE_MIN_WORDS = 5
_QUOTE_MIN_SHARE = 0.8                 # share of a quote's 5-word runs that must occur in the filing

_NUMBER = re.compile(
    r"(?P<cur>[$€£])?\s?(?P<num>\d[\d,]*(?:\.\d+)?)"
    r"(?:\s?(?P<long>million|billion|thousand|trillion)|(?P<short>(?<=\d)(?:M|bn|K))\b)?"
    r"(?P<pct>\s?%)?", re.I)
_MULT = {"thousand": 1e3, "million": 1e6, "billion": 1e9, "trillion": 1e12, "k": 1e3, "m": 1e6, "bn": 1e9}
_SENTENCE = re.compile(r"(?<=[.!?])\s+")
_PLAIN = re.compile(r"\d[\d,]*(?:\.\d+)?")
_WITH_UNIT = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s?(million|billion|thousand)\b", re.I)
_PERCENT = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s?%")
_IN_THOUSANDS = re.compile(r"in thousands|\(000s?\)|\$000", re.I)
_IN_MILLIONS = re.compile(r"in millions", re.I)


def normalize(text: str) -> str:
    return " ".join(_WORD.findall((text or "").lower()))


def _shingles(words: list[str], n: int = _SHINGLE) -> set[str]:
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def _to_float(raw: str):
    try:
        return float(raw.replace(",", "").rstrip("."))
    except ValueError:
        return None


class Source:
    """Numbers are kept as printed. A figure may also be read in thousands or millions, but only when the filing
    says it prints figures that way; "3.6 million" written out in the text counts as 3,600,000."""

    def __init__(self, text: str):
        self.norm = normalize(text)
        words = self.norm.split()
        self.shingles = _shingles(words)
        nums = {v for v in (_to_float(m) for m in _PLAIN.findall(text)) if v is not None}
        for raw, unit in _WITH_UNIT.findall(text):
            v = _to_float(raw)
            if v is not None:
                nums.add(v * _MULT[unit.lower()])
        self.numbers = sorted(nums)
        self.percents = sorted({v for v in (_to_float(m) for m in _PERCENT.findall(text)) if v is not None})
        self.scales = (1.0,) + ((1e3,) if _IN_THOUSANDS.search(text) else ()) + ((1e6,) if _IN_MILLIONS.search(text) else ())


def quote_found(quote: str, source: Source, min_words: int = _QUOTE_MIN_WORDS) -> bool:
    """A quote is found when it occurs in the filing, or at least 80% of its 5-word runs do (line breaks and
    hyphenation in the extracted text change a few words). A short quote, such as a table row, must match exactly;
    callers lower `min_words` only for a quote that carries a figure."""
    words = normalize(quote).split()
    if len(words) < min_words:
        return False
    if " ".join(words) in source.norm:
        return True
    if len(words) < _SHINGLE:                      # too short for a partial match: only an exact match counts
        return False
    runs = _shingles(words)
    return len(runs & source.shingles) / len(runs) >= _QUOTE_MIN_SHARE


def claim_figures(text: str) -> list[dict]:
    """The figures worth checking in a claim: money, percentages, large or unit-bearing numbers.
    Years, day numbers and small counts are not figures."""
    figs = []
    for m in _NUMBER.finditer(text or ""):
        raw = m.group("num").rstrip(",")
        frac = raw.split(".")[1] if "." in raw else ""
        value = _to_float(raw)
        if value is None:
            continue
        unit = (m.group("long") or m.group("short") or "").lower()
        pct = bool(m.group("pct"))
        money = bool(m.group("cur"))
        if not (money or unit or pct) and not frac:
            if 1900 <= value <= 2100 or value < 1000 and "," not in raw:
                continue                            # a year, a day of the month, a small count
        mult = _MULT.get(unit, 1.0)
        figs.append({"text": m.group().strip(), "value": value * mult, "pct": pct,
                     "tol": 0.5 * 10 ** -len(frac) * mult + 1e-9})       # half a unit of the last digit written
    return figs


def _near(value: float, tol: float, numbers: list[float]) -> bool:
    i = bisect.bisect_left(numbers, value - tol)
    return i < len(numbers) and numbers[i] <= value + tol


def _supported(fig: dict, source: Source) -> bool:
    if fig["pct"]:
        return _near(fig["value"], fig["tol"], source.percents)       # a percentage must be printed with a %
    return any(_near(fig["value"] / k, fig["tol"] / k, source.numbers) for k in source.scales)


def numbers_check(claim: str, source: Source) -> tuple[list[str], list[str]]:
    """(figures the filing supports, figures it does not)."""
    ok, bad = [], []
    for fig in claim_figures(claim):
        (ok if _supported(fig, source) else bad).append(fig["text"])
    return ok, bad


def drop_unsupported_sentences(text: str, source: Source) -> tuple[str, int]:
    """Keep only the sentences whose figures the filing supports. Returns (text, sentences dropped)."""
    kept, dropped = [], 0
    for sentence in _SENTENCE.split((text or "").strip()):
        if not sentence:
            continue
        if numbers_check(sentence, source)[1]:
            dropped += 1
        else:
            kept.append(sentence)
    return " ".join(kept), dropped


def cosine_duplicates(vectors, threshold: float) -> list[int]:
    """Indexes of items that repeat an earlier one (cosine similarity above threshold; vectors normalised)."""
    dup = []
    for i in range(len(vectors)):
        if any(float(vectors[i] @ vectors[j]) > threshold for j in range(i) if j not in dup):
            dup.append(i)
    return dup
