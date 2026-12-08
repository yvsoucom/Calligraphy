"""Character knowledge, exemplar profiles, and evidence-first analysis."""
from .analyzer import analyze_character, list_known_characters
from .exemplar import build_exemplar_profile, build_exemplar_profiles
from .pipeline import (
    SUPPORTED_STYLES,
    analyze_character_batch,
    analyze_character_evidence,
)

__all__ = [
    "analyze_character",
    "list_known_characters",
    "build_exemplar_profile",
    "build_exemplar_profiles",
    "SUPPORTED_STYLES",
    "analyze_character_evidence",
    "analyze_character_batch",
]
