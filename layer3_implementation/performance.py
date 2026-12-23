"""Interpret symbolic CWSR rhythm/performance scores into timed Layer-3 events.

The score remains independent of geometry and hardware. Durations are expressed in
relative beats at Layer 2; this interpreter resolves them to seconds for a chosen
tempo and emits abstract brush-action instructions. It does not claim to reproduce
an undocumented historical performance.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

from copy import deepcopy

ACTIONS = {
    "enter", "press", "move", "accelerate", "decelerate",
    "turn", "pause", "lift", "connect", "finish",
}
DYNAMICS = {"very_light", "light", "medium", "heavy", "very_heavy"}
PACE = {"very_slow", "slow", "moderate", "quick", "very_quick"}
INK_STATES = {"wet", "moist", "dry", "flying_white"}
EXPRESSION = {"calm", "restrained", "lively", "vigorous", "solemn", "free"}

class PerformanceNotationError(ValueError):
    """Raised when a symbolic performance score is invalid."""

def compile_performance(score, *, tempo_bpm=60, seconds_per_beat=None):
    """Compile ordered symbolic events into a timed, hardware-neutral instance.

    score = {
      "scope": "stroke|character|line|page|whole_work",
      "events": [{"action":"press", "beats":0.5, "dynamics":"medium",
                  "pace":"moderate", "ink":"moist", "expression":"calm",
                  "symbol":"↓"}]
    }
    """
    if not isinstance(score, dict):
        raise PerformanceNotationError("score must be an object")
    scope = score.get("scope", "stroke")
    if scope not in {"stroke", "character", "line", "page", "whole_work"}:
        raise PerformanceNotationError(f"unsupported performance scope: {scope}")
    if seconds_per_beat is None:
        if not isinstance(tempo_bpm, (int, float)) or tempo_bpm <= 0:
            raise PerformanceNotationError("tempo_bpm must be positive")
        seconds_per_beat = 60.0 / float(tempo_bpm)
    if not isinstance(seconds_per_beat, (int, float)) or seconds_per_beat <= 0:
        raise PerformanceNotationError("seconds_per_beat must be positive")
    events = score.get("events")
    if not isinstance(events, list) or not events:
        raise PerformanceNotationError("events must be a non-empty list")

    compiled, cursor = [], 0.0
    for index, event in enumerate(events, start=1):
        if not isinstance(event, dict):
            raise PerformanceNotationError(f"event {index} must be an object")
        action = event.get("action")
        if action not in ACTIONS:
            raise PerformanceNotationError(f"event {index}: unsupported action {action}")
        beats = event.get("beats", 1.0)
        if not isinstance(beats, (int, float)) or beats <= 0:
            raise PerformanceNotationError(f"event {index}: beats must be positive")
        dynamics = event.get("dynamics")
        pace = event.get("pace")
        ink = event.get("ink")
        expression = event.get("expression")
        for value, allowed, label in (
            (dynamics, DYNAMICS, "dynamics"), (pace, PACE, "pace"),
            (ink, INK_STATES, "ink"), (expression, EXPRESSION, "expression")
        ):
            if value is not None and value not in allowed:
                raise PerformanceNotationError(f"event {index}: invalid {label} {value}")
        duration = float(beats) * float(seconds_per_beat)
        item = {
            "event_id": f"event-{index:03d}",
            "sequence": index,
            "action": action,
            "symbol": event.get("symbol"),
            "relative_beats": float(beats),
            "start_seconds": round(cursor, 4),
            "duration_seconds": round(duration, 4),
            "end_seconds": round(cursor + duration, 4),
            "dynamics_intention": dynamics,
            "pace_intention": pace,
            "ink_intention": ink,
            "expression_intention": expression,
            "notes": event.get("notes", "")
        }
        compiled.append(item)
        cursor += duration

    return {
        "machine_performance_version": "0.1.0",
        "scope": scope,
        "timing": {
            "tempo_bpm": round(60.0 / float(seconds_per_beat), 4),
            "seconds_per_beat": round(float(seconds_per_beat), 4),
            "total_duration_seconds": round(cursor, 4),
            "timing_status": "interpreted_from_relative_score"
        },
        "events": compiled,
        "provenance": deepcopy(score.get("source", {
            "kind": "symbolic_score",
            "validation": "unreviewed",
            "confidence": None
        })),
        "limitations": [
            "Dynamics and pace are semantic intentions, not calibrated physical values.",
            "Device-specific pressure, velocity and brush trajectories require a separate adapter.",
            "The same score may admit multiple valid human or machine interpretations."
        ]
    }
