from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

from .models import ExtractionRecord
from .quality import assess_text

IMAGE_SUFFIXES = {".bmp", ".jpeg", ".jpg", ".png", ".tif", ".tiff", ".webp"}
LOCAL_ENGINES = {"adaptive", "native", "tesseract"}


class ExtractionError(RuntimeError):
    pass


def configure_tesseract(command: str | None) -> None:
    if not command:
        return
    executable = Path(command)
    if not executable.is_file():
        raise ExtractionError(f"Tesseract executable not found: {executable}")
    import pytesseract

    pytesseract.pytesseract.tesseract_cmd = str(executable)


def _ocr_image(image, *, language: str) -> str:
    import pytesseract

    try:
        return pytesseract.image_to_string(image, lang=language).strip()
    except pytesseract.TesseractNotFoundError as exc:
        raise ExtractionError(
            "Tesseract was not found. Install it or set TESSERACT_CMD/--tesseract-cmd."
        ) from exc
    except pytesseract.TesseractError as exc:
        raise ExtractionError(f"Tesseract failed: {exc}") from exc


def _ocr_pdf_page(page, *, language: str, dpi: int) -> str:
    import pymupdf
    from PIL import Image

    zoom = dpi / 72
    pixmap = page.get_pixmap(
        matrix=pymupdf.Matrix(zoom, zoom), colorspace=pymupdf.csRGB, alpha=False
    )
    image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
    return _ocr_image(image, language=language)


def extract_local(
    input_path: Path,
    *,
    engine: str = "adaptive",
    language: str = "fas+eng",
    dpi: int = 300,
    min_native_characters: int = 40,
    min_native_score: float = 0.72,
    tesseract_command: str | None = None,
) -> Iterator[ExtractionRecord]:
    input_path = input_path.resolve()
    if not input_path.is_file():
        raise FileNotFoundError(f"Input file not found: {input_path}")
    if engine not in LOCAL_ENGINES:
        raise ValueError(f"Unsupported local engine: {engine}")
    if dpi < 72 or dpi > 600:
        raise ValueError("DPI must be between 72 and 600.")

    configure_tesseract(tesseract_command or os.getenv("TESSERACT_CMD"))
    suffix = input_path.suffix.lower()
    if suffix == ".pdf":
        import pymupdf

        with pymupdf.open(input_path) as document:
            for page_number, page in enumerate(document, start=1):
                native_text = page.get_text(sort=True).strip()
                native_quality = assess_text(
                    native_text,
                    min_characters=min_native_characters,
                    min_score=min_native_score,
                )
                use_native = engine == "native" or (engine == "adaptive" and native_quality.usable)
                if use_native:
                    yield ExtractionRecord(
                        input_path.name, page_number, "native", native_text, native_quality
                    )
                else:
                    text = _ocr_pdf_page(page, language=language, dpi=dpi)
                    yield ExtractionRecord(
                        input_path.name, page_number, "tesseract", text, assess_text(text)
                    )
        return

    if suffix in IMAGE_SUFFIXES:
        if engine == "native":
            raise ValueError("The native engine cannot extract text from raster images.")
        from PIL import Image

        with Image.open(input_path) as image:
            text = _ocr_image(image, language=language)
        yield ExtractionRecord(input_path.name, 1, "tesseract", text, assess_text(text))
        return
    raise ValueError(f"Unsupported input format: {suffix or '<none>'}")
