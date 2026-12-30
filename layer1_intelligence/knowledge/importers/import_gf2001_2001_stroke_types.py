# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Import verified GF 2001—2001 turning-stroke entries into a CWSR WORK catalogue.

The importer deliberately does not treat provisional OCR text as canonical data.
Each source row must be checked against the official PDF and supplied with a
stable semantic concept_suffix before it can be emitted. The default is a
read-only dry run; --write is required to create output, and --overwrite is additionally required to replace an existing file.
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
ID_PREFIX = "cwsr.work.stroke.type.gf2001_2001."
SUFFIX_RE = re.compile(r"^[a-z][a-z0-9]*(?:_[a-z0-9]+)*$")


def load_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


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
    has_verified_rows = False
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
        if row.get("transcription_status") == "VERIFIED_AGAINST_OFFICIAL_PDF":
            has_verified_rows = True
            glyph = row.get("glyph")
            suffix = row.get("concept_suffix")
            if not isinstance(glyph, str) or not glyph.strip():
                errors.append(f"verified entry {number} requires an exact glyph")
            if not isinstance(suffix, str) or not SUFFIX_RE.fullmatch(suffix):
                errors.append(f"verified entry {number} requires a valid concept_suffix")
            elif suffix in seen_suffixes:
                errors.append(f"duplicate concept_suffix: {suffix}")
            else:
                seen_suffixes.add(suffix)
            locator = row.get("source_locator")
            if not isinstance(locator, dict) or not locator.get("printed_page") or not locator.get("row"):
                errors.append(f"verified entry {number} requires a printed page and row locator")
    if seen_numbers and seen_numbers != {f"5.{n}" for n in range(1, 26)}:
        errors.append("source entry numbers must cover 5.1 through 5.25 exactly")
    if has_verified_rows and source.get("rights_status") != "redistribution_permission_cleared":
        errors.append("verified rows cannot be exported until source redistribution permission is cleared")
    return errors


def build_catalogue(source: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    concepts: list[dict[str, Any]] = []
    skipped: list[str] = []
    for row in source["entries"]:
        number = row["source_entry_number"]
        if row.get("transcription_status") != "VERIFIED_AGAINST_OFFICIAL_PDF":
            skipped.append(number)
            continue
        suffix = row["concept_suffix"]
        identifier = ID_PREFIX + suffix
        name_zh = row["full_name_zh"]
        concepts.append({
            "id": identifier,
            "domain": "WORK",
            "source_standard": "GF 2001—2001",
            "source_entry_number": number,
            "name": {"zh": name_zh},
            "source_names": {
                "full_name_zh": name_zh,
                "short_name_zh": row.get("short_name_zh")
            },
            "symbol": {
                "glyph": row["glyph"],
                "scheme": "gf2001_2001_official_turning_stroke_table",
                "status": "SOURCE_TRANSCRIBED",
                "note": "Exact source glyph transcribed from the verified official table; rendering and semantic interpretation remain subject to review."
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
                "source_locator": row["source_locator"],
                "source_status": "VERIFIED_AGAINST_OFFICIAL_PDF",
                "applicability": "Printed Song-style Chinese characters in the GB13000.1 character set only.",
                "review_required": True
            },
            "semantic_review": {
                "status": "UNRESOLVED",
                "review_required": True,
                "source_definition_status": "SOURCE_TRANSCRIBED_NOT_EXPERT_REVIEWED",
                "note": "Source transcription does not establish cross-standard equivalence, script-general validity, stroke segmentation, or brush-performance semantics."
            },
            "relations": []
        })
    ids = [item["id"] for item in concepts]
    if len(ids) != len(set(ids)):
        raise ValueError("generated canonical IDs are not unique")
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
        "concepts": concepts,
        "import_notes": [
            "Only rows explicitly verified against the official PDF are emitted.",
            "Original GF entry numbers are retained as source metadata, not appended to canonical IDs.",
            "Canonical IDs use the prefix cwsr.work.stroke.type.gf2001_2001. plus a semantic suffix.",
            "No automatic equivalence with the separate Kaishu catalogue is asserted.",
            "The supplemental 卧钩 mention is not part of the 25 numbered entries.",
            "GF 2001 describes printed stroke forms, not brush movement, pressure, speed, angle or trajectory."
        ]
    }
    return catalogue, skipped


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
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

    catalogue, skipped = build_catalogue(source)
    print(f"GF 2001—2001 rows: {catalogue['source_entry_count']}")
    print(f"Verified concepts ready: {catalogue['concept_count']}")
    print(f"Unverified rows skipped: {len(skipped)}")
    if skipped:
        print("Skipped source entries: " + ", ".join(skipped))
    print(f"Target: {args.output}")
    if not args.write:
        print("DRY RUN: no files written. Pass --write to persist the generated catalogue.")
        return 0
    if not catalogue["concepts"]:
        print("ERROR: refusing to write an empty catalogue; verify source rows first.", file=sys.stderr)
        return 2
    if source.get("rights_status") != "redistribution_permission_cleared":
        print("ERROR: refusing export until source redistribution permission is cleared.", file=sys.stderr)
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
