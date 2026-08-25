from pade_ocr.quality import assess_text


def test_empty_text_is_not_usable() -> None:
    quality = assess_text("")
    assert not quality.usable
    assert quality.score == 0
    assert "insufficient_text" in quality.reasons


def test_clean_mixed_language_text_is_usable() -> None:
    text = "این یک متن فنی فارسی برای واحد HDPE و بررسی pressure در خط تولید است. " * 3
    quality = assess_text(text)
    assert quality.usable
    assert quality.score >= 0.72
    assert quality.replacement_characters == 0


def test_mojibake_is_reported() -> None:
    quality = assess_text("Ø§Ù† متن خراب و غیرقابل اعتماد است " * 5)
    assert quality.mojibake_markers > 0
    assert "possible_mojibake" in quality.reasons


def test_score_is_explicitly_bounded() -> None:
    assert 0 <= assess_text("A" * 10_000).score <= 1
