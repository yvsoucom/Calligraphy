# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Preview/import GF 2001—2001 visually verified turning-stroke entries.

The source table's representative glyphs are visual forms, not safely
substitutable Unicode characters. The importer therefore preserves a source
page/row reference and leaves symbol.glyph null until a faithful digital
representation is prepared. Dry-run is the default. Writing Layer 2 data
uses an explicit project distribution policy for the independently authored Layer-2 representation; source-document rights are recorded separately.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_SOURCE = (
    ROOT / "layer1_intelligence/knowledge/sources/calligraphy/foundations/"
    "gf2001_2001_stroke_table.json"
)
DEFAULT_OUTPUT = (
    ROOT / "layer2_notation/notation_system/taxonomy/stroke/work/stroke_types/"
    "gf2001_2001.json"
)
DEFAULT_KAISHU_CATALOGUE = (
    ROOT / "layer2_notation/notation_system/taxonomy/stroke/work/stroke_types/"
    "kaishu.json"
)
KAISHU_ID_PREFIX = "cwsr.work.stroke.type.kaishu."
ID_PREFIX = "cwsr.work.stroke.type.gf2001_2001."
SUFFIX_RE = re.compile(r"^[a-z][a-z0-9]*(?:_[a-z0-9]+)*$")
VISUALLY_VERIFIED_STATUS = "NAME_AND_GLYPH_VISUALLY_VERIFIED_SOURCE_FORM_NOT_DIGITIZED"


def load_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def normalize_stroke_name(value: Any) -> str | None:
    """Normalize whitespace and a trailing parenthetical qualifier only."""
    if not isinstance(value, str) or not value.strip():
        return None
    value = re.sub(r"[（(][^（）()]*[）)]$", "", value).strip()
    return re.sub(r"\s+", "", value)


