# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
"""CRS v0.4.0 JSON Schema and cross-reference validation."""
from __future__ import annotations
import json
from pathlib import Path

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "crs-core-v0.4.0.schema.json"

class CRPValidationError(ValueError):
    pass

def validate_crp(plan: dict, schema_path: str | Path | None = None) -> list[str]:
    try:
        from jsonschema import Draft202012Validator
        from referencing import Registry, Resource
    except ImportError as exc:
        raise RuntimeError("CRS v0.4.0 validation requires jsonschema") from exc
    path = Path(schema_path) if schema_path else SCHEMA_PATH
    schema = json.loads(path.read_text(encoding="utf-8"))
    vocabulary_path = path.with_name("crs-vocabulary.schema.json")
    vocabulary = json.loads(vocabulary_path.read_text(encoding="utf-8"))
    registry = Registry().with_resource(
        vocabulary["$id"], Resource.from_contents(vocabulary)
    )
    Draft202012Validator.check_schema(schema)
    errors = sorted(
        Draft202012Validator(schema, registry=registry).iter_errors(plan),
        key=lambda e: list(e.absolute_path),
    )
    if errors:
        raise CRPValidationError("\n".join(
            f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}" for e in errors
        ))
    frame_ids = [x["frame_id"] for x in plan["frames"]]
    if len(frame_ids) != len(set(frame_ids)):
        raise CRPValidationError("duplicate frame_id")
    known_frames = set(frame_ids)
    for frame in plan["frames"]:
        for key in ("parent_frame_id", "grid_anchor_frame_id"):
            ref = frame.get(key)
            if ref is not None and ref not in known_frames:
                raise CRPValidationError(f"{frame['frame_id']}: unresolved {key} {ref!r}")
    for transform in plan["transforms"]:
        if transform["source_frame_id"] not in known_frames or transform["target_frame_id"] not in known_frames:
            raise CRPValidationError(f"{transform['transform_id']}: unresolved frame reference")
    relation_ids = [item["relation_id"] for item in plan["relations"]]
    if len(relation_ids) != len(set(relation_ids)):
        raise CRPValidationError("duplicate relation_id")
    for relation in plan["relations"]:
        if relation.get("frame_id") and relation["frame_id"] not in known_frames:
            raise CRPValidationError(f"{relation['relation_id']}: unresolved frame_id")
        for operand in relation.get("operands", []):
            if operand.get("kind") == "FRAME" and operand["reference_id"] not in known_frames:
                raise CRPValidationError(f"{relation['relation_id']}: unresolved FRAME operand")
    constraint_ids = [item["constraint_id"] for item in plan["constraints"]]
    if len(constraint_ids) != len(set(constraint_ids)):
        raise CRPValidationError("duplicate constraint_id")
    for constraint in plan["constraints"]:
        if constraint["scope_id"] not in known_frames:
            raise CRPValidationError(f"{constraint['constraint_id']}: unresolved scope_id")
    for character in plan["characters"]:
        if character["target_frame_id"] not in known_frames:
            raise CRPValidationError(f"{character['character_id']}: unresolved target_frame_id")
    ids = {x["identity"] for x in plan["provenance"]["identities"]}
    for character in plan["characters"]:
        if character.get("provenance_ref") and character["provenance_ref"] not in ids:
            raise CRPValidationError(f"{character['character_id']}: provenance_ref is not registered")
        for stroke in character.get("strokes", []):
            if stroke.get("provenance_ref") and stroke["provenance_ref"] not in ids:
                raise CRPValidationError(f"{stroke['stroke_id']}: provenance_ref is not registered")
    return []
