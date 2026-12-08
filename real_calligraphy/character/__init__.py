"""Character knowledge, exemplar profiles, and evidence-first analysis."""
from .analyzer import analyze_character, list_known_characters
from .exemplar import build_exemplar_profile, build_exemplar_profiles
from .structure import compile_character_structure
from .cns11643 import (
    import_cns11643_archives,
    load_cns11643_dataset,
    make_cns11643_knowledge_provider,
)
from .moe_stroke import (
    character_page_url,
    extract_inline_stroke_xml,
    fetch_moe_character_strokes,
    make_moe_geometry_provider,
    parse_moe_stroke_xml,
)
from .stroke_classifier import classify_moe_stroke_geometry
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
    "compile_character_structure",
    "SUPPORTED_STYLES",
    "analyze_character_evidence",
    "analyze_character_batch",
    "import_cns11643_archives",
    "load_cns11643_dataset",
    "make_cns11643_knowledge_provider",
    "character_page_url",
    "extract_inline_stroke_xml",
    "fetch_moe_character_strokes",
    "make_moe_geometry_provider",
    "parse_moe_stroke_xml",
    "classify_moe_stroke_geometry",
]
