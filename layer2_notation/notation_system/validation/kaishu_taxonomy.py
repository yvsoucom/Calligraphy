# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Structural validation for the reusable Kaishu Layer 2 catalogues.

This module checks data integrity, not calligraphic correctness. It deliberately
accepts unknown/new characters without inventing components or stroke order.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[3]
STROKE_PATH = ROOT / "layer2_notation/notation_system/taxonomy/kaishu_stroke_type_registry_v1.1.json"
COMPONENT_PATH = ROOT / "layer2_notation/notation_system/taxonomy/kaishu_component_registry_v1.1.json"
LEGACY_COMPONENT_PATH = ROOT / "layer2_notation/notation_system/taxonomy/kaishu_component_registry_v1.0.json"
SCHEMA_PATH = ROOT / "layer2_notation/notation_system/schemas/legacy/cwsr_character_composition_schema_v1.0.json"
INSTANCE_PATH = ROOT / "layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_component_decomposition_v1.0.json"


def load_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def _unique_ids(items: Iterable[dict[str, Any]], label: str, errors: list[str]) -> set[str]:
    seen: set[str] = set()
    for index, item in enumerate(items):
        identifier = item.get("id")
        if not isinstance(identifier, str) or not identifier.strip():
            errors.append(f"{label}[{index}] has no non-empty id")
            continue
        if identifier in seen:
            errors.append(f"duplicate {label} id: {identifier}")
        seen.add(identifier)
    return seen


