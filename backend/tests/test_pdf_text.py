"""PDF reading: text layer first, OCR only for pages that need it."""
import io

import fitz
import pytest

import pdf_text
from pdf_text import MIN_PAGE_CHARS, ocr_image, parse_pdf

REAL = "This page has a genuine text layer with plenty of characters on it for extraction purposes."


def make_pdf(pages):
    """pages: list of str (text page) or None (blank page standing in for a scan)."""
    doc = fitz.open()
    for p in pages:
        page = doc.new_page()
        if p:
            page.insert_text((72, 100), p)
    raw = doc.tobytes()
    doc.close()
    return raw


class SpyOCR:
    def __init__(self, text="scanned words"):
        self.text, self.calls = text, 0

    def __call__(self, png):
        self.calls += 1
        assert png[:4] == b"\x89PNG"
        return f"{self.text} {self.calls}"


def test_a_pdf_with_a_text_layer_never_calls_ocr():
    spy = SpyOCR()
    out = parse_pdf(make_pdf([REAL, REAL.replace("genuine", "second")]), ocr=spy)
    assert spy.calls == 0 and "genuine" in out and "second" in out


def test_only_the_scanned_pages_are_ocrd_and_order_is_kept():
    spy = SpyOCR()
    out = parse_pdf(make_pdf([REAL, None, REAL.replace("genuine", "third")]), ocr=spy)
    assert spy.calls == 1
    assert out.index("genuine") < out.index("scanned words 1") < out.index("third")


def test_a_pdf_with_no_text_layer_at_all_is_ocrd_page_by_page():
    spy = SpyOCR()
    out = parse_pdf(make_pdf([None, None, None]), ocr=spy)
    assert spy.calls == 3 and out.count("scanned words") == 3


def test_a_page_with_only_a_few_characters_counts_as_scanned():
    assert len("p. 3") < MIN_PAGE_CHARS
    spy = SpyOCR()
    parse_pdf(make_pdf([REAL, "p. 3"]), ocr=spy)
    assert spy.calls == 1


def test_one_failing_page_does_not_lose_the_others():
    def flaky(png):
        raise RuntimeError("boom")
    out = parse_pdf(make_pdf([REAL, None]), ocr=flaky)
    assert "genuine" in out


def test_missing_ocr_package_keeps_the_text_pages_and_stops_trying():
    calls = []

    def no_engine(png):
        calls.append(1)
        raise ImportError("rapidocr")
    out = parse_pdf(make_pdf([REAL, None, None]), ocr=no_engine)
    assert "genuine" in out and len(calls) == 1


def test_empty_ocr_result_leaves_the_page_out():
    assert parse_pdf(make_pdf([REAL, None]), ocr=lambda png: "  ").strip() == REAL


def test_garbage_input_gives_empty_text_not_a_crash():
    assert parse_pdf(b"this is not a pdf", ocr=lambda png: "x") == ""


def test_ocr_image_rejects_non_images():
    assert ocr_image(b"not an image") == ""


def test_extract_text_reads_pdfs_through_the_page_parser(monkeypatch):
    from file_extract import extract_text
    monkeypatch.setattr(pdf_text, "parse_pdf", lambda raw: "from parser")
    assert extract_text("a.pdf", b"%PDF") == "from parser"


def test_diligence_uses_the_same_parser(monkeypatch):
    from agents import diligence_agent
    monkeypatch.setattr(pdf_text, "parse_pdf", lambda raw: "shared")
    assert diligence_agent._parse_pdf_bytes(b"x") == "shared"


@pytest.mark.model
def test_real_ocr_reads_a_scanned_page_next_to_a_text_page():
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 34)
    img = Image.new("RGB", (1240, 1000), "white")
    d = ImageDraw.Draw(img)
    for i, line in enumerate(["Quarterly Report 2024", "Revenue grew by 12 percent to 4.5 million dollars."]):
        d.text((80, 100 + i * 70), line, fill="black", font=font)
    buf = io.BytesIO(); img.save(buf, "PNG")
    doc = fitz.open()
    doc.new_page().insert_text((72, 100), REAL)
    scan = doc.new_page(width=620, height=500)
    scan.insert_image(scan.rect, stream=buf.getvalue())
    out = parse_pdf(doc.tobytes())
    assert "genuine text layer" in out and "Quarterly Report" in out and "12 percent" in out
