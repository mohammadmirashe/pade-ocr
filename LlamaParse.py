"""Backward-compatible secure launcher for the optional LlamaParse engine."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from pade_ocr.cli import main  # noqa: E402

raise SystemExit(main(["extract", *sys.argv[1:], "--engine", "llamaparse"]))
