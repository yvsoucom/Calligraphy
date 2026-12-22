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
import copy
import json
import re
from pathlib import Path
from typing import Any

from layer2_notation.notation_system.validation.taxonomy_loader import (
    load_all_domain_taxonomies,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
# Historical v1.0.0 migration-candidate validator only. The active score
# contract is CWSR v1.2.0; v1.0.0 is archived under schemas/legacy/.
SCHEMA_PATH = (
    REPO_ROOT / "layer2_notation" / "notation_system" / "schemas" / "legacy"
    / "cwsr-score-v1.0.0.schema.json"
)
TAXONOMY_ROOT = REPO_ROOT / "layer2_notation" / "notation_system" / "taxonomy"
DOMAIN_MANIFESTS = {
    "work": "layer2_notation/notation_system/taxonomy/work/manifest.json",
    "rhythm": "layer2_notation/notation_system/taxonomy/rhythm/manifest.json",
    "performance": "layer2_notation/notation_system/taxonomy/performance/manifest.json",
}
PUNCTUATION = re.compile(r"[\s，。！？；：、,.!?;:·…—-]+")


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



def _unspecified_dimension() -> dict[str, Any]:
    return {"status": "unspecified", "value": None, "evidence": "unknown"}


def build_score_instance(draft: dict[str, Any]) -> dict[str, Any]:
    """Build a schema-governed v1 instance from explicitly authored line/character data.

    Only structural metadata and typed unspecified states are supplied here.
    No stroke sequence, calligraphic structure, timing, brush action or glyph
    is inferred. Existing authored fields and review annotations are preserved.
    """
    if not isinstance(draft, dict):
        raise ValueError("Authoring draft must be a JSON object.")
    if draft.get("symbol_legend") is not None or draft.get("symbol_registry_version") is not None:
        raise ValueError("CWSR v1 authoring does not accept a standalone symbol registry.")
    if not isinstance(draft.get("score_id"), str) or not draft["score_id"].strip():
        raise ValueError("Authoring draft requires a non-empty score_id.")
    if not isinstance(draft.get("work"), dict) or not draft["work"].get("title"):
        raise ValueError("Authoring draft requires work.title.")
    source_lines = draft.get("systems")
    if not isinstance(source_lines, list) or not source_lines:
        raise ValueError("Authoring draft requires a non-empty systems[] list.")

    score = copy.deepcopy(draft)
    lines = []
    for line_index, source_line in enumerate(source_lines, start=1):
        if not isinstance(source_line, dict):
            raise ValueError(f"systems[{line_index - 1}] must be an object.")
        line = copy.deepcopy(source_line)
        characters = line.get("characters")
        if not isinstance(characters, list):
            raise ValueError(f"systems[{line_index - 1}].characters must be an array.")
        line.setdefault("system_id", f"line_{line_index}")
        line.setdefault("text", "".join(item.get("glyph", "") for item in characters if isinstance(item, dict)))
        line.setdefault("rhythm", _unspecified_dimension())
        line.setdefault("performance", _unspecified_dimension())
        line.setdefault("notation_symbols", [])

        authored_characters = []
        for char_index, source_character in enumerate(characters, start=1):
            if not isinstance(source_character, dict):
                raise ValueError(f"systems[{line_index - 1}].characters[{char_index - 1}] must be an object.")
            character = copy.deepcopy(source_character)
            glyph = character.get("glyph")
            if not isinstance(glyph, str) or len(glyph) != 1:
                raise ValueError(
                    f"systems[{line_index - 1}].characters[{char_index - 1}].glyph must be one character."
                )
            character.setdefault("rhythm", _unspecified_dimension())
            character.setdefault("performance", _unspecified_dimension())
            character.setdefault("notation_symbols", [])
            if "stroke_plan" not in character:
                character["stroke_plan"] = {
                    "transcription_status": "not_transcribed",
                    "stroke_count_status": "unknown",
                    "stroke_events": [],
                }
            plan = character["stroke_plan"]
            if not isinstance(plan, dict) or not isinstance(plan.get("stroke_events"), list):
                raise ValueError(
                    f"systems[{line_index - 1}].characters[{char_index - 1}].stroke_plan.stroke_events must be an array."
                )
            for stroke_index, stroke in enumerate(plan["stroke_events"], start=1):
                if not isinstance(stroke, dict):
                    raise ValueError("Each stroke event must be an object.")
                stroke.setdefault("sequence_index", stroke_index)
                stroke.setdefault("verification_status", "unknown")
                stroke.setdefault("rhythm", _unspecified_dimension())
                stroke.setdefault("performance", _unspecified_dimension())
                stroke.setdefault("notation_symbols", [])
            authored_characters.append(character)
        line["characters"] = authored_characters
        lines.append(line)

    score["schema_id"] = "cwsr.calligraphy_score"
    score["schema_version"] = "1.0.0"
    score["score_version"] = str(draft.get("score_version", "1.0.0-draft"))
    score["status"] = draft.get("status", "DRAFT_PENDING_REVIEW")
    taxonomies = load_all_domain_taxonomies()
    versions = {
        domain.lower(): payload["taxonomy_version"]
        for domain, payload in taxonomies.items()
    }
    score["notation"] = {
        "system": "CWSR",
        "dimensions": ["structure", "rhythm", "performance"],
        "levels": ["stroke", "character", "line", "page", "whole_work"],
        "human_score_style": "symbol_first_music_score",
        "taxonomy_versions": versions,
    }
    score["performance_hierarchy"] = {
        "canonical_levels": ["whole_work", "page", "line", "character", "stroke"],
        "symbolic_representation": {
            "domain_taxonomies": DOMAIN_MANIFESTS,
            "style": "concept_first_with_optional_embedded_symbols",
            "unknown_states": {
                "unspecified": "typed_status_unspecified",
                "unknown": "typed_status_unknown",
                "unverified": "aspect_specific_verification_only",
            },
            "rule": (
                "Every authored semantic cue uses a domain-qualified concept ID "
                "from its owning domain taxonomy. Structural hierarchy and typed "
                "epistemic states are not symbols."
            ),
        },
        "inheritance_rule": (
            "Parent-level intentions contextualize child-level notation. "
            "Child-level detail may refine parent intent but must not silently contradict it."
        ),
    }
    score["systems"] = lines
    return score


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
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--score", type=Path, help="Validate an existing CWSR v1.0.0 instance.")
    source.add_argument("--draft", type=Path, help="Build a v1.0.0 instance from explicitly authored systems/characters.")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.draft:
        if args.output is None:
            parser.error("--output is required with --draft")
        score = build_score_instance(load_json(args.draft))
        report = validate_score_instance(score)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(score, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Authored CWSR v1.0.0 instance written to: {args.output}")
    elif args.output:
        report = author_instance(args.score, args.output)
        print(f"Validated CWSR instance written to: {args.output}")
    else:
        report = validate_score_instance(load_json(args.score))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
