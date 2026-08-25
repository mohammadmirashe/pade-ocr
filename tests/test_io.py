import json

import pytest

from pade_ocr.io import validate_jsonl, write_jsonl
from pade_ocr.models import ExtractionRecord
from pade_ocr.quality import assess_text


def test_jsonl_round_trip(tmp_path) -> None:
    text = "A sufficiently long technical extraction record for deterministic testing."
    record = ExtractionRecord("sample.pdf", 1, "native", text, assess_text(text))
    output = tmp_path / "nested" / "result.jsonl"
    assert write_jsonl([record], output) == 1
    row = json.loads(output.read_text(encoding="utf-8"))
    assert row["source"] == "sample.pdf"
    assert row["quality"]["score"] == record.quality.score
    report = validate_jsonl(output)
    assert report["records"] == 1
    assert report["methods"] == {"native": 1}
    assert "not OCR accuracy" in report["warning"]


def test_invalid_json_reports_line_number(tmp_path) -> None:
    path = tmp_path / "broken.jsonl"
    path.write_text('{"text": "ok"}\nnot-json\n', encoding="utf-8")
    with pytest.raises(ValueError, match="line 2"):
        validate_jsonl(path)
