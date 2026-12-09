# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

"""Knowledge-assisted Layer-3 interpretation and performer variation.

A Layer-2 score remains the source of composition and constraints. This module
fills only omitted performance details, marks every inference, and emits a
deterministic machine-level event timeline. It does not invent brush geometry.
"""
from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from pathlib import Path

from .knowledge import KnowledgeAdapter
from .performance import (
    ACTIONS, DYNAMICS, EXPRESSION, INK_STATES, PACE,
    PerformanceNotationError
)

SYMBOL_ACTIONS = {
    "↓": "press", "→": "connect", "↑": "lift", "↗": "accelerate",
    "↘": "decelerate", "·": "pause", "∥": "pause", "◇": "turn",
    "●": "press", "≈": "move"
}
def _load_profiles():
    path = Path(__file__).parent / "performers" / "profiles.json"
    with path.open(encoding="utf-8") as handle:
        document = json.load(handle)
    profiles = document.get("profiles", {})
    if not isinstance(profiles, dict) or not profiles:
        raise RuntimeError("performer profile file must contain a non-empty profiles object")
    return profiles


PROFILES = _load_profiles()


class ScoreInterpretationError(ValueError):
    """Raised when a symbolic score cannot be interpreted safely."""


def _digest(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _resolve_profile(profile):
    if isinstance(profile, str):
        if profile not in PROFILES:
            raise ScoreInterpretationError(f"unknown performer profile: {profile}")
        return {"profile_id": profile, **deepcopy(PROFILES[profile])}
    if not isinstance(profile, dict):
        raise ScoreInterpretationError("performer_profile must be a profile name or object")
    result = deepcopy(profile)
    result.setdefault("profile_id", "custom")
    result.setdefault("tempo_factor", 1.0)
    result.setdefault("dynamics_style", "balanced")
    result.setdefault("gesture_style", "measured")
    result.setdefault("ink_style", "even")
    if not isinstance(result["tempo_factor"], (int, float)) or result["tempo_factor"] <= 0:
        raise ScoreInterpretationError("performer tempo_factor must be positive")
    return result


def _profile_adjustment(field, base, profile):
    """Apply bounded semantic variation without overriding explicit score fields."""
    style = profile.get("dynamics_style")
    if field == "dynamics":
        if style == "restrained":
            return {"very_heavy": "heavy", "heavy": "medium", "medium": "light",
                    "light": "light", "very_light": "very_light"}.get(base, base)
        if style == "contrasting":
            return {"medium": "heavy", "light": "medium"}.get(base, base)
        if style == "light":
            return {"very_heavy": "heavy", "heavy": "medium"}.get(base, base)
    if field == "pace":
        if profile.get("gesture_style") == "lively":
            return {"slow": "moderate", "moderate": "quick"}.get(base, base)
        if profile.get("gesture_style") == "connected":
            return {"slow": "moderate"}.get(base, base)
        if profile.get("gesture_style") == "measured":
            return {"quick": "moderate", "very_quick": "quick"}.get(base, base)
    if field == "ink" and profile.get("ink_style") == "varied":
        return {"moist": "wet", "wet": "moist", "dry": "flying_white"}.get(base, base)
    return base


def interpret_score(score, *, performer_profile="restrained", knowledge_base=None,
                    tempo_bpm=60):
    """Interpret a human-readable score into one reproducible performance instance.

    Required score fields: script, hierarchy_level, content, events.
    Each event may specify action or a known symbol. Omitted semantic fields are
    inferred from the knowledge adapter and performer profile, with provenance.
    """
    if not isinstance(score, dict):
        raise ScoreInterpretationError("score must be an object")
    script = score.get("script")
    if script not in {"kaishu", "xingshu", "caoshu", "lishu", "zhuanshu"}:
        raise ScoreInterpretationError("score.script must be one of the five supported scripts")
    scope = score.get("hierarchy_level")
    if scope not in {"stroke", "character", "line", "page", "whole_work"}:
        raise ScoreInterpretationError("score.hierarchy_level must be a supported level")
    if "content" not in score:
        raise ScoreInterpretationError("score.content is required")
    events = score.get("events")
    if not isinstance(events, list) or not events:
        raise ScoreInterpretationError("score.events must be a non-empty list")
    if not isinstance(tempo_bpm, (int, float)) or tempo_bpm <= 0:
        raise ScoreInterpretationError("tempo_bpm must be positive")

    profile = _resolve_profile(performer_profile)
    adapter = knowledge_base if isinstance(knowledge_base, KnowledgeAdapter) else KnowledgeAdapter(knowledge_base)
    score_hash = _digest(score)
    score_id = score.get("score_id") or f"cwsr-{score_hash[:16]}"
    base_seconds_per_beat = 60.0 / float(tempo_bpm)
    effective_seconds_per_beat = base_seconds_per_beat / float(profile["tempo_factor"])

    resolved, inference_log = [], []
    cursor = 0.0
    for index, original in enumerate(events, start=1):
        if not isinstance(original, dict):
            raise ScoreInterpretationError(f"event {index} must be an object")
        event = deepcopy(original)
        action = event.get("action")
        if action is None and event.get("symbol") in SYMBOL_ACTIONS:
            action = SYMBOL_ACTIONS[event["symbol"]]
        if action not in ACTIONS:
            raise ScoreInterpretationError(f"event {index} needs a supported action or recognized symbol")
        rule = adapter.resolve_action(action, script)
        values = rule["values"]
        inferred_fields = {}
        for field in ("dynamics", "pace", "ink"):
            if event.get(field) is None:
                base = values.get(field)
                if base is not None:
                    inferred = _profile_adjustment(field, base, profile)
                    if inferred not in {"dynamics": DYNAMICS, "pace": PACE, "ink": INK_STATES}[field]:
                        raise ScoreInterpretationError(f"knowledge produced invalid {field}: {inferred}")
                    event[field] = inferred
                    inferred_fields[field] = {
                        "value": inferred,
                        "base_value": base,
                        "knowledge_status": rule["status"],
                        "confidence": rule["confidence"],
                        "sources": deepcopy(rule["sources"])
                    }
        if event.get("expression") is None:
            expression = {
                "restrained": "restrained", "contrasting": "lively",
                "light": "calm", "balanced": "calm"
            }.get(profile.get("dynamics_style"))
            if expression in EXPRESSION:
                event["expression"] = expression
                inferred_fields["expression"] = {
                    "value": expression, "knowledge_status": "performer_profile",
                    "confidence": 0.25, "sources": []
                }
        beats = event.get("beats", 1.0)
        if not isinstance(beats, (int, float)) or beats <= 0:
            raise ScoreInterpretationError(f"event {index}: beats must be positive")
        duration = float(beats) * effective_seconds_per_beat
        item = {
            "event_id": f"event-{index:03d}", "sequence": index,
            "action": action, "symbol": event.get("symbol"),
            "relative_beats": float(beats),
            "start_seconds": round(cursor, 4),
            "duration_seconds": round(duration, 4),
            "end_seconds": round(cursor + duration, 4),
            "dynamics_intention": event.get("dynamics"),
            "pace_intention": event.get("pace"),
            "ink_intention": event.get("ink"),
            "expression_intention": event.get("expression"),
            "gesture_style": profile.get("gesture_style"),
            "inferred_fields": inferred_fields,
            "inference_status": "inferred" if inferred_fields else "explicit_or_unresolved",
            "notes": event.get("notes", "")
        }
        resolved.append(item)
        if inferred_fields:
            inference_log.append({"event_id": item["event_id"], "fields": deepcopy(inferred_fields)})
        cursor += duration

    profile_for_hash = deepcopy(profile)
    performance_hash = _digest({
        "score_hash": score_hash, "profile": profile_for_hash,
        "knowledge_version": adapter.version, "tempo_bpm": tempo_bpm,
        "events": resolved
    })
    unresolved = [
        {"event_id": item["event_id"], "field": field}
        for item in resolved
        for field, value in (
            ("dynamics", item["dynamics_intention"]),
            ("pace", item["pace_intention"]),
            ("ink", item["ink_intention"]),
            ("expression", item["expression_intention"])
        ) if value is None
    ]

    return {
        "machine_performance_version": "0.2.0",
        "performance_id": f"performance-{performance_hash[:20]}",
        "score": {
            "score_id": score_id, "score_hash": score_hash,
            "notation_version": score.get("notation_version", "unspecified"),
            "script": script, "hierarchy_level": scope,
            "content": deepcopy(score["content"]),
            "constraints": deepcopy(score.get("constraints", {}))
        },
        "performer_profile": profile_for_hash,
        "timing": {
            "base_tempo_bpm": float(tempo_bpm),
            "tempo_factor": float(profile["tempo_factor"]),
            "effective_tempo_bpm": round(float(tempo_bpm) * float(profile["tempo_factor"]), 4),
            "total_duration_seconds": round(cursor, 4)
        },
        "events": resolved,
        "inference_log": inference_log,
        "unresolved_details": unresolved,
        "provenance": {
            "knowledge_version": adapter.version,
            "knowledge_sources": deepcopy(adapter._knowledge.get("sources", [])),
            "knowledge_status": adapter._knowledge.get("status", "unreviewed"),
            "score_origin": deepcopy(score.get("source", {})),
            "interpretation": "Layer-3 inference; not a historical performance record"
        },
        "reproducibility": {
            "deterministic": True, "score_hash": score_hash,
            "performer_profile_hash": _digest(profile_for_hash)
        },
        "limitations": [
            "The bundled knowledge is generic and provisional, not expert-validated script-specific knowledge.",
            "Unspecified details without a rule remain unresolved rather than being fabricated.",
            "This module creates semantic timing and action instructions, not brush geometry or physical device control.",
            "Performer profiles are illustrative computational styles, not historical calligrapher replicas."
        ]
    }


def generate_performance_variants(score, *, profiles=None, knowledge_base=None, tempo_bpm=60):
    """Generate multiple valid interpretations while retaining the same source score."""
    profiles = profiles or ("restrained", "expressive", "free_flowing")
    variants = [
        interpret_score(score, performer_profile=profile,
                        knowledge_base=knowledge_base, tempo_bpm=tempo_bpm)
        for profile in profiles
    ]
    source_ids = {item["score"]["score_id"] for item in variants}
    source_hashes = {item["score"]["score_hash"] for item in variants}
    if len(source_ids) != 1 or len(source_hashes) != 1:
        raise ScoreInterpretationError("performance variants must share one source score")
    return variants
