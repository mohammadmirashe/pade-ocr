from __future__ import annotations

import os
from pathlib import Path

from .models import ExtractionRecord
from .quality import assess_text


async def extract_with_llamaparse(input_path: Path) -> list[ExtractionRecord]:
    input_path = input_path.resolve()
    if not input_path.is_file():
        raise FileNotFoundError(f"Input file not found: {input_path}")
    api_key = os.getenv("LLAMA_CLOUD_API_KEY")
    if not api_key:
        raise RuntimeError("LLAMA_CLOUD_API_KEY is required for the llamaparse engine.")
    try:
        from llama_parse import LlamaParse
    except ImportError as exc:
        raise RuntimeError("Install cloud support with: pip install 'pade-ocr[cloud]'") from exc
    documents = await LlamaParse(api_key=api_key, result_type="markdown", verbose=False).aload_data(
        str(input_path)
    )
    return [
        ExtractionRecord(input_path.name, index, "llamaparse", doc.text, assess_text(doc.text))
        for index, doc in enumerate(documents, start=1)
    ]