def validate_kaishu_catalogue(catalogue: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    concepts = catalogue.get("concepts")
    if not isinstance(concepts, list) or not concepts:
        return ["Kaishu catalogue must contain a non-empty concepts list"]
    seen_ids: set[str] = set()
    for index, concept in enumerate(concepts):
        if not isinstance(concept, dict):
            errors.append(f"Kaishu concepts[{index}] must be an object")
            continue
        concept_id = concept.get("id")
        if not isinstance(concept_id, str) or not concept_id.startswith(KAISHU_ID_PREFIX):
            errors.append(f"Kaishu concepts[{index}] has an invalid canonical ID")
        elif concept_id in seen_ids:
            errors.append(f"duplicate Kaishu concept ID: {concept_id}")
        else:
            seen_ids.add(concept_id)
        name = concept.get("name")
        if not isinstance(name, dict) or normalize_stroke_name(name.get("zh")) is None:
            errors.append(f"Kaishu concepts[{index}] requires name.zh")
    return errors


def build_kaishu_name_index(catalogue: dict[str, Any]) -> dict[str, list[dict[str, str]]]:
    index: dict[str, list[dict[str, str]]] = {}
    for concept in catalogue["concepts"]:
        normalized = normalize_stroke_name(concept["name"]["zh"])
        if normalized is not None:
            index.setdefault(normalized, []).append({
                "id": concept["id"],
                "name_zh": concept["name"]["zh"],
            })
    return index


def validate_source(source: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if source.get("source_id") != "gf2001_2001":
        errors.append("source_id must be gf2001_2001")
    if source.get("standard") != "GF 2001—2001":
        errors.append("standard must be GF 2001—2001")
    entries = source.get("entries")
    if not isinstance(entries, list) or len(entries) != 25:
        errors.append("entries must contain exactly 25 numbered table rows")
        return errors

    seen_numbers: set[str] = set()
    seen_suffixes: set[str] = set()
    for index, row in enumerate(entries):
        if not isinstance(row, dict):
            errors.append(f"entries[{index}] must be an object")
            continue
        number = row.get("source_entry_number")
        if not isinstance(number, str) or not re.fullmatch(r"5\.(?:[1-9]|1[0-9]|2[0-5])", number):
            errors.append(f"entries[{index}] has invalid source_entry_number")
        elif number in seen_numbers:
            errors.append(f"duplicate source entry number: {number}")
        else:
            seen_numbers.add(number)

        for field in ("full_name_zh", "transcription_status"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                errors.append(f"entries[{index}].{field} must be a non-empty string")

        if row.get("transcription_status") != VISUALLY_VERIFIED_STATUS:
            continue

        suffix = row.get("concept_suffix")
        if not isinstance(suffix, str) or not SUFFIX_RE.fullmatch(suffix):
            errors.append(f"visually verified entry {number} requires a valid concept_suffix")
        elif suffix in seen_suffixes:
            errors.append(f"duplicate concept_suffix: {suffix}")
        else:
            seen_suffixes.add(suffix)

        short_name = row.get("short_name_zh")
        if short_name is not None and not isinstance(short_name, str):
            errors.append(f"entry {number} short_name_zh must be a string or null")

        verification = row.get("glyph_verification")
        if not isinstance(verification, dict) or verification.get("status") != "VISUALLY_CHECKED_NOT_DIGITIZED":
            errors.append(f"visually verified entry {number} requires glyph_verification status")
        if row.get("glyph") is not None:
            errors.append(f"entry {number} must not use an approximate glyph substitution")

        locator = row.get("source_locator")
        if (
            not isinstance(locator, dict)
            or not locator.get("printed_page")
            or locator.get("row") != number
        ):
            errors.append(f"visually verified entry {number} requires an exact printed-page/row locator")

    if seen_numbers != {f"5.{n}" for n in range(1, 26)}:
        errors.append("source entry numbers must cover 5.1 through 5.25 exactly")
    return errors


def build_catalogue(source: dict[str, Any], kaishu_catalogue: dict[str, Any] | None = None) -> tuple[dict[str, Any], list[str]]:
    concepts: list[dict[str, Any]] = []
    skipped: list[str] = []
    for row in source["entries"]:
        number = row["source_entry_number"]
        if row.get("transcription_status") != VISUALLY_VERIFIED_STATUS:
            skipped.append(number)
            continue

        suffix = row["concept_suffix"]
        name_zh = row["full_name_zh"]
        locator = row["source_locator"]
        concepts.append({
            "id": ID_PREFIX + suffix,
            "domain": "WORK",
            "source_standard": "GF 2001—2001",
            "source_entry_number": number,
            "name": {"zh": name_zh},
            "source_names": {
                "full_name_zh": name_zh,
                "short_name_zh": row.get("short_name_zh")
            },
            "symbol": {
                "glyph": None,
                "scheme": "gf2001_2001_official_turning_stroke_table",
                "status": "SOURCE_VISUALLY_VERIFIED_NOT_DIGITIZED",
                "source_visual_reference": {
                    "official_pdf_path": source.get("official_pdf_path"),
                    "official_source_url": source.get("official_source_url"),
                    "printed_page": locator["printed_page"],
                    "table": locator.get("table"),
                    "row": number
                },
                "note": "The representative source form was visually checked. Its image is not encoded as Unicode; do not substitute an approximate character."
            },
            "scope": ["stroke"],
            "status": "PROPOSED",
            "semantic_definition": {
                "zh": f"GF 2001—2001 第 {number} 项折笔笔形；适用范围限于该标准规定的 GB13000.1 字符集宋体印刷字形。",
                "en": f"GF 2001—2001 turning-stroke form, entry {number}, within the standard's printed Song-style GB13000.1 character scope."
            },
            "ontology": {
                "kind": "unresolved",
                "subject_area": {
                    "zh": "WORK 领域的标准定义折笔笔形；更细的本体分类待审查。",
                    "en": "A standard-defined turning-stroke form in the WORK domain; finer ontology classification remains unresolved."
                },
                "scope": ["stroke"],
                "attributes": [],
                "constraints": [],
                "relations": []
            },
            "evidence": {
                "source_ids": ["gf2001_2001"],
                "source_entry_number": number,
                "source_locator": locator,
                "source_status": VISUALLY_VERIFIED_STATUS,
                "applicability": "Printed Song-style Chinese characters in the GB13000.1 character set only.",
                "review_required": True
            },
            "semantic_review": {
                "status": "UNRESOLVED",
                "review_required": True,
                "concept_suffix_status": row.get("concept_suffix_status", "PROPOSED_SEMANTIC_ID"),
                "source_definition_status": "SOURCE_TRANSCRIBED_NOT_EXPERT_REVIEWED",
                "note": "Visual source verification does not establish cross-standard equivalence, script-general validity, stroke segmentation, or brush-performance semantics."
            },
            "relations": []
        })

    ids = [item["id"] for item in concepts]
    if len(ids) != len(set(ids)):
        raise ValueError("generated canonical IDs are not unique")

    # Exact normalized Chinese-name matching only; no fuzzy, substring,
    # phonetic or structural equivalence is inferred.
    kaishu_catalogue = kaishu_catalogue or {"concepts": []}
    kaishu_index = build_kaishu_name_index(kaishu_catalogue)
    source_rows = {row["source_entry_number"]: row for row in source["entries"]}
    candidate_match_count = 0
    unmatched_entries: list[str] = []
    for concept in concepts:
        row = source_rows[concept["source_entry_number"]]
        matches: dict[str, dict[str, Any]] = {}
        for field in ("full_name_zh", "short_name_zh"):
            source_name = row.get(field)
            normalized = normalize_stroke_name(source_name)
            if normalized is None:
                continue
            for target in kaishu_index.get(normalized, []):
                record = matches.setdefault(target["id"], {
                    "target_id": target["id"],
                    "target_name_zh": target["name_zh"],
                    "matched_names": [],
                    "matched_source_fields": [],
                })
                if source_name not in record["matched_names"]:
                    record["matched_names"].append(source_name)
                if field not in record["matched_source_fields"]:
                    record["matched_source_fields"].append(field)
        concept["relations"] = [{
            "type": "candidate_match",
            **match,
            "target_catalogue": "kaishu",
            "status": "PENDING_SEMANTIC_REVIEW",
            "note": "Exact normalized Chinese-name match only. This is a review candidate, not an assertion of semantic equivalence; retain both canonical IDs.",
        } for match in matches.values()]
        candidate_match_count += len(concept["relations"])
        if not concept["relations"]:
            unmatched_entries.append(concept["source_entry_number"])

    catalogue = {
        "format": "CWSR GF 2001—2001 source-specific WORK stroke-type catalogue",
        "format_version": "1.0.0",
        "taxonomy_system": "CWSR",
        "domain": "WORK",
        "role": "standard_specific_turning_stroke_types",
        "source_standard": "GF 2001—2001",
        "id_namespace": ID_PREFIX,
        "scope": "Printed Song-style Chinese characters in the GB13000.1 character set.",
        "status": "PROPOSED",
        "concept_count": len(concepts),
        "source_entry_count": 25,
        "kaishu_reference_catalogue": {
            "path": "layer2_notation/notation_system/taxonomy/stroke/work/stroke_types/kaishu.json",
            "concept_count": len(kaishu_catalogue["concepts"]),
            "matching_method": "exact_normalized_chinese_name_only",
        },
        "kaishu_candidate_match_count": candidate_match_count,
        "kaishu_unmatched_source_entries": unmatched_entries,
        "source_document_rights_status": source.get("source_document_rights_status"),
        "derived_data_distribution_policy": source.get("derived_data_distribution_policy"),
        "concepts": concepts,
        "import_notes": [
            "Only rows visually checked against the scanned official PDF are included in the preview.",
            "Original GF entry numbers are retained as source metadata, not appended to canonical IDs.",
            "Canonical IDs use the prefix cwsr.work.stroke.type.gf2001_2001. plus a proposed semantic suffix.",
            "Representative glyphs are referenced by official PDF page and row; no approximate Unicode glyph is substituted.",
            "The catalogue remains PROPOSED and ontology/semantic review is unresolved.",
            "Exact normalized Chinese-name matches to Kaishu concepts are emitted only as candidate_match relations pending semantic review; no automatic equivalence or ID merging is asserted.",
            "Unmatched GF entries remain independent concepts; no fuzzy, substring, phonetic or structural matching is performed.",
            "The supplemental 卧钩 mention is not part of the 25 numbered entries.",
            "GF 2001 describes printed stroke forms, not brush movement, pressure, speed, angle or trajectory.",
            "This independently authored structured Layer-2 representation is distributed under the project data policy with attribution; this does not grant or claim redistribution rights in the source standard or PDF."
        ]
    }
    return catalogue, skipped


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--kaishu-catalogue", type=Path, default=DEFAULT_KAISHU_CATALOGUE, help="Kaishu stroke-type catalogue used for exact-name candidate matching")
    parser.add_argument("--write", action="store_true", help="write the generated catalogue; otherwise dry-run only")
    parser.add_argument("--overwrite", action="store_true", help="allow replacing an existing output file; requires --write")
    args = parser.parse_args(argv)

    if args.overwrite and not args.write:
        print("ERROR: --overwrite requires --write.", file=sys.stderr)
        return 2

    source = load_json(args.source)
    errors = validate_source(source)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 2

    kaishu_catalogue = load_json(args.kaishu_catalogue)
    kaishu_errors = validate_kaishu_catalogue(kaishu_catalogue)
    if kaishu_errors:
        for error in kaishu_errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 2

    catalogue, skipped = build_catalogue(source, kaishu_catalogue)
    print(f"GF 2001—2001 rows: {catalogue['source_entry_count']}")
    print(f"Visually verified concepts ready for preview: {catalogue['concept_count']}")
    print(f"Unverified rows skipped: {len(skipped)}")
    print(f"Kaishu concepts checked: {catalogue['kaishu_reference_catalogue']['concept_count']}")
    print(f"Kaishu candidate relations: {catalogue['kaishu_candidate_match_count']}")
    print(f"GF entries without an exact-name candidate: {len(catalogue['kaishu_unmatched_source_entries'])}")
    if skipped:
        print("Skipped source entries: " + ", ".join(skipped))
    print(f"Target: {args.output}")

    if not args.write:
        print("DRY RUN: no files written.")
        if source.get("derived_data_distribution_policy", {}).get("project_policy_status") != "approved_for_project_layer2_distribution_with_attribution":
            print("WRITE BLOCKED: derived-data project distribution policy is not explicitly approved.")
        else:
            print("WRITE ELIGIBLE: pass --write to persist the independently authored catalogue; source-document rights remain separately recorded.")
        return 0

    if not catalogue["concepts"]:
        print("ERROR: refusing to write an empty catalogue.", file=sys.stderr)
        return 2
    if source.get("derived_data_distribution_policy", {}).get("project_policy_status") != "approved_for_project_layer2_distribution_with_attribution":
        print("ERROR: refusing export until the derived-data project distribution policy is explicitly approved.", file=sys.stderr)
        return 2
    if args.output.exists() and not args.overwrite:
        print("ERROR: output already exists; pass --overwrite to replace it.", file=sys.stderr)
        return 2

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(catalogue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
