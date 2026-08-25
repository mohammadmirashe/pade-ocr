from __future__ import annotations

import math
import unicodedata

from .models import TextQuality

MOJIBAKE_MARKERS = ("Ã", "Â", "Ø", "Ù", "�")


def assess_text(text: str, *, min_characters: int = 40, min_score: float = 0.72) -> TextQuality:
    """Estimate routing suitability; this is not OCR accuracy or confidence."""
    compact = [char for char in text if not char.isspace()]
    characters = len(compact)
    words = len(text.split())
    printable = sum(char.isprintable() for char in compact)
    letter_digit = sum(unicodedata.category(char)[0] in {"L", "N"} for char in compact)
    replacements = text.count("\ufffd")
    mojibake = sum(text.count(marker) for marker in MOJIBAKE_MARKERS)
    printable_ratio = printable / characters if characters else 0.0
    letter_digit_ratio = letter_digit / characters if characters else 0.0
    coverage = min(1.0, math.log1p(characters) / math.log1p(max(min_characters, 1)))
    penalty = min(1.0, replacements * 0.25 + (mojibake / max(characters, 1)) * 8)
    score = round(
        max(
            0.0,
            min(
                1.0, 0.35 * printable_ratio + 0.35 * letter_digit_ratio + 0.30 * coverage - penalty
            ),
        ),
        4,
    )
    reasons: list[str] = []
    if characters < min_characters:
        reasons.append("insufficient_text")
    if replacements:
        reasons.append("unicode_replacement_character")
    if mojibake:
        reasons.append("possible_mojibake")
    if printable_ratio < 0.95:
        reasons.append("low_printable_ratio")
    if letter_digit_ratio < 0.55:
        reasons.append("low_letter_digit_ratio")
    return TextQuality(
        score=score,
        usable=characters >= min_characters and score >= min_score and replacements == 0,
        characters=characters,
        words=words,
        printable_ratio=round(printable_ratio, 4),
        letter_digit_ratio=round(letter_digit_ratio, 4),
        replacement_characters=replacements,
        mojibake_markers=mojibake,
        reasons=tuple(reasons),
    )
