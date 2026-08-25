from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

from . import __version__
from .cloud import extract_with_llamaparse
from .extractors import ExtractionError, extract_local
from .io import validate_jsonl, write_json, write_jsonl


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pade", description="Persian-English document extraction")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    extract = commands.add_parser("extract", help="Extract a PDF or image to JSONL")
    extract.add_argument("input", type=Path)
    extract.add_argument("-o", "--output", type=Path)
    extract.add_argument(
        "--engine", choices=("adaptive", "native", "tesseract", "llamaparse"), default="adaptive"
    )
    extract.add_argument("--language", default="fas+eng")
    extract.add_argument("--dpi", type=int, default=300)
    extract.add_argument("--min-native-characters", type=int, default=40)
    extract.add_argument("--min-native-score", type=float, default=0.72)
    extract.add_argument("--tesseract-cmd")
    extract.add_argument("--validation-output", type=Path)
    validate = commands.add_parser("validate", help="Create a transparent heuristic report")
    validate.add_argument("input", type=Path)
    validate.add_argument("-o", "--output", type=Path)
    return parser


def _extract(args: argparse.Namespace) -> int:
    output = args.output or args.input.with_suffix(".jsonl")
    if args.engine == "llamaparse":
        records = asyncio.run(extract_with_llamaparse(args.input))
    else:
        records = extract_local(
            args.input,
            engine=args.engine,
            language=args.language,
            dpi=args.dpi,
            min_native_characters=args.min_native_characters,
            min_native_score=args.min_native_score,
            tesseract_command=args.tesseract_cmd,
        )
    count = write_jsonl(records, output)
    print(f"Wrote {count} record(s) to {output}")
    if args.validation_output:
        write_json(validate_jsonl(output), args.validation_output)
        print(f"Wrote heuristic report to {args.validation_output}")
    return 0


def _validate(args: argparse.Namespace) -> int:
    report = validate_jsonl(args.input)
    if args.output:
        write_json(report, args.output)
        print(f"Wrote report to {args.output}")
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return _extract(args) if args.command == "extract" else _validate(args)
    except (ExtractionError, FileNotFoundError, OSError, RuntimeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
