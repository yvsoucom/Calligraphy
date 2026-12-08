"""Semantic calligraphy notation that does not require coordinates or trajectories.

The notation records what is written and the intended calligraphic actions.
A rendering backend may later infer geometry internally from character structure,
script conventions, and an identified exemplar. This module deliberately does
not fabricate geometric coordinates or claim expert-authentic rendering.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

from real_calligraphy.knowledge import build_execution_guidance

SUPPORTED_STYLES = ("zhuanshu", "lishu", "kaishu", "xingshu", "caoshu")
ALLOWED_CONNECTIONS = ("disconnected", "implied", "visible")


def make_semantic_document(
    character: str,
    style: str,
    strokes: list[dict[str, Any]],
    *,
    tradition: str | None = None,
    structure: dict[str, Any] | None = None,
    composition: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a semantic document; stroke records contain no required geometry."""
    document = {
        "notation_version": "semantic-1.0",
        "representation": "semantic_calligraphy",
        "character": character,
        "style": style,
        "tradition": tradition,
        "structure": deepcopy(structure or {}),
        "composition": deepcopy(composition or {}),
        "strokes": deepcopy(strokes),
    }
    validate_semantic_document(document)
    return document


def validate_semantic_document(document: dict[str, Any]) -> None:
    """Validate semantic content without requiring grids, points, or trajectories."""
    if not isinstance(document, dict):
        raise TypeError("semantic document must be a dictionary")
    if not isinstance(document.get("character"), str) or not document["character"].strip():
        raise ValueError("character must be a non-empty string")
    if document.get("style") not in SUPPORTED_STYLES:
        raise ValueError(f"style must be one of {SUPPORTED_STYLES}")
    strokes = document.get("strokes")
    if not isinstance(strokes, list) or not strokes:
        raise ValueError("strokes must be a non-empty list of semantic stroke records")
    for index, stroke in enumerate(strokes):
        if not isinstance(stroke, dict):
            raise TypeError(f"stroke {index} must be a dictionary")
        if not isinstance(stroke.get("stroke_type"), str) or not stroke["stroke_type"].strip():
            raise ValueError(f"stroke {index} requires a semantic stroke_type")
        if "trajectory" in stroke or "points" in stroke or "coordinates" in stroke:
            raise ValueError(
                f"stroke {index} must remain semantic; geometry belongs to the execution backend"
            )
        connection = stroke.get("connection", "disconnected")
        if connection not in ALLOWED_CONNECTIONS:
            raise ValueError(
                f"stroke {index} connection must be one of {ALLOWED_CONNECTIONS}"
            )
        component_id = stroke.get("component_id")
        if component_id is not None and (
            not isinstance(component_id, str) or not component_id.strip()
        ):
            raise ValueError(f"stroke {index} component_id must be a non-empty string")
        brushwork = stroke.get("brushwork", {})
        if not isinstance(brushwork, dict):
            raise TypeError(f"stroke {index} brushwork must be a dictionary")


def compile_execution_plan(document: dict[str, Any]) -> dict[str, Any]:
    """Compile semantic notation into expert-informed action guidance, not geometry."""
    validate_semantic_document(document)
    style = document["style"]
    operations = []
    for index, stroke in enumerate(document["strokes"]):
        guidance = build_execution_guidance(
            style,
            stroke_type=stroke["stroke_type"],
            tradition=document.get("tradition"),
        )
        operations.append({
            "order": index + 1,
            "stroke_type": stroke["stroke_type"],
            "role": stroke.get("role", "unspecified"),
            "component_id": stroke.get("component_id"),
            "brushwork_intent": deepcopy(stroke.get("brushwork", {})),
            "connection": stroke.get("connection", "disconnected"),
            "expert_guidance": guidance,
            "geometry_status": "to_be_inferred_by_execution_backend",
        })
    return {
        "plan_version": "semantic-execution-1.0",
        "character": document["character"],
        "style": style,
        "tradition": document.get("tradition"),
        "structure": deepcopy(document.get("structure", {})),
        "composition": deepcopy(document.get("composition", {})),
        "operations": operations,
        "geometry_required_from_author": False,
        "rendering_status": "execution_plan_only",
        "validation_status": "knowledge_guided_not_exemplar_validated",
    }
