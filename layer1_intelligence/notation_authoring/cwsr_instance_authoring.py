# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
"""Forward-only CWSR v1.0.0 instance validation and authoring handoff.

This module validates an authored score against the versioned score schema and
the complete manifest-loaded domain taxonomies. It deliberately does not infer
missing content or translate legacy symbol IDs. The validated JSON instance is
the canonical artifact; PDF generation is a separate Layer-1 presentation step.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from layer2_notation.notation_system.validation.taxonomy_loader import (
    load_all_domain_taxonomies,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = (
    REPO_ROOT / "layer2_notation" / "notation_system" / "schemas"
    / "cwsr-score-v1.0.0.schema.json"
)
TAXONOMY_ROOT = REPO_ROOT / "layer2_notation" / "notation_system" / "taxonomy"
DOMAIN_MANIFESTS = {
    "work": "layer2_notation/notation_system/taxonomy/work/manifest.json",
    "rhythm": "layer2_notation/notation_system/taxonomy/rhythm/manifest.json",
    "performance": "layer2_notation/notation_system/taxonomy/performance/manifest.json",
}
PUNCTUATION = re.compile(r"[\\s，。！？；：、,.!?;:·…—-]+")


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return value


def _concept_references(value: Any, location: str = "$"):
    if isinstance(value, dict):
        for key, child in value.items():
            child_location = f"{location}.{key}"
            if key == "notation_symbols":
                if not isinstance(child, list):
                    raise ValueError(f"{child_location} must be an array of concept IDs")
                for index, concept_id in enumerate(child):
                    if not isinstance(concept_id, str):
                        raise ValueError(f"{child_location}[{index}] must be a string")
                    yield concept_id, f"{child_location}[{index}]"
            else:
                yield from _concept_references(child, child_location)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _concept_references(child, f"{location}[{index}]")


def validate_score_instance(
    score: dict[str, Any],
    schema_path: Path = SCHEMA_PATH,
) -> dict[str, Any]:
    """Validate JSON Schema, taxonomy references, version pins and line text."""
    try:
        import jsonschema
    except ImportError as exc:
        raise RuntimeError("CWSR v1 validation requires jsonschema.") from exc

    schema = load_json(schema_path)
    jsonschema.Draft202012Validator.check_schema(schema)
    errors = sorted(
        jsonschema.Draft202012Validator(schema).iter_errors(score),
        key=lambda error: list(error.absolute_path),
    )
    if errors:
        detail = "; ".join(
            f"{'/'.join(map(str, error.absolute_path)) or '$'}: {error.message}"
            for error in errors[:12]
        )
        raise ValueError(f"CWSR v1.0.0 schema validation failed: {detail}")

    taxonomies = load_all_domain_taxonomies()
    concept_index = {
        concept["id"]: concept
        for domain in taxonomies.values()
        for concept in domain["concepts"]
    }
    for concept_id, location in _concept_references(score):
        if concept_id not in concept_index:
            raise ValueError(f"Unknown CWSR concept ID at {location}: {concept_id}")

    expected_versions = {
        domain.lower(): payload["taxonomy_version"]
        for domain, payload in taxonomies.items()
    }
    actual_versions = score["notation"]["taxonomy_versions"]
    if actual_versions != expected_versions:
        raise ValueError(
            f"Taxonomy version pins do not match loaded manifests: "
            f"expected {expected_versions}, got {actual_versions}"
        )

    hierarchy = score["performance_hierarchy"]["symbolic_representation"]
    if hierarchy["domain_taxonomies"] != DOMAIN_MANIFESTS:
        raise ValueError(
            "performance_hierarchy.symbolic_representation.domain_taxonomies "
            "must reference the current modular domain manifests."
        )

    forbidden = {"symbol_legend", "symbol_registry_version"}
    present = forbidden.intersection(score)
    if present or "symbol_registry_version" in score.get("notation", {}):
        raise ValueError(
            f"Forward-only CWSR instances cannot contain standalone symbol-registry "
            f"fields: {sorted(present)}"
        )

    for line_index, line in enumerate(score.get("systems", []), start=1):
        declared = PUNCTUATION.sub("", str(line.get("text", "")))
        authored = "".join(
            character.get("glyph", "")
            for character in line.get("characters", [])
        )
        authored = PUNCTUATION.sub("", authored)
        if declared and declared != authored:
            raise ValueError(
                f"systems[{line_index - 1}] text does not match its ordered character glyphs"
            )

    return {
        "schema_version": score["schema_version"],
        "score_id": score["score_id"],
        "score_version": score["score_version"],
        "domain_concept_counts": {
            domain: len(payload["concepts"])
            for domain, payload in taxonomies.items()
        },
        "concept_reference_count": sum(1 for _ in _concept_references(score)),
        "status": "VALIDATED_STRUCTURALLY_NOT_HUMAN_APPROVED",
    }


def author_instance(source_path: Path, output_path: Path) -> dict[str, Any]:
    """Validate and serialize the supplied authored content without rewriting semantics."""
    score = load_json(source_path)
    report = validate_score_instance(score)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(score, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.output:
        report = author_instance(args.score, args.output)
        print(f"Validated CWSR instance written to: {args.output}")
    else:
        report = validate_score_instance(load_json(args.score))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
