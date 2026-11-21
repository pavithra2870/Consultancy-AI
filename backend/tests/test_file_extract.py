"""File parsing for uploads: PDF / text → text."""
import pytest

from file_extract import UnsupportedFile, extract_text


def _pdf(text):
    import fitz
    doc = fitz.open(); page = doc.new_page()
    page.insert_text((72, 72), text)
    return doc.tobytes()


def test_pdf_text():
    assert "keyboard" in extract_text("p.pdf", _pdf("Great keyboard, very comfortable to type on."))


def test_txt_text_and_unsupported():
    assert "Battery" in extract_text("r.txt", b"Battery is great and long lasting")
    with pytest.raises(UnsupportedFile):
        extract_text("x.docx", b"")
