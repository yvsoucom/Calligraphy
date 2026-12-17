# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

"""Bridge CWSR Layer-2 stroke plans to a separate Layer-3 simulation instance.

Geometry is supplied by an explicit provider. This prevents a stroke-family
label from being mistaken for sufficient evidence to invent character-specific
stroke placement. A provider may return traced, knowledge-derived, or
procedural geometry, but must label its provenance.
"""
from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from xml.etree.ElementTree import Element, SubElement, tostring

from layer3_implementation.real_calligraphy.stroke_physics import StrokePhysics
from layer3_implementation.real_calligraphy.svg_renderer import SVGRenderer


class CWSRSimulationError(ValueError):
    """Invalid score, geometry, or simulation parameters."""


def _digest(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _validate_points(points, canvas_size):
    if not isinstance(points, list) or len(points) < 2:
        raise CWSRSimulationError("geometry provider must return at least two control points")
    normalized = []
    for point in points:
        if not isinstance(point, (list, tuple)) or len(point) != 2:
            raise CWSRSimulationError("each geometry point must be an [x,y] pair")
        x, y = point
        if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
            raise CWSRSimulationError("geometry coordinates must be numeric")
        if not 0.0 <= float(x) <= 1.0 or not 0.0 <= float(y) <= 1.0:
            raise CWSRSimulationError("geometry provider coordinates must be normalized to [0,1]")
        normalized.append((float(x) * canvas_size, float(y) * canvas_size))
    return normalized


def procedural_seed_geometry(character, stroke_event, stroke_index, stroke_count):
    """Return a deliberately crude, clearly labelled seed path for RSL exploration.

    This is not a reconstruction of the character. It spreads primary stroke
    families across a normalized character cell so the backend can be exercised.
    The reference comparator must drive later placement refinement; the output
    remains procedural until replaced by source-observed geometry.
    """
    family = stroke_event.get("stroke_family")
    fraction = (stroke_index - 1) / max(stroke_count - 1, 1)
    if family == "heng":
        y = 0.25 + 0.5 * fraction
        points = [[0.15, y], [0.85, y]]
    elif family == "shu":
        x = 0.25 + 0.5 * fraction
        points = [[x, 0.15], [x, 0.85]]
    elif family == "pie":
        shift = 0.18 * (fraction - 0.5)
        points = [[0.72 + shift, 0.16], [0.5 + shift, 0.48], [0.24 + shift, 0.84]]
    elif family == "na":
        shift = 0.12 * (fraction - 0.5)
        points = [[0.28 + shift, 0.28], [0.52 + shift, 0.56], [0.82 + shift, 0.82]]
    elif family == "dian":
        shift = 0.25 * (fraction - 0.5)
        points = [[0.42 + shift, 0.24], [0.55 + shift, 0.43]]
    elif family == "zhe":
        shift = 0.2 * (fraction - 0.5)
        points = [[0.22 + shift, 0.22], [0.76 + shift, 0.22], [0.76 + shift, 0.78]]
    elif family == "ti":
        shift = 0.15 * (fraction - 0.5)
        points = [[0.2 + shift, 0.78], [0.78 + shift, 0.25]]
    else:
        return None
    return {
        "points": points,
        "provenance": "procedural_generated",
        "confidence": 0.05,
        "source_refs": [],
        "note": "Generic family seed only; not character-specific or source-traced geometry.",
    }


def simulate_cwsr_score(
    score,
    *,
    geometry_provider,
    performer_profile=None,
    canvas_size=256,
    stroke_width=5.0,
    pressure_curve=None,
    wetness=0.8,
    feibai=0.05,
    motion="controlled",
):
    """Create a detailed Layer-3 instance and per-character SVG simulations.

    geometry_provider(character, stroke_event, stroke_index, stroke_count)
    returns a dictionary with:
      points: normalized control points,
      provenance: one of source_observed, knowledge_derived,
                   profile_selected, procedural_generated,
      confidence: optional number in [0,1],
      source_refs: optional list of source identifiers.

    The provider must not claim source_observed unless the geometry was actually
    traced from the cited reference. A missing geometry result is recorded as
    unresolved and is not silently replaced by a guessed path.
    """
    if not isinstance(score, dict) or not isinstance(score.get("systems"), list):
        raise CWSRSimulationError("score must contain a systems array")
    if not callable(geometry_provider):
        raise CWSRSimulationError("an explicit geometry_provider is required")
    if not isinstance(canvas_size, int) or canvas_size < 32:
        raise CWSRSimulationError("canvas_size must be an integer >= 32")

    physics = StrokePhysics()
    ink_renderer = SVGRenderer()
    score_hash = _digest(score)
    detailed_characters = []
    svg_by_character = {}

    for system in score["systems"]:
        for character in system.get("characters", []):
            glyph = character.get("glyph")
            plan = character.get("stroke_plan", {})
            stroke_events = plan.get("stroke_events", [])
            if not isinstance(stroke_events, list):
                raise CWSRSimulationError(f"{glyph!r}: stroke_plan.stroke_events must be a list")

            root = Element("svg", {
                "xmlns": "http://www.w3.org/2000/svg",
                "width": str(canvas_size),
                "height": str(canvas_size),
                "viewBox": f"0 0 {canvas_size} {canvas_size}",
                "data-glyph": str(glyph or ""),
                "data-score-hash": score_hash,
            })
            SubElement(root, "rect", {
                "x": "0", "y": "0", "width": str(canvas_size),
                "height": str(canvas_size), "fill": "white"
            })
            group = SubElement(root, "g", {"data-character-id": str(character.get("event_id", ""))})
            detailed_events = []

            for index, source_event in enumerate(stroke_events, start=1):
                source_event = deepcopy(source_event)
                geometry = geometry_provider(character, source_event, index, len(stroke_events))
                if geometry is None:
                    detailed_events.append({
                        "stroke_id": source_event.get("stroke_id"),
                        "sequence_index": source_event.get("sequence_index", index),
                        "stroke_family": source_event.get("stroke_family"),
                        "execution_status": "unresolved_geometry",
                        "source_event": source_event,
                    })
                    continue
                if not isinstance(geometry, dict):
                    raise CWSRSimulationError("geometry_provider must return an object or None")
                provenance = geometry.get("provenance", "unresolved")
                allowed_provenance = {
                    "source_observed", "knowledge_derived", "profile_selected",
                    "procedural_generated", "unresolved"
                }
                if provenance not in allowed_provenance:
                    raise CWSRSimulationError(f"unsupported geometry provenance: {provenance}")
                confidence = geometry.get("confidence")
                if confidence is not None and (
                    not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1
                ):
                    raise CWSRSimulationError("geometry confidence must be in [0,1]")

                points = _validate_points(geometry.get("points"), canvas_size)
                params = {
                    "stroke_width": float(stroke_width),
                    "pressure_curve": deepcopy(pressure_curve or {
                        "start": 0.8, "peak": 1.15, "end": 0.65
                    }),
                    "wetness": float(wetness),
                    "feibai": float(feibai),
                    "gesture": "press-lift",
                    "motion": motion,
                    "emphasis": "central",
                }
                samples = physics.simulate_gesture_v2(
                    size=float(canvas_size),
                    stroke_width=params["stroke_width"],
                    pressure_curve=params["pressure_curve"],
                    wetness=params["wetness"],
                    feibai=params["feibai"],
                    gesture=params["gesture"],
                    motion=params["motion"],
                    emphasis=params["emphasis"],
                    points=points,
                    num_points=24,
                )
                ink_params = {
                    "width_start": stroke_width,
                    "width_peak": stroke_width * 1.2,
                    "width_end": stroke_width * 0.8,
                    "pressure_start": params["pressure_curve"]["start"],
                    "pressure_peak": params["pressure_curve"]["peak"],
                    "pressure_end": params["pressure_curve"]["end"],
                }
                stroke_group = SubElement(group, "g", {
                    "data-stroke-id": str(source_event.get("stroke_id", "")),
                    "data-sequence-index": str(source_event.get("sequence_index", index)),
                    "data-geometry-provenance": provenance,
                })
                ink_renderer.render_ink(stroke_group, samples, params=ink_params)
                detailed_events.append({
                    "stroke_id": source_event.get("stroke_id"),
                    "sequence_index": source_event.get("sequence_index", index),
                    "stroke_family": source_event.get("stroke_family"),
                    "stroke_variant": source_event.get("stroke_variant"),
                    "execution_status": "simulated",
                    "geometry": {
                        "coordinate_space": "normalized_character_grid",
                        "points": [[round(x / canvas_size, 6), round(y / canvas_size, 6)] for x, y in points],
                        "provenance": provenance,
                        "confidence": confidence,
                        "source_refs": deepcopy(geometry.get("source_refs", [])),
                    },
                    "brush_parameters": params,
                    "sample_count": len(samples),
                    "source_event": source_event,
                })

            character_id = character.get("event_id") or f"char-{len(detailed_characters)+1:03d}"
            svg_by_character[character_id] = tostring(root, encoding="unicode")
            detailed_characters.append({
                "character_id": character_id,
                "glyph": glyph,
                "script": score.get("script", {}).get("id"),
                "source_stroke_plan_status": plan.get("status"),
                "expected_stroke_count": plan.get("stroke_count_expected"),
                "source_score_stroke_count": len(stroke_events),
                "simulated_stroke_count": sum(
                    item["execution_status"] == "simulated" for item in detailed_events
                ),
                "events": detailed_events,
            })

    detailed = {
        "implementation_instance_version": "0.1.0",
        "instance_id": f"cwsr-implementation-{score_hash[:16]}",
        "source_score": {
            "score_id": score.get("score_id"),
            "score_version": score.get("score_version"),
            "schema_version": score.get("schema_version"),
            "sha256": score_hash,
        },
        "backend": {
            "stroke_physics": "StrokePhysics.simulate_gesture_v2",
            "ink_renderer": "SVGRenderer.render_ink",
            "performer_profile": deepcopy(performer_profile or {"profile_id": "explicit-parameters"}),
            "parameters": {
                "canvas_size": canvas_size,
                "stroke_width": stroke_width,
                "pressure_curve": deepcopy(pressure_curve or {"start": 0.8, "peak": 1.15, "end": 0.65}),
                "wetness": wetness,
                "feibai": feibai,
                "motion": motion,
            },
        },
        "characters": detailed_characters,
        "simulation_artifacts": {
            "format": "svg",
            "character_ids": list(svg_by_character),
            "svg_by_character": svg_by_character,
        },
        "provenance_policy": {
            "source_score_is_immutable": True,
            "procedural_geometry_is_not_historical_evidence": True,
            "unknown_geometry_is_left_unresolved": True,
        },
    }
    return detailed
