# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Validation of qualitative profiles for all five CWSR calligraphy scripts.

Profiles are script-level descriptions, not exhaustive stroke or component
inventories. Passing this validator establishes structural consistency only.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
PROFILE_DIR = ROOT / "layer2_notation/notation_system/taxonomy/work/script_profiles"
EXPECTED_SCRIPTS = {
    "kaishu": "楷书",
    "xingshu": "行书",
    "caoshu": "草书",
    "lishu": "隶书",
    "zhuanshu": "篆书",
}


def load_profile(script_id: str) -> dict[str, Any]:
    if script_id not in EXPECTED_SCRIPTS:
        raise ValueError(f"Unsupported script: {script_id}")
    with (PROFILE_DIR / f"{script_id}.json").open(encoding="utf-8") as stream:
        return json.load(stream)


def validate_profile(profile: dict[str, Any], expected_id: str) -> list[str]:
    errors: list[str] = []
    required_text = ("script_id", "name_zh", "name_en", "profile_version",
                     "status", "overall_tendency")
    for field in required_text:
        if not isinstance(profile.get(field), str) or not profile[field].strip():
            errors.append(f"{expected_id}: missing or invalid {field}")
    if profile.get("script_id") != expected_id:
        errors.append(f"{expected_id}: script_id mismatch")
    if profile.get("name_zh") != EXPECTED_SCRIPTS[expected_id]:
        errors.append(f"{expected_id}: Chinese script name mismatch")
    realizations = profile.get("stroke_realization")
    if not isinstance(realizations, list) or not realizations:
        errors.append(f"{expected_id}: stroke_realization must be a non-empty array")
        realizations = []
    seen: set[str] = set()
    for index, item in enumerate(realizations):
        identifier = item.get("id")
        if not isinstance(identifier, str) or not identifier.strip():
            errors.append(f"{expected_id}: stroke_realization[{index}] missing id")
        elif identifier in seen:
            errors.append(f"{expected_id}: duplicate realization id {identifier}")
        else:
            seen.add(identifier)
        for field in ("family", "name_zh", "description", "review_status"):
            if field not in item or item[field] in (None, "", []):
                errors.append(f"{expected_id}: stroke_realization[{index}] missing {field}")
    connections = profile.get("connections")
    if not isinstance(connections, dict) or not connections:
        errors.append(f"{expected_id}: connections must be a non-empty object")
    performance = profile.get("performance_focus")
    if not isinstance(performance, list) or not performance:
        errors.append(f"{expected_id}: performance_focus must be a non-empty array")
    cautions = profile.get("taxonomy_cautions")
    if not isinstance(cautions, list) or not cautions:
        errors.append(f"{expected_id}: taxonomy_cautions must be a non-empty array")
    evidence = profile.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        errors.append(f"{expected_id}: evidence must be a non-empty array")
    return errors


def validate_all_profiles() -> dict[str, Any]:
    errors: dict[str, list[str]] = {}
    counts: dict[str, int] = {}
    for script_id in EXPECTED_SCRIPTS:
        profile = load_profile(script_id)
        errors[script_id] = validate_profile(profile, script_id)
        counts[script_id] = len(profile.get("stroke_realization", []))
    return {
        "ok": not any(errors.values()),
        "scripts": list(EXPECTED_SCRIPTS),
        "profile_entry_counts": counts,
        "errors": errors,
        "scope": (
            "Qualitative profile structure only. This does not certify script-specific "
            "stroke inventories, character decompositions, stroke order, or practitioner correctness."
        ),
    }


if __name__ == "__main__":
    print(json.dumps(validate_all_profiles(), ensure_ascii=False, indent=2))
    raise SystemExit(0 if validate_all_profiles()["ok"] else 1)
