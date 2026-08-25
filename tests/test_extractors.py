import pymupdf
import pytest

from pade_ocr.extractors import extract_local


def test_native_pdf_extraction(tmp_path) -> None:
    path = tmp_path / "sample.pdf"
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), "Native PDF text used for a deterministic integration test.")
    document.save(path)
    document.close()
    records = list(extract_local(path, engine="native"))
    assert len(records) == 1
    assert records[0].method == "native"
    assert "deterministic integration test" in records[0].text


def test_invalid_dpi_is_rejected(tmp_path) -> None:
    path = tmp_path / "sample.pdf"
    path.write_bytes(b"placeholder")
    with pytest.raises(ValueError, match="DPI"):
        list(extract_local(path, dpi=20))


def test_missing_input_is_reported(tmp_path) -> None:
    with pytest.raises(FileNotFoundError):
        list(extract_local(tmp_path / "missing.pdf"))
