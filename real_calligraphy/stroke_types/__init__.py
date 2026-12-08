"""Extensible stroke identity and script-realization vocabulary for CWSR."""

from .taxonomy import (
    STROKES,
    STYLES,
    STYLE_REALIZATION_DIMENSIONS,
    get_stroke,
    normalize_stroke_type,
    style_realization_template,
    validate_stroke_record,
)

__all__ = [
    "STROKES",
    "STYLES",
    "STYLE_REALIZATION_DIMENSIONS",
    "get_stroke",
    "normalize_stroke_type",
    "style_realization_template",
    "validate_stroke_record",
]
