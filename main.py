"""Backward-compatible launcher. Prefer installing the `pade` command."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from pade_ocr.cli import main  # noqa: E402

raise SystemExit(main())
