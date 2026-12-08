"""Semantic, geometry-independent calligraphy notation and execution planning."""

from .notation import (
    SUPPORTED_STYLES,
    compile_execution_plan,
    make_semantic_document,
    validate_semantic_document,
)

__all__ = [
    "SUPPORTED_STYLES",
    "compile_execution_plan",
    "make_semantic_document",
    "validate_semantic_document",
]
