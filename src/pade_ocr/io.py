from __future__ import annotations

import json
import os
import tempfile
from collections import Counter
from collections.abc import Iterable
from pathlib import Path

from .models import ExtractionRecord
from .quality import assess_text


def write_jsonl(records: Iterable[ExtractionRecord], output: Path) -> int:
    """Atomically write records so failed runs cannot corrupt prior output."""
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=output.parent, prefix=f".{output.name}.", delete=False
        ) as stream:
            temporary = Path(stream.name)
            for record in records:
                stream.write(json.dumps(record.to_dict(), ensure_ascii=False) + "\n")
                count += 1
        os.replace(temporary, output)
    except Exception:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
        raise
    return count


def validate_jsonl(path: Path) -> dict:
    pages: list[dict] = []
    methods: Counter[str] = Counter()
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc.msg}") from exc
            quality = assess_text(str(row.get("text", "")))
            methods[str(row.get("method", "unspecified"))] += 1
            pages.append({"page": row.get("page"), **quality.to_dict()})
    mean_score = sum(page["score"] for page in pages) / len(pages) if pages else 0.0
    return {
        "schema_version": 1,
        "source": path.name,
        "records": len(pages),
        "methods": dict(sorted(methods.items())),
        "mean_heuristic_score": round(mean_score, 4),
        "usable_records": sum(bool(page["usable"]) for page in pages),
        "warning": "Heuristic routing score only; not OCR accuracy, CER, or WER.",
        "pages": pages,
    }


def write_json(value: dict, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
