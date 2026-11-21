"""
file_extract.py — turn uploaded files into text.

  extract_text(name, raw)   pdf / txt / md  → text
"""
from __future__ import annotations


class UnsupportedFile(ValueError):
    pass


def _ext(name: str) -> str:
    return name.rsplit(".", 1)[-1].lower() if "." in name else ""


def extract_text(name: str, raw: bytes) -> str:
    ext = _ext(name)
    if ext == "pdf":
        from pdf_text import parse_pdf
        return parse_pdf(raw)
    if ext in ("txt", "md", ""):
        return raw.decode("utf-8", errors="replace")
    raise UnsupportedFile(f"Unsupported file type '.{ext}' (use PDF, TXT or MD)")
