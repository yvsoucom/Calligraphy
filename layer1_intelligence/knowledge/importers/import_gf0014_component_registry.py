# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
"""Build the GF 0014—2009 514-row candidate component registry.

The importer validates row identity and inventory structure. It does not claim
that the transcription has been visually verified against every PDF row.
Dry-run is the default; persistent Layer-2 output requires the explicit,
user-approved derived-data distribution policy recorded in the source package.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_SOURCE = ROOT / "layer1_intelligence/knowledge/import_packages/gf0014_component_inventory_514_candidates_v1.json"
DEFAULT_OUTPUT = ROOT / "layer2_notation/notation_system/taxonomy/character/work/script_catalogues/gf0014/gf0014_component_registry_v1.0.json"
EXPECTED_COMPONENTS = 514
EXPECTED_GROUPS = 441
EXPECTED_FORM_COUNTS = {"unicode": 484, "ids": 30}
ID_PREFIX = "GF0014.COMP."
APPROVED_POLICY = "approved_for_project_layer2_distribution_with_attribution"


def load_package(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def validate_package(package: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if package.get("schema_version") != "1.0.0":
        errors.append("schema_version must be 1.0.0")
    sources = package.get("sources")
    if not isinstance(sources, list) or not sources:
        errors.append("sources must be a non-empty array")
        source = {}
    else:
        source = sources[0]
    if source.get("source_id") != "gf0014_2009":
        errors.append("source_id must be gf0014_2009")
    if source.get("title") != "GF 0014—2009 现代常用字部件及部件名称规范":
        errors.append("source title must identify GF 0014—2009")
    if source.get("rights_status") not in {"unknown", "redistribution_permission_not_verified"}:
        errors.append("source document rights must remain explicitly uncleared")
    documents = package.get("documents")
    if not isinstance(documents, list) or not documents or not isinstance(documents[0], dict):
        errors.append("documents must contain the GF0014 component-table source record")
        document = {}
    else:
        document = documents[0]
    metadata = document.get("metadata") if isinstance(document.get("metadata"), dict) else {}
    if metadata.get("expected_rows") != EXPECTED_COMPONENTS:
        errors.append("source metadata expected_rows must be 514")
    if metadata.get("expected_groups") != EXPECTED_GROUPS:
        errors.append("source metadata expected_groups must be 441")
    crossref = metadata.get("cross_reference")
    if not isinstance(crossref, dict) or "not stated" not in str(crossref.get("source_transcriptions_license_status", "")).casefold():
        errors.append("third-party transcription license status must remain recorded as not stated")
    policy = package.get("derived_data_distribution_policy")
    if not isinstance(policy, dict) or policy.get("project_policy_status") != APPROVED_POLICY:
        errors.append("approved derived_data_distribution_policy is required for this Layer-2 distribution")
    elif not policy.get("attribution_required") or policy.get("source_document_content_reproduced") is not False:
        errors.append("distribution policy must require attribution and exclude source-document reproduction")
    elif policy.get("legal_review_status") != "not_assessed":
        errors.append("legal_review_status must remain not_assessed")

    entries = package.get("component_registry_entries")
    if not isinstance(entries, list) or len(entries) != EXPECTED_COMPONENTS:
        errors.append(f"component_registry_entries must contain exactly {EXPECTED_COMPONENTS} rows")
        return errors

    sequences: set[int] = set()
    groups: set[int] = set()
    ids: set[str] = set()
    form_counts: dict[str, int] = defaultdict(int)
    for index, row in enumerate(entries):
        if not isinstance(row, dict):
            errors.append(f"component_registry_entries[{index}] must be an object")
            continue
        component_id = row.get("component_id")
        meta = row.get("metadata")
        if not isinstance(meta, dict):
            errors.append(f"entry[{index}] metadata must be an object")
            continue
        sequence = meta.get("sequence")
        group = meta.get("group")
        if not isinstance(sequence, int) or isinstance(sequence, bool) or not 1 <= sequence <= EXPECTED_COMPONENTS:
            errors.append(f"entry[{index}] has invalid sequence")
        else:
            if sequence in sequences:
                errors.append(f"duplicate sequence: {sequence}")
            sequences.add(sequence)
            expected_id = f"{ID_PREFIX}{sequence:04d}"
            if component_id != expected_id:
                errors.append(f"sequence {sequence} must retain ID {expected_id}")
        if not isinstance(group, int) or isinstance(group, bool) or not 1 <= group <= EXPECTED_GROUPS:
            errors.append(f"entry[{index}] has invalid group")
        else:
            groups.add(group)
        if not isinstance(component_id, str) or not component_id.startswith(ID_PREFIX) or component_id in ids:
            errors.append(f"entry[{index}] has missing, invalid or duplicate component_id")
        else:
            ids.add(component_id)
        if not isinstance(row.get("glyph"), str) or not row["glyph"]:
            errors.append(f"entry[{index}] glyph must be a non-empty string")
        if not isinstance(row.get("label"), str) or not row["label"]:
            errors.append(f"entry[{index}] label must be a non-empty string")
        if meta.get("form_type") not in EXPECTED_FORM_COUNTS:
            errors.append(f"entry[{index}] form_type must be unicode or ids")
        else:
            form_counts[meta["form_type"]] += 1
        if row.get("registry_status") != "candidate":
            errors.append(f"entry[{index}] must remain candidate")
        if meta.get("transcription_status") != "candidate_unverified_in_repository":
            errors.append(f"entry[{index}] must remain an unverified transcription candidate")
        if meta.get("review_required") is not True:
            errors.append(f"entry[{index}] must require review")
        if not isinstance(meta.get("locator"), str) or not meta["locator"]:
            errors.append(f"entry[{index}] requires a source row locator")
        if row.get("source_id") != "gf0014_2009":
            errors.append(f"entry[{index}] source_id mismatch")

    if sequences != set(range(1, EXPECTED_COMPONENTS + 1)):
        errors.append("sequence numbers must cover 1 through 514 exactly")
    if groups != set(range(1, EXPECTED_GROUPS + 1)):
        errors.append("group numbers must cover 1 through 441 exactly")
    if dict(form_counts) != EXPECTED_FORM_COUNTS:
        errors.append(f"form counts must be {EXPECTED_FORM_COUNTS}, got {dict(form_counts)}")
    return errors


def build_registry(package: dict[str, Any]) -> dict[str, Any]:
    entries = package["component_registry_entries"]
    source = package["sources"][0]
    document = package["documents"][0]
    by_glyph: dict[str, list[int]] = defaultdict(list)
    groups: set[int] = set()
    form_counts: dict[str, int] = defaultdict(int)
    for row in entries:
        by_glyph[row["glyph"]].append(row["metadata"]["sequence"])
        groups.add(row["metadata"]["group"])
        form_counts[row["metadata"]["form_type"]] += 1
    duplicates = [
        {"glyph": glyph, "sequences": sequences}
        for glyph, sequences in sorted(by_glyph.items())
        if len(sequences) > 1
    ]

    components = []
    for row in entries:
        meta = row["metadata"]
        item = dict(row)
        item["record_type"] = "gf0014_component_candidate"
        item["identity_namespace"] = "GF0014.COMP"
        item["semantic_definition"] = {
            "zh": (
                f"GF 0014—2009 第 {meta['sequence']} 项部件记录，所属第 {meta['group']} 组；"
                f"名称为“{row['label']}”。当前为候选转录，须对照官方标准逐项复核。"
            ),
            "en": (
                f"GF 0014—2009 component inventory record {meta['sequence']}, group {meta['group']}, "
                f"labelled {row['label']}. This is an unverified transcription candidate requiring "
                "row-level review against the official standard."
            ),
        }
        item["ontology"] = {
            "kind": "standard_component_inventory_record",
            "subject_area": "modern standardized Chinese character component inventory",
            "scope": ["character", "component"],
            "attributes": [
                "sequence", "group", "form_type", "normalized_component_name",
                "independently_character_forming",
            ],
            "constraints": [
                "candidate_only", "source_visual_review_required",
                "not_a_character_decomposition",
            ],
            "relations": [],
        }
        components.append(item)

    return {
        "schema_version": "1.0.0",
        "registry_id": "gf0014_component_inventory",
        "registry_version": "1.0.0",
        "registry_type": "national_standard_component_inventory",
        "standard": "GF 0014—2009",
        "script_profile": "gf0014_modern_common_component",
        "status": "candidate_pending_source_visual_review",
        "scope": {
            "jurisdiction": "Mainland China",
            "language": "zh-Hans",
            "character_form": "modern standardized simplified Chinese",
            "standard_scope": "GF 0014—2009 §9 现代常用字部件表",
            "component_entries": EXPECTED_COMPONENTS,
            "component_groups": EXPECTED_GROUPS,
        },
        "source": {
            "source_id": source["source_id"],
            "title": source["title"],
            "publisher": source.get("publisher"),
            "official_source_url": source.get("url"),
            "source_document_rights_status": "redistribution_permission_not_verified",
            "transcription_source": {
                "repository": "jon-gyt/zilin",
                "path": "data/sources/gf0014-2009/composants.tsv",
                "commit": "ddf503f1602b0f9a1ec9a9572cd385ddb12757b",
                "license_status": "not_stated",
                "use": (
                    "candidate factual cross-reference; not independently verified against every "
                    "official PDF row in this repository"
                ),
            },
            "document_key": document["document_key"],
            "source_locator": "GF 0014—2009 §9; numbered component-table sequence 1–514",
        },
        "derived_data_distribution_policy": package["derived_data_distribution_policy"],
        "inventory": {
            "component_count": len(entries),
            "group_count": len(groups),
            "form_counts": dict(form_counts),
            "distinct_glyph_string_count": len(by_glyph),
            "duplicate_glyph_strings": duplicates,
            "transcription_status": "candidate_unverified_in_repository",
            "visual_review_required": True,
        },
        "component_identity_policy": [
            "The GF0014 component ID and source sequence number identify each inventory row; preserve separate rows even when glyph strings repeat.",
            "GF0014 records are standard-specific component inventory entries, not any of the five calligraphic script profiles.",
            "A component's membership in this inventory does not establish its membership in a particular character.",
            "The example-character lists in the standard are not imported as complete character decompositions.",
            "IDS strings are retained verbatim as candidate representations; no IDS grammar or glyph reconstruction is inferred.",
            "No cross-script identity, allograph, positional-form or historical-form relation is asserted without a separate reviewed crosswalk.",
        ],
        "components": components,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--write", action="store_true", help="write the candidate registry")
    parser.add_argument("--overwrite", action="store_true", help="replace an existing output; requires --write")
    args = parser.parse_args(argv)
    if args.overwrite and not args.write:
        print("--overwrite requires --write", file=sys.stderr)
        return 2
    try:
        package = load_package(args.source)
        errors = validate_package(package)
        if errors:
            raise ValueError("; ".join(errors))
        registry = build_registry(package)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError, KeyError, TypeError) as exc:
        print(f"GF0014 import failed: {exc}", file=sys.stderr)
        return 2

    summary = {
        "status": "validated_preview",
        "component_count": registry["inventory"]["component_count"],
        "group_count": registry["inventory"]["group_count"],
        "form_counts": registry["inventory"]["form_counts"],
        "distinct_glyph_string_count": registry["inventory"]["distinct_glyph_string_count"],
        "duplicate_glyph_strings": registry["inventory"]["duplicate_glyph_strings"],
        "output": str(args.output),
        "written": False,
    }
    if args.write:
        if args.output.exists() and not args.overwrite:
            print(f"output exists; pass --overwrite to replace: {args.output}", file=sys.stderr)
            return 2
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        summary["status"] = "written"
        summary["written"] = True
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
