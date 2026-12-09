"""Evidence-aware, knowledge-driven character generation orchestration.

This module connects source-backed semantic analysis, relational composition,
and qualitative brush execution. Reference geometry is intentionally absent
from the generation path; it is reserved for independent evaluation.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any, Callable, Iterable

from real_calligraphy.character.pipeline import (
    SUPPORTED_STYLES,
    analyze_character_evidence,
)
from real_calligraphy.character.structure import compile_character_structure
from real_calligraphy.execution import render_brush_svg, simulate_artistic_writing
from real_calligraphy.semantic import validate_semantic_document


def generate_character(
    character: str,
    style: str = "kaishu",
    *,
    tradition: str | None = None,
    seed: int = 42,
    variation: float = 1.0,
    knowledge_provider: Callable[[str, str], dict[str, Any] | None] | None = None,
    knowledge_records: dict[str, dict[str, Any]] | None = None,
    exemplar_profiles: Iterable[dict[str, Any]] | dict[str, Any] | None = None,
    render: bool = False,
    master_profile_id: str | None = None,
    master_profile_overrides: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Generate a semantic-to-brush execution result when evidence permits.

    Only a source-backed, script-matched semantic stroke sequence is executable.
    Official geometry and exemplar figures may be used elsewhere for evaluation,
    but are not accepted as substitutes for semantic stroke knowledge here.
    """
    if style not in SUPPORTED_STYLES:
        raise ValueError(f"style must be one of {SUPPORTED_STYLES}")

    resolution = analyze_character_evidence(
        character,
        style,
        tradition=tradition,
        knowledge_records=knowledge_records,
        exemplar_profiles=exemplar_profiles,
        knowledge_provider=knowledge_provider,
        geometry_provider=None,
    )
    base = {
        "generation_version": "knowledge-driven-generation-1.0",
        "character": character,
        "style": style,
        "tradition": tradition,
        "evidence_resolution": resolution,
        "generation_policy": {
            "semantic_knowledge_drives_generation": True,
            "traditional_brush_knowledge_drives_execution": True,
            "reference_geometry_used": False,
            "geometry_role": "independent_evaluation_only",
            "unverified_script_sequence_reused": False,
            "master_profile_id": master_profile_id,
            "master_profile_overrides": deepcopy(master_profile_overrides),
        },
    }

    if not resolution.get("simulation_ready"):
        return {
            **base,
            "generation_status": "blocked_insufficient_script_specific_semantic_evidence",
            "semantic_document": None,
            "structure_plan": None,
            "artistic_execution": None,
            "next_action": resolution.get("next_action"),
        }

    analysis = resolution.get("analysis") or {}
    document = deepcopy(analysis.get("semantic_document"))
    if not isinstance(document, dict):
        return {
            **base,
            "generation_status": "blocked_missing_semantic_document",
            "semantic_document": None,
            "structure_plan": None,
            "artistic_execution": None,
            "next_action": "repair_the_source_backed_knowledge_record",
        }

    validate_semantic_document(document)
    structure_plan = compile_character_structure(document)
    execution = simulate_artistic_writing(
        document, seed=seed, variation=variation
    )
    visual = (
        render_brush_svg(
            document, seed=seed, master_profile_id=master_profile_id,
            master_profile_overrides=master_profile_overrides,
        )
        if render else None
    )
    return {
        **base,
        "generation_status": "knowledge_driven_execution_simulated",
        "semantic_document": document,
        "structure_plan": structure_plan,
        "artistic_execution": execution,
        "visual_rendering": visual,
        "source_references": deepcopy(analysis.get("sources", [])),
        "evidence_status": analysis.get("evidence_status"),
        "rendering_status": (
            visual["visual_status"] if visual is not None
            else "brush_action_simulation_only_no_visual_glyph_rendered"
        ),
        "calibration_status": execution.get("calibration_status"),
    }
