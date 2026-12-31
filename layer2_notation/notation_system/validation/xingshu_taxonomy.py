# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Structural validation for the provisional Xingshu/Lanting Xu catalogues."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
TAXONOMY = ROOT / "layer2_notation/notation_system/taxonomy/supporting/script_catalogues/xingshu"
STROKES = TAXONOMY / "xingshu_stroke_realization_registry_v1.0.json"
COMPONENTS = ROOT / "layer2_notation/notation_system/taxonomy/character/work/script_catalogues/xingshu/xingshu_component_registry_v1.0.json"
CHARACTERS = TAXONOMY / "xingshu_lanting_character_studies_v1.0.json"

def _load(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)

def validate() -> dict[str, Any]:
    errors: list[str] = []
    strokes, components, characters = map(_load, (STROKES, COMPONENTS, CHARACTERS))
    if strokes.get("script") != "xingshu": errors.append("stroke registry script mismatch")
    if components.get("script") != "xingshu": errors.append("component registry script mismatch")
    if characters.get("script") != "xingshu": errors.append("character dataset script mismatch")
    for label, items in (("stroke", strokes.get("realizations", [])), ("component", components.get("components", [])), ("character", characters.get("characters", []))):
        ids = [item.get("id") if label != "character" else item.get("record_id") for item in items]
        if any(not isinstance(value, str) or not value for value in ids): errors.append(f"{label}: missing identifier")
        if len(ids) != len(set(ids)): errors.append(f"{label}: duplicate identifiers")
    for index, item in enumerate(strokes.get("realizations", [])):
        for field in ("id", "name_zh", "description", "family", "review_status"):
            if not item.get(field): errors.append(f"stroke[{index}]: missing {field}")
        if item.get("script") != "xingshu": errors.append(f"stroke[{index}]: script mismatch")
        if not item.get("evidence"): errors.append(f"stroke[{index}]: missing evidence")
    for index, item in enumerate(components.get("components", [])):
        for field in ("id", "glyph", "role", "decomposition_status", "exemplar_observation_status"):
            if not item.get(field): errors.append(f"component[{index}]: missing {field}")
        if item.get("script") != "xingshu": errors.append(f"component[{index}]: script mismatch")
    for index, item in enumerate(characters.get("characters", [])):
        for field in ("record_id", "glyph", "script", "decomposition_status", "elements", "stroke_order", "stroke_order_status", "evidence"):
            if field not in item: errors.append(f"character[{index}]: missing {field}")
        if item.get("script") != "xingshu": errors.append(f"character[{index}]: script mismatch")
        if item.get("stroke_order_status") == "verified" and (not item.get("stroke_order") or any(e.get("evidence_status") != "verified" for e in item["stroke_order"])):
            errors.append(f"character[{index}]: verified order requires verified events")
        for event in item.get("stroke_order", []):
            if event.get("evidence_status") not in {"verified", "provisional", "inferred", "unknown"}:
                errors.append(f"character[{index}]: invalid stroke evidence status")
    return {"ok": not errors, "stroke_realization_count": len(strokes.get("realizations", [])), "component_candidate_count": len(components.get("components", [])), "character_study_count": len(characters.get("characters", [])), "errors": errors, "scope": "Structural integrity only; does not validate calligraphic correctness, image alignment, stroke order, or practitioner judgement."}

if __name__ == "__main__":
    report = validate()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["ok"] else 1)
