"""PADE: adaptive Persian-English document extraction."""

from .models import ExtractionRecord, TextQuality
from .quality import assess_text

__all__ = ["ExtractionRecord", "TextQuality", "assess_text"]
__version__ = "0.1.0"
