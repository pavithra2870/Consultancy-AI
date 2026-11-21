"""
pdf_text.py — PDF → text, page by page.

    1. Read the text layer (PyMuPDF, then pdfplumber if that finds nothing).
    2. Any page with almost no text is treated as a scan and read with OCR (RapidOCR, CPU, pip only).

OCR runs only on the pages that need it, so a PDF that mixes real text and scanned pages is read in full.
"""
from __future__ import annotations

import io
import logging
from typing import Callable, List, Optional

logger = logging.getLogger(__name__)

MIN_PAGE_CHARS = 40       # fewer characters than this on a page → treat the page as a scan
OCR_DPI = 200
MIN_OCR_SCORE = 0.5       # drop OCR lines the engine itself is unsure about

_engine = None
OcrPage = Callable[[bytes], str]


def _get_engine():
    global _engine
    if _engine is None:
        from rapidocr_onnxruntime import RapidOCR
        _engine = RapidOCR()
    return _engine


def ocr_image(png: bytes) -> str:
    """OCR one page image (PNG bytes) → text, one line per detected text line, top to bottom."""
    import cv2
    import numpy as np

    img = cv2.imdecode(np.frombuffer(png, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        return ""
    result, _ = _get_engine()(img)
    if not result:
        return ""
    lines = sorted(((box[0][1], box[0][0], text) for box, text, score in result if float(score) >= MIN_OCR_SCORE))
    return "\n".join(t for _, _, t in lines)


def _text_pages(raw: bytes) -> List[str]:
    try:
        import fitz
        doc = fitz.open(stream=raw, filetype="pdf")
        pages = [p.get_text() for p in doc]
        doc.close()
        if any(t.strip() for t in pages):
            return pages
    except Exception as e:
        logger.debug("PyMuPDF failed: %s", e)
    try:
        import pdfplumber
        with pdfplumber.open(io.BytesIO(raw)) as pdf:
            pages = [p.extract_text() or "" for p in pdf.pages]
        if any(t.strip() for t in pages):
            return pages
    except Exception as e:
        logger.warning("pdfplumber failed: %s", e)
    return []


def _page_count(raw: bytes) -> int:
    try:
        import fitz
        doc = fitz.open(stream=raw, filetype="pdf")
        n = len(doc)
        doc.close()
        return n
    except Exception:
        return 0


def _render(raw: bytes, index: int) -> bytes:
    import fitz
    doc = fitz.open(stream=raw, filetype="pdf")
    try:
        return doc[index].get_pixmap(dpi=OCR_DPI).tobytes("png")
    finally:
        doc.close()


def parse_pdf(raw: bytes, ocr: Optional[OcrPage] = None) -> str:
    """Text of a PDF. `ocr` takes PNG bytes and returns text; it defaults to RapidOCR."""
    pages = _text_pages(raw)
    if not pages:                                   # no text layer at all: every page is a scan
        pages = [""] * _page_count(raw)
    ocr = ocr or ocr_image
    scanned = [i for i, t in enumerate(pages) if len(t.strip()) < MIN_PAGE_CHARS]
    done = 0
    for i in scanned:
        try:
            text = ocr(_render(raw, i))
        except ImportError:
            logger.error("RapidOCR is not installed (pip install rapidocr-onnxruntime); scanned pages are skipped")
            break
        except Exception as e:
            logger.warning("OCR failed on page %d: %s", i + 1, e)
            continue
        if text.strip():
            pages[i] = text
            done += 1
    if scanned:
        logger.info("PDF: %d of %d pages needed OCR, %d read", len(scanned), len(pages), done)
    return "\n\n".join(p for p in pages if p.strip())
