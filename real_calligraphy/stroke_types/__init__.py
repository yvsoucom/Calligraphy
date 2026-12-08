"""Extensible stroke identity and script-realization vocabulary for CWSR."""
from .taxonomy import STROKES, STYLES, get_stroke, normalize_stroke_type, validate_stroke_record

__all__ = ["STROKES", "STYLES", "get_stroke", "normalize_stroke_type", "validate_stroke_record"]
