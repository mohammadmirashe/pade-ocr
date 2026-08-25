#!/usr/bin/env python3
"""Reproduce the descriptive pilot statistics reported in the paper.

The pairwise distances produced here measure disagreement between two extraction
pipelines. They are not OCR accuracy estimates because no human transcription is
available as ground truth.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

PERSIAN_TRANSLATION = str.maketrans(
    {
        "ي": "ی",
        "ى": "ی",
        "ك": "ک",
        "ؤ": "و",
        "ۀ": "ه",
        "ة": "ه",
        "٠": "0",
        "١": "1",
        "٢": "2",
        "٣": "3",
        "٤": "4",
        "٥": "5",
        "٦": "6",
        "٧": "7",
        "٨": "8",
        "٩": "9",
        "۰": "0",
        "۱": "1",
        "۲": "2",
        "۳": "3",
        "۴": "4",
        "۵": "5",
        "۶": "6",
        "۷": "7",
        "۸": "8",
        "۹": "9",
    }
)


def load_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).translate(PERSIAN_TRANSLATION)
    text = re.sub(r"[#|*_`~]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip().casefold()


def multiset_disagreement(left: list | str, right: list | str, width: int) -> tuple[int, int]:
    """Return the Sørensen--Dice disagreement numerator and denominator."""
    left_grams = Counter(
        tuple(left[index : index + width]) for index in range(len(left) - width + 1)
    )
    right_grams = Counter(
        tuple(right[index : index + width]) for index in range(len(right) - width + 1)
    )
    denominator = sum(left_grams.values()) + sum(right_grams.values())
    if denominator == 0:
        return (0 if left == right else 1), 1
    intersection = sum((left_grams & right_grams).values())
    return denominator - 2 * intersection, denominator


def summarize(rows: list[dict], path: Path) -> dict:
    texts = [row.get("text", "") for row in rows]
    return {
        "path": path.name,
        "sha256": sha256(path),
        "records": len(rows),
        "raw_characters": sum(map(len, texts)),
        "normalized_characters": sum(len(normalize(text)) for text in texts),
        "empty_records": sum(not text.strip() for text in texts),
        "schema": sorted({key for row in rows for key in row}),
        "methods": dict(sorted(Counter(row.get("method", "unspecified") for row in rows).items())),
    }


def compare(native: list[dict], parser: list[dict]) -> dict:
    native_by_page = {row["page"]: row.get("text", "") for row in native}
    parser_by_page = {row["page"]: row.get("text", "") for row in parser}
    pages = sorted(native_by_page.keys() & parser_by_page.keys())

    char_difference = char_denominator = 0
    word_difference = word_denominator = 0
    exact_pages = 0
    for page in pages:
        left = normalize(native_by_page[page])
        right = normalize(parser_by_page[page])
        exact_pages += left == right
        difference, denominator = multiset_disagreement(left, right, width=3)
        char_difference += difference
        char_denominator += denominator
        left_words, right_words = left.split(), right.split()
        difference, denominator = multiset_disagreement(left_words, right_words, width=2)
        word_difference += difference
        word_denominator += denominator

    return {
        "paired_pages": len(pages),
        "exactly_equal_normalized_pages": exact_pages,
        "character_trigram_dice_disagreement": round(char_difference / char_denominator, 6),
        "word_bigram_dice_disagreement": round(word_difference / word_denominator, 6),
        "interpretation": (
            "Pairwise multiset disagreement only; human ground truth is required for CER/WER."
        ),
    }


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument("--native", type=Path, default=project_root / "output.txt")
    parser.add_argument("--parser", type=Path, default=project_root / "output.jsonl")
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("results.json"))
    args = parser.parse_args()

    native_rows = load_jsonl(args.native)
    parser_rows = load_jsonl(args.parser)
    report = {
        "native_extraction": summarize(native_rows, args.native),
        "cloud_parser": summarize(parser_rows, args.parser),
        "comparison": compare(native_rows, parser_rows),
    }
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
