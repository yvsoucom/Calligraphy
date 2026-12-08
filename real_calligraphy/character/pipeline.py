"""Evidence-first character analysis with figure-analysis fallback.

Resolution order:
1. Exact character + script knowledge record (documented stroke sequence).
2. Matching, already analysed exemplar profile (visual evidence only).
3. Explicit insufficient-evidence result.

The fallback never invents stroke identities or stroke order from SVG contours.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any, Callable, Iterable

from .analyzer import CHARACTER_KNOWLEDGE, analyze_character
from .exemplar import _STYLE_ALIASES

SUPPORTED_STYLES = ("kaishu", "xingshu", "caoshu", "lishu", "zhuanshu")


def _validate_character(character: str) -> None:
    if not isinstance(character, str) or len(character) != 1:
        raise ValueError("character must be exactly one Unicode code point")


def _profile_character(profile: dict[str, Any]) -> str | None:
    return profile.get("character")


def _profile_style(profile: dict[str, Any]) -> str | None:
    style = profile.get("script") or (profile.get("source_metadata") or {}).get("style")
    return _STYLE_ALIASES.get(style, style)


def analyze_character_evidence(
    character: str,
    style: str,
    *,
    tradition: str | None = None,
    knowledge_records: dict[str, dict[str, Any]] | None = None,
    exemplar_profiles: Iterable[dict[str, Any]] | dict[str, Any] | None = None,
    knowledge_provider: Callable[[str, str], dict[str, Any] | None] | None = None,
    geometry_provider: Callable[[str, str], dict[str, Any] | None] | None = None,
) -> dict[str, Any]:
    """Resolve character evidence, preferring documented knowledge to figures.

    A documented record is executable semantic knowledge. An exemplar profile
    is only visual evidence: it cannot supply a stroke sequence unless a
    separately reviewed annotation explicitly provides one.
    """
    _validate_character(character)
    if style not in SUPPORTED_STYLES:
        raise ValueError(f"style must be one of {SUPPORTED_STYLES}")

    records = CHARACTER_KNOWLEDGE if knowledge_records is None else knowledge_records
    record = records.get(character)
    if record is not None:
        record_styles = record.get("styles")
        if record_styles is None:
            record_style = record.get("style", "kaishu")
            record_styles = {record_style: record}
        selected = record_styles.get(style) if isinstance(record_styles, dict) else None
        if selected is not None:
            result = analyze_character(character, style, tradition=tradition) if records is CHARACTER_KNOWLEDGE else None
            if result is None:
                # External records use the same documented schema but are not
                # silently injected into the built-in analyzer's global table.
                from real_calligraphy.semantic import make_semantic_document
                sequence = selected.get("stroke_sequence", [])
                sources = selected.get("sources", [])
                if not sequence or not sources:
                    result = None
                else:
                    strokes = []
                    for item in sequence:
                        stroke = {
                            "stroke_type": item[0],
                            "role": item[1],
                            "semantic_label": item[2],
                            "connection": "disconnected",
                        }
                        if len(item) > 3:
                            stroke["component_id"] = item[3]
                        strokes.append(stroke)
                    document = make_semantic_document(
                        character, style, strokes, tradition=tradition,
                        structure=selected.get("structure", {}),
                        composition={"layout_policy": "infer_from_character_structure_and_exemplar",
                                     "author_geometry_required": False},
                    )
                    result = {
                        "analysis_version": "character-analysis-1.1",
                        "character": character,
                        "unicode": selected.get("unicode"),
                        "stroke_count": selected.get("stroke_count", len(strokes)),
                        "style": style,
                        "tradition": tradition,
                        "semantic_document": document,
                        "sources": deepcopy(selected.get("sources", [])),
                        "evidence_status": selected.get("evidence_status", "documented_record_requires_review"),
                        "geometry_supplied_by_author": False,
                        "rendering_status": "semantic_analysis_ready_for_execution",
                    }
            if result is not None:
                return {
                    "resolution_version": "character-evidence-resolution-1.0",
                    "resolution": "documented_character_knowledge",
                    "evidence_level": "A_or_B_source_documented",
                    "character": character,
                    "style": style,
                    "analysis": result,
                    "exemplar_profile": None,
                    "stroke_sequence_inferred": False,
                    "simulation_ready": True,
                    "next_action": "run_semantic_brush_simulation",
                }

    # Optional web/catalog adapter is consulted before any figure fallback.
    # The adapter must return a source-backed record; an unsourced guess is rejected.
    if knowledge_provider is not None:
        supplied = knowledge_provider(character, style)
        if isinstance(supplied, dict):
            supplied_styles = supplied.get("styles")
            selected = supplied_styles.get(style) if isinstance(supplied_styles, dict) else supplied
            if isinstance(selected, dict):
                sequence = selected.get("stroke_sequence", [])
                sources = selected.get("sources", [])
                if sequence and sources:
                    from real_calligraphy.semantic import make_semantic_document
                    strokes = []
                    for item in sequence:
                        stroke = {
                            "stroke_type": item[0],
                            "role": item[1],
                            "semantic_label": item[2],
                            "connection": "disconnected",
                        }
                        if len(item) > 3:
                            stroke["component_id"] = item[3]
                        strokes.append(stroke)
                    document = make_semantic_document(
                        character, style, strokes, tradition=tradition,
                        structure=selected.get("structure", {}),
                        composition={"layout_policy": "infer_from_character_structure_and_exemplar",
                                     "author_geometry_required": False},
                    )
                    analysis = {
                        "analysis_version": "character-analysis-1.1",
                        "character": character,
                        "unicode": selected.get("unicode", supplied.get("unicode")),
                        "stroke_count": selected.get("stroke_count", len(strokes)),
                        "style": style,
                        "tradition": tradition,
                        "semantic_document": document,
                        "sources": deepcopy(sources),
                        "evidence_status": selected.get("evidence_status", "source_backed_web_record_requires_review"),
                        "stroke_type_resolution": selected.get("stroke_type_resolution", "source_recorded_not_classified"),
                        "geometry_supplied_by_author": False,
                        "rendering_status": "semantic_analysis_ready_for_execution",
                    }
                    return {
                        "resolution_version": "character-evidence-resolution-1.0",
                        "resolution": "web_knowledge_provider",
                        "evidence_level": "A_or_B_source_documented",
                        "character": character,
                        "style": style,
                        "analysis": analysis,
                        "exemplar_profile": None,
                        "stroke_sequence_inferred": False,
                        "simulation_ready": True,
                        "next_action": "run_semantic_brush_simulation",
                    }

    # Official source geometry is the next evidence tier. It contains ordered
    # stroke outlines/tracks but not necessarily semantic stroke-type labels.
    if geometry_provider is not None:
        geometry = geometry_provider(character, style)
        if geometry is not None:
            if geometry.get("character") != character or not geometry.get("strokes"):
                raise ValueError("geometry provider returned mismatched or empty character data")
            return {
                "resolution_version": "character-evidence-resolution-1.0",
                "resolution": "official_geometry_reference",
                "evidence_level": "official_source_ordered_geometry",
                "character": character,
                "style": style,
                "analysis": None,
                "reference_geometry": deepcopy(geometry),
                "stroke_order_available": True,
                "stroke_type_inferred": False,
                "simulation_ready": False,
                "next_action": (
                    "map ordered source strokes to the script taxonomy; preserve "
                    "source geometry and do not infer historical pressure"
                ),
            }

    profiles: list[dict[str, Any]]
    if exemplar_profiles is None:
        profiles = []
    elif isinstance(exemplar_profiles, dict):
        profiles = exemplar_profiles.get("profiles", [])
    else:
        profiles = list(exemplar_profiles)

    matches = [
        profile for profile in profiles
        if _profile_character(profile) == character and _profile_style(profile) == style
    ]
    if matches:
        return {
            "resolution_version": "character-evidence-resolution-1.0",
            "resolution": "reference_figure_fallback",
            "evidence_level": "C_or_D_visual_inference_only",
            "character": character,
            "style": style,
            "analysis": None,
            "exemplar_profile": deepcopy(matches[0]),
            "alternative_exemplar_count": len(matches) - 1,
            "stroke_sequence_inferred": False,
            "simulation_ready": False,
            "next_action": (
                "annotate_semantic_strokes_against_exemplar; do not infer stroke order "
                "from SVG path order"
            ),
        }

    return {
        "resolution_version": "character-evidence-resolution-1.0",
        "resolution": "insufficient_evidence",
        "evidence_level": "unresolved",
        "character": character,
        "style": style,
        "analysis": None,
        "exemplar_profile": None,
        "stroke_sequence_inferred": False,
        "simulation_ready": False,
        "next_action": "retrieve authoritative character knowledge, then analyse a named reference figure",
    }


def analyze_character_batch(
    characters: Iterable[str],
    styles: Iterable[str] = SUPPORTED_STYLES,
    *,
    exemplar_profiles: Iterable[dict[str, Any]] | dict[str, Any] | None = None,
    knowledge_provider: Callable[[str, str], dict[str, Any] | None] | None = None,
    geometry_provider: Callable[[str, str], dict[str, Any] | None] | None = None,
) -> dict[str, Any]:
    """Resolve a character collection across selected scripts without guessing."""
    requested_styles = tuple(styles)
    if not requested_styles or any(style not in SUPPORTED_STYLES for style in requested_styles):
        raise ValueError(f"styles must be selected from {SUPPORTED_STYLES}")
    results = []
    for character in characters:
        for style in requested_styles:
            results.append(analyze_character_evidence(
                character, style, exemplar_profiles=exemplar_profiles,
                knowledge_provider=knowledge_provider,
                geometry_provider=geometry_provider,
            ))
    return {
        "batch_version": "character-evidence-batch-1.0",
        "character_count": len({item["character"] for item in results}),
        "requested_styles": list(requested_styles),
        "result_count": len(results),
        "results": results,
        "simulation_ready_count": sum(item["simulation_ready"] for item in results),
        "unresolved_count": sum(item["resolution"] == "insufficient_evidence" for item in results),
        "policy": "documented_knowledge_first_visual_reference_fallback_no_unverified_sequence",
    }
