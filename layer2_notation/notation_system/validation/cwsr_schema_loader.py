"""Local, offline loading and validation of versioned CWSR score schemas.

All external v1.2.2 references are resolved from recursively discovered local
schema resources, including the active 5×3 modules and frozen legacy contracts.
No network retrieval is permitted during score validation.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

SCHEMA_DIR = Path(__file__).resolve().parents[1] / "schemas"
SUPPORTED_SCORE_VERSIONS = {"1.2.1", "1.2.2"}
STRUCTURE_SCHEMA_ID = (
    "https://yvsoucom.github.io/Calligraphy/schemas/shared/"
    "cwsr-v1.2.2-structure.schema.json"
)


def load_schema_bundle(
    version: str, *, relax_character_stroke_plan: bool = False
) -> tuple[dict[str, Any], Registry]:
    if version not in SUPPORTED_SCORE_VERSIONS:
        raise ValueError(f"Unsupported CWSR schema version: {version!r}")
    filename = f"cwsr-score-v{version}.schema.json"
    root_path = SCHEMA_DIR / filename
    if not root_path.is_file():
        raise FileNotFoundError(f"CWSR schema is missing: {root_path}")
    root = json.loads(root_path.read_text(encoding="utf-8"))
    resources: list[tuple[str, Resource[Any]]] = []

    if version == "1.2.2":
        documents: dict[Path, dict[str, Any]] = {}
        for path in sorted(SCHEMA_DIR.rglob("*.schema.json")):
            document = json.loads(path.read_text(encoding="utf-8"))
            documents[path] = document
        if relax_character_stroke_plan:
            structure = next(
                (
                    document for document in documents.values()
                    if document.get("$id") == STRUCTURE_SCHEMA_ID
                ),
                None,
            )
            if structure is None:
                raise ValueError("Shared v1.2.2 structural schema is missing")
            character = structure.get("$defs", {}).get("characterNode")
            if not isinstance(character, dict) or not character.get("allOf"):
                raise ValueError("Shared v1.2.2 schema is missing $defs.characterNode")
            base = character["allOf"][0]
            if not isinstance(base, dict):
                raise ValueError("Shared character base schema is malformed")
            base["required"] = [
                key for key in base.get("required", []) if key != "stroke_plan"
            ]
            base.setdefault("properties", {})["stroke_plan"] = {}
        for path, document in documents.items():
            schema_id = document.get("$id")
            if not isinstance(schema_id, str) or not schema_id:
                if path.name.endswith("-v1.2.2.schema.json"):
                    raise ValueError(f"Versioned v1.2.2 schema has no absolute $id: {path}")
                continue
            resources.append((schema_id, Resource.from_contents(document)))
        registry = Registry().with_resources(resources)
    else:
        if relax_character_stroke_plan:
            character = root.get("$defs", {}).get("character")
            if not isinstance(character, dict):
                raise ValueError("v1.2.1 schema is missing $defs.character")
            character["required"] = [
                key for key in character.get("required", [])
                if key != "stroke_plan"
            ]
            character.setdefault("properties", {})["stroke_plan"] = {}
        registry = Registry()

    Draft202012Validator.check_schema(root)
    return root, registry


def build_score_validator(
    version: str, *, relax_character_stroke_plan: bool = False
) -> Draft202012Validator:
    schema, registry = load_schema_bundle(
        version, relax_character_stroke_plan=relax_character_stroke_plan
    )
    return Draft202012Validator(schema, registry=registry)