def validate_stroke_registry(registry: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    entries = registry.get("stroke_types")
    if not isinstance(entries, list) or not entries:
        return ["stroke_types must be a non-empty array"]
    ids = _unique_ids(entries, "stroke_types", errors)
    for index, item in enumerate(entries):
        for field in ("name_zh", "glyph", "name_en", "kind", "definition", "script", "evidence", "status"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                errors.append(f"stroke_types[{index}] missing {field}")
        if item.get("script") != registry.get("script"):
            errors.append(f"stroke_types[{index}] script does not match registry")
        if item.get("kind") not in {"basic", "compound", "variant"}:
            errors.append(f"stroke_types[{index}] has unsupported kind")
        parent = item.get("parent_family")
        if parent not in ids and parent != "KAI.STROKE.COMPOUND":
            errors.append(f"stroke_types[{index}] has unresolved parent_family: {parent}")
    if len(registry.get("qualitative_pressure", [])) == 0:
        errors.append("qualitative_pressure vocabulary is empty")
    if len(registry.get("qualitative_ink", [])) == 0:
        errors.append("qualitative_ink vocabulary is empty")
    return errors


def validate_component_registry(registry: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    entries = registry.get("components")
    if not isinstance(entries, list) or not entries:
        return ["components must be a non-empty array"]
    _unique_ids(entries, "components", errors)
    for index, item in enumerate(entries):
        # v1.1 currently contains both the earlier name/evidence/status record
        # shape and the expanded glyph/label/evidence-list shape. Validate both
        # explicitly without rewriting either record or discarding provenance.
        display_name = item.get("name") or item.get("label") or item.get("glyph")
        if not isinstance(display_name, str) or not display_name.strip():
            errors.append(f"components[{index}] missing name/label/glyph")
        for field in ("role", "script", "decomposition_status"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                errors.append(f"components[{index}] missing {field}")
        evidence = item.get("evidence")
        if isinstance(evidence, str):
            evidence_ok = bool(evidence.strip())
        elif isinstance(evidence, list):
            evidence_ok = bool(evidence) and all(
                isinstance(value, str) and value.strip() for value in evidence
            )
        else:
            evidence_ok = False
        if not evidence_ok:
            errors.append(f"components[{index}] missing/invalid evidence")
        review_status = (
            item.get("status")
            or item.get("exemplar_observation_status")
            or item.get("script_allograph_status")
        )
        if not isinstance(review_status, str) or not review_status.strip():
            errors.append(f"components[{index}] missing review status")
        if item.get("script") != registry.get("script"):
            errors.append(f"components[{index}] script does not match registry")
        aliases = item.get("aliases", [])
        if not isinstance(aliases, list) or any(not isinstance(a, str) or not a.strip() for a in aliases):
            errors.append(f"components[{index}] aliases must be non-empty strings")
        elif len(aliases) != len(set(aliases)):
            errors.append(f"components[{index}] contains duplicate aliases")
    return errors


def validate_character_record(
    record: dict[str, Any],
    schema: dict[str, Any],
    component_ids: set[str],
    stroke_ids: set[str],
) -> list[str]:
    errors: list[str] = []
    required = schema.get("required", [])
    for field in required:
        if field not in record:
            errors.append(f"record missing required field: {field}")
    if errors:
        return errors

    props = schema.get("properties", {})
    for field, allowed in (
        ("script", props["script"].get("enum", [])),
        ("analysis_type", props["analysis_type"].get("enum", [])),
        ("decomposition_status", props["decomposition_status"].get("enum", [])),
        ("stroke_order_status", props["stroke_order_status"].get("enum", [])),
    ):
        if record.get(field) not in allowed:
            errors.append(f"unsupported {field}: {record.get(field)}")

    if not isinstance(record.get("glyph"), str) or not record["glyph"].strip():
        errors.append("glyph must be a non-empty string")
    if not isinstance(record.get("elements"), list):
        errors.append("elements must be an array")
        elements = []
    else:
        elements = record["elements"]
    element_indexes = []
    for index, element in enumerate(elements):
        for field in ("element_type", "ref_id", "sequence_index", "evidence_status"):
            if field not in element:
                errors.append(f"elements[{index}] missing {field}")
        kind = element.get("element_type")
        ref = element.get("ref_id")
        if kind not in {"component", "stroke_instance", "unresolved_element"}:
            errors.append(f"elements[{index}] has unsupported element_type")
        if kind == "component" and ref not in component_ids:
            errors.append(f"elements[{index}] unresolved component ref: {ref}")
        if kind == "stroke_instance" and ref is not None and ref not in stroke_ids:
            errors.append(f"elements[{index}] unresolved stroke ref: {ref}")
        if kind == "unresolved_element" and ref is not None:
            errors.append(f"elements[{index}] unresolved element ref must be null")
        if element.get("evidence_status") not in {"verified", "provisional", "inferred", "unknown"}:
            errors.append(f"elements[{index}] has unsupported evidence_status")
        sequence_index = element.get("sequence_index")
        if not isinstance(sequence_index, int) or sequence_index < 1:
            errors.append(f"elements[{index}] sequence_index must be a positive integer")
        else:
            element_indexes.append(sequence_index)
    if sorted(element_indexes) != list(range(1, len(element_indexes) + 1)):
        errors.append("element sequence_index values must be contiguous from 1")

    order = record.get("stroke_order", [])
    if not isinstance(order, list):
        errors.append("stroke_order must be an array when supplied")
        order = []
    order_indexes = []
    for index, stroke in enumerate(order):
        for field in ("sequence_index", "stroke_type_ref", "evidence_status"):
            if field not in stroke:
                errors.append(f"stroke_order[{index}] missing {field}")
        if stroke.get("stroke_type_ref") not in stroke_ids:
            errors.append(f"stroke_order[{index}] unresolved stroke_type_ref")
        if stroke.get("evidence_status") not in {"verified", "provisional", "inferred", "unknown"}:
            errors.append(f"stroke_order[{index}] has unsupported evidence_status")
        sequence_index = stroke.get("sequence_index")
        if not isinstance(sequence_index, int) or sequence_index < 1:
            errors.append(f"stroke_order[{index}] sequence_index must be positive")
        else:
            order_indexes.append(sequence_index)
    if sorted(order_indexes) != list(range(1, len(order_indexes) + 1)):
        errors.append("stroke_order sequence_index values must be contiguous from 1")
    if record.get("stroke_order_status") == "verified" and (
        not order or any(s.get("evidence_status") != "verified" for s in order)
    ):
        errors.append("verified stroke order requires a non-empty fully verified sequence")
    if not isinstance(record.get("evidence"), list) or not record["evidence"]:
        errors.append("evidence must be a non-empty array")
    else:
        for index, evidence in enumerate(record["evidence"]):
            if not isinstance(evidence.get("kind"), str) or not evidence.get("source"):
                errors.append(f"evidence[{index}] requires kind and source")
    return errors


def validate_legacy_decomposition(
    dataset: dict[str, Any], component_ids: set[str]
) -> list[str]:
    errors: list[str] = []
    characters = dataset.get("characters")
    if not isinstance(characters, list):
        return ["legacy decomposition characters must be an array"]
    seen: set[str] = set()
    for index, item in enumerate(characters):
        glyph = item.get("character")
        if not isinstance(glyph, str) or len(glyph) != 1:
            errors.append(f"characters[{index}] must contain one character")
            continue
        if glyph in seen:
            errors.append(f"duplicate character record: {glyph}")
        seen.add(glyph)
        refs = item.get("component_refs", [])
        if not isinstance(refs, list):
            errors.append(f"{glyph}: component_refs must be an array")
            continue
        for ref in refs:
            if ref not in component_ids:
                errors.append(f"{glyph}: unresolved component reference {ref}")
    return errors


def validate_all() -> dict[str, Any]:
    strokes = load_json(STROKE_PATH)
    components = load_json(COMPONENT_PATH)
    schema = load_json(SCHEMA_PATH)

    stroke_errors = validate_stroke_registry(strokes)
    component_errors = validate_component_registry(components)
    stroke_ids = {item["id"] for item in strokes.get("stroke_types", []) if item.get("id")}
    component_ids = {item["id"] for item in components.get("components", []) if item.get("id")}

    # Legacy poem/character datasets are optional historical inputs. The active
    # Layer-2 instance tree may be intentionally empty during a clean authoring reset.
    legacy_errors: list[str] = []
    character_count = None
    legacy_status = "not_present"
    if INSTANCE_PATH.is_file():
        legacy = load_json(INSTANCE_PATH)
        legacy_components = load_json(LEGACY_COMPONENT_PATH)
        legacy_component_ids = {item["id"] for item in legacy_components.get("components", []) if item.get("id")}
        legacy_errors = validate_legacy_decomposition(legacy, legacy_component_ids)
        character_count = len(legacy.get("characters", []))
        legacy_status = "validated"

    return {
        "ok": not (stroke_errors or component_errors or legacy_errors),
        "stroke_count": len(stroke_ids),
        "component_count": len(component_ids),
        "character_count": character_count,
        "legacy_dataset_status": legacy_status,
        "errors": {
            "stroke_registry": stroke_errors,
            "component_registry": component_errors,
            "legacy_decomposition": legacy_errors,
        },
        "scope": "Structural integrity only; no calligraphic, glyph, stroke-order or practitioner validation is implied.",
    }


if __name__ == "__main__":
    import json as _json
    report = validate_all()
    print(_json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["ok"] else 1)
