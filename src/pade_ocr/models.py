from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class TextQuality:
    """A transparent routing heuristic, not an OCR accuracy estimate."""

    score: float
    usable: bool
    characters: int
    words: int
    printable_ratio: float
    letter_digit_ratio: float
    replacement_characters: int
    mojibake_markers: int
    reasons: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["reasons"] = list(self.reasons)
        return value


@dataclass(frozen=True, slots=True)
class ExtractionRecord:
    source: str
    page: int
    method: str
    text: str
    quality: TextQuality

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "page": self.page,
            "method": self.method,
            "text": self.text,
            "quality": self.quality.to_dict(),
        }
