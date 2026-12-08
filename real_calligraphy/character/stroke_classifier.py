"""Provisional semantic stroke classification from ordered source track geometry.

This classifier is a figure-analysis fallback. It reports measurable geometric
features and provisional hypotheses; it is not a replacement for authoritative
stroke labels or expert review.
"""
from __future__ import annotations

from copy import deepcopy
from math import atan2, degrees, hypot
from statistics import median
from typing import Any, Iterable


def _track_metrics(track: list[dict[str, float]]) -> dict[str, float]:
    if len(track) < 2:
        return {
            "path_length": 0.0, "chord_length": 0.0, "straightness": 0.0,
            "dx": 0.0, "dy": 0.0, "width": 0.0, "height": 0.0,
            "cumulative_turn_degrees": 0.0, "max_turn_degrees": 0.0,
            "direction_degrees": 0.0,
        }
    segments = []
    path_length = 0.0
    for first, second in zip(track, track[1:]):
        dx = second["x"] - first["x"]
        dy = second["y"] - first["y"]
        length = hypot(dx, dy)
        path_length += length
        if length:
            segments.append(atan2(dy, dx))
    dx = track[-1]["x"] - track[0]["x"]
    dy = track[-1]["y"] - track[0]["y"]
    chord = hypot(dx, dy)
    turns = []
    for first, second in zip(segments, segments[1:]):
        delta = (degrees(second - first) + 180.0) % 360.0 - 180.0
        turns.append(abs(delta))
    xs = [point["x"] for point in track]
    ys = [point["y"] for point in track]
    return {
        "path_length": path_length,
        "chord_length": chord,
        "straightness": chord / path_length if path_length else 0.0,
        "dx": dx,
        "dy": dy,
        "width": max(xs) - min(xs),
        "height": max(ys) - min(ys),
        "cumulative_turn_degrees": sum(turns),
        "max_turn_degrees": max(turns, default=0.0),
        "direction_degrees": degrees(atan2(dy, dx)) if chord else 0.0,
    }


def _hypothesis(metrics: dict[str, float], relative_length: float) -> tuple[str | None, float, str]:
    dx, dy = metrics["dx"], metrics["dy"]
    straightness = metrics["straightness"]
    turn = metrics["max_turn_degrees"]
    cumulative = metrics["cumulative_turn_degrees"]

    if metrics["path_length"] == 0:
        return None, 0.0, "insufficient_track_geometry"
    if turn >= 55.0 or cumulative >= 75.0:
        confidence = min(0.90, 0.55 + max(turn, cumulative / 2.0) / 500.0)
        return "折", confidence, "multi_direction_turn_detected"
    if relative_length <= 0.28 and straightness >= 0.45:
        return "点", 0.62, "short_relative_stroke_hypothesis"
    if abs(dy) <= 0.22 * abs(dx) and straightness >= 0.82:
        return "横", 0.88, "predominantly_horizontal_track"
    if abs(dx) <= 0.22 * abs(dy) and straightness >= 0.82:
        return "竖", 0.88, "predominantly_vertical_track"
    if dx < 0 and dy > 0 and straightness >= 0.72:
        return "撇", 0.82, "upper_right_to_lower_left_track"
    if dx > 0 and dy > 0 and straightness >= 0.72:
        return "捺", 0.82, "upper_left_to_lower_right_track"
    if dy < 0 and straightness >= 0.72:
        return "提", 0.72, "upward_track_hypothesis"
    return None, 0.0, "geometry_does_not_support_confident_basic_class"


def classify_moe_stroke_geometry(character_geometry: dict[str, Any]) -> dict[str, Any]:
    """Attach provisional stroke-type hypotheses to one MOE character record."""
    if not isinstance(character_geometry, dict) or not character_geometry.get("strokes"):
        raise ValueError("character geometry must contain a non-empty strokes list")
    result = deepcopy(character_geometry)
    stroke_metrics = []
    for stroke in result["strokes"]:
        track = stroke.get("track", [])
        stroke_metrics.append(_track_metrics(track))
    positive_lengths = [item["path_length"] for item in stroke_metrics if item["path_length"] > 0]
    reference_length = median(positive_lengths) if positive_lengths else 0.0

    for stroke, metrics in zip(result["strokes"], stroke_metrics):
        relative = metrics["path_length"] / reference_length if reference_length else 0.0
        stroke_type, confidence, reason = _hypothesis(metrics, relative)
        stroke["stroke_type"] = stroke_type
        stroke["stroke_type_confidence"] = round(confidence, 3)
        stroke["stroke_type_status"] = "provisional_geometry_hypothesis"
        stroke["classification_reason"] = reason
        stroke["geometry_features"] = {
            key: round(value, 4) for key, value in metrics.items()
        }
        stroke["relative_length_to_character_median"] = round(relative, 4)

    result["stroke_type_status"] = "provisional_geometry_hypotheses_require_expert_review"
    result["stroke_type_source"] = "derived_from_official_MOE_track_geometry"
    result["stroke_type_classifier"] = "track-shape-heuristic-1.0"
    result["simulation_ready"] = False
    result["validation_boundary"] = (
        "Geometric hypotheses are not authoritative stroke labels; review against "
        "the named character and script tradition before semantic simulation."
    )
    return result
