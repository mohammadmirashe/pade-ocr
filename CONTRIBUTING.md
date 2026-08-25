# Contributing

Thank you for helping improve PADE.

## Before you start

- Open an issue before a large architectural change.
- Never upload private documents, credentials, proprietary output, or unsanitized logs.
- Use synthetic or explicitly redistributable fixtures in tests.
- Keep empirical claims separate from hypotheses and heuristic scores.

## Development setup

```bash
python -m venv .venv
python -m pip install -e ".[dev]"
ruff check .
pytest
python -m build
```

Keep pull requests focused, add tests for behavior changes, update user-facing documentation, and describe privacy or schema implications. Use Conventional Commit-style subjects when practical.

New quality metrics must define reference data and limitations. Do not label a no-reference heuristic as accuracy, confidence, CER, or WER. Benchmarks should record dataset licenses, preprocessing, document-level splits, model versions, seeds, and uncertainty intervals.

