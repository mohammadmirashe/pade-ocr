# PADE OCR

**Privacy-aware, adaptive text extraction for Persian--English PDFs and images.**

PADE routes each PDF page between native text extraction and local Tesseract OCR. It can also use LlamaParse as an explicit opt-in cloud engine. Results are emitted as auditable JSON Lines records with source, page, extraction method, text, and a transparent routing heuristic.

> [!IMPORTANT]
> PADE is research software (`0.1.0`, alpha). Its heuristic score is not OCR accuracy, CER, WER, semantic correctness, or calibrated confidence. Human verification is required for safety-critical and publication-quality use.

## Why PADE?

A non-empty PDF text layer is not necessarily reliable. It may be incomplete, duplicated, corrupted, or stored in the wrong reading order. PADE evaluates native text before accepting it and falls back to local OCR when the page does not meet configurable routing thresholds.

## Features

- Page-level adaptive routing for PDFs
- Native extraction with reading-order sorting through PyMuPDF
- Local Persian--English OCR through Tesseract (`fas+eng` by default)
- Optional, explicit LlamaParse cloud integration
- No hard-coded paths or credentials
- In-memory PDF rendering without shared temporary page files
- Atomic JSONL writes that preserve prior output after failures
- Machine-readable validation reports with explicit limitations
- Installable `pade` CLI and `python -m pade_ocr` entry point
- Tests, Ruff configuration, and GitHub Actions CI

## Processing flow

```text
PDF page ──► native extraction ──► routing heuristic ──► accept native
                                      │
                                      └─ below threshold ──► local OCR

Image ─────────────────────────────────────────────────────► local OCR

PDF/image ── explicit --engine llamaparse ──► external cloud service
```

The cloud path is never selected by the local adaptive router.

## Requirements

- Python 3.10 or newer
- Tesseract OCR for scanned PDFs and images
- Persian and English Tesseract language data when using `fas+eng`

```bash
# Ubuntu/Debian
sudo apt install tesseract-ocr tesseract-ocr-fas

# macOS
brew install tesseract tesseract-lang
```

On Windows, install Tesseract with Persian language data and either add it to `PATH` or set `TESSERACT_CMD`. `.env.example` is only a reference; PADE reads values from the process environment and does not automatically load `.env` files.

## Installation

```bash
python -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# Linux/macOS
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -e .
```

Optional cloud support:

```bash
python -m pip install -e ".[cloud]"
```

## Usage

```bash
# Adaptive local extraction
pade extract document.pdf -o result.jsonl --validation-output validation.json

# Force a local method
pade extract document.pdf -o native.jsonl --engine native
pade extract scan.pdf -o ocr.jsonl --engine tesseract --language fas+eng --dpi 300

# Validate existing output
pade validate result.jsonl -o validation.json
```

Windows Tesseract path:

```powershell
pade extract scan.pdf --tesseract-cmd "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

Explicit cloud parsing:

```bash
export LLAMA_CLOUD_API_KEY="your-key"
pade extract document.pdf -o cloud.jsonl --engine llamaparse
```

Legacy launchers remain available during migration:

```bash
python main.py extract document.pdf -o result.jsonl
python LlamaParse.py document.pdf -o cloud.jsonl
```

## Output schema

Each line is one page record:

```json
{
  "source": "document.pdf",
  "page": 1,
  "method": "native",
  "text": "Extracted text...",
  "quality": {
    "score": 0.94,
    "usable": true,
    "characters": 734,
    "words": 142,
    "printable_ratio": 1.0,
    "letter_digit_ratio": 0.81,
    "replacement_characters": 0,
    "mojibake_markers": 0,
    "reasons": []
  }
}
```

The quality object is for routing and diagnostics. It does not compare output with human ground truth and must not be presented as recognition accuracy.

## Privacy and security

- Local adaptive extraction does not call LlamaParse.
- PDFs, JSONL output, validation artifacts, `.env` files, and IDE state are ignored by Git.
- Cloud use requires explicit engine selection and an environment-provided credential.
- Do not submit confidential samples in public issues.
- Revoke credentials that have ever been committed or shared; removing them from current source is insufficient.

See [SECURITY.md](SECURITY.md).

## Repository layout

```text
src/pade_ocr/       Installable application and library
tests/              Unit and integration tests
paper/              English manuscript and reproducible pilot analysis
.github/            CI workflow and contribution templates
main.py             Compatibility CLI launcher
LlamaParse.py       Compatibility cloud launcher (no embedded credential)
```

Industrial documents and generated output are intentionally excluded from version control. Use sanitized, redistributable fixtures for public tests.

## Development

```bash
python -m pip install -e ".[dev]"
ruff check .
pytest
python -m build
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md).

## Research manuscript

[`paper/article.tex`](paper/article.tex) proposes a broader uncertainty-aware framework and reports a descriptive audit. Proposed components and hypotheses are separated from implemented features and observed results.

## Current limitations

- The routing score detects obvious corruption and low coverage; it does not validate semantics, reading order, or tables.
- Tesseract and its language packs must be installed separately.
- LlamaParse is external and may change across service updates.
- The repository lacks a public ground-truth Persian industrial benchmark.
- A project license has not yet been selected; choose one before external redistribution or contributions.

## Roadmap

- Ground-truth CER/WER evaluation with document-level splits
- Reading-order and table-structure metrics
- Calibrated selective routing and risk--coverage evaluation
- Block/token provenance
- Sanitized public fixtures and release automation

