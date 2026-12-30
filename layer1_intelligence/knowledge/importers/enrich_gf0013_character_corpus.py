"""Integrate GF 0013—2009 positive-list claims into canonical Layer-2 character records.

The migration is additive and idempotent. It preserves existing Unicode identity,
Unihan properties, IDS analyses, and source references. Dry-run is the default.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import tempfile
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PACKAGE = (
    ROOT / "layer1_intelligence" / "knowledge" / "import_packages"
    / "gf0013_independent_and_component_registries_v1.json"
)
DEFAULT_CORPUS = ROOT / "layer2_notation" / "character_corpus"
PREDICATE = "WORK:character_form.independent"
SCOPE_ID = "modern_common_standardized_simplified_chinese"
SCOPE_LIMITATION = (
    "Applies only to modern common standardized simplified-Chinese forms "
    "listed by GF 0013—2009. It does not classify traditional, historical, "
    "regional, or calligraphic variant forms. Absence from the positive list "
    "does not imply a compound-character classification."
)


def _codepoint(glyph: str) -> str:
    if len(glyph) != 1:
        raise ValueError(f"Expected one Unicode scalar value, got {glyph!r}")
    return f"U+{ord(glyph):04X}"


def load_package(path: Path) -> tuple[dict[str, Any], dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    package = json.loads(path.read_text(encoding="utf-8"))
    source = next(
        (item for item in package.get("sources", []) if item.get("source_id") == "gf0013_2009"),
        None,
    )
    if source is None:
        raise ValueError("GF 0013—2009 source metadata is missing from the import package")

    characters = package.get("characters", [])
    claims = [
        item for item in package.get("claims", [])
        if item.get("predicate") == PREDICATE and item.get("subject_type") == "character"
    ]
    character_map = {item["glyph"]: item for item in characters}
    claim_map = {item["subject_id"]: item for item in claims}
    if len(character_map) != 256 or len(claim_map) != 256:
        raise ValueError(
            f"Expected 256 unique characters and claims; got "
            f"{len(character_map)} characters and {len(claim_map)} claims"
        )
    if set(character_map) != set(claim_map):
        raise ValueError("GF 0013 character and claim glyph sets do not match")
    for glyph, item in character_map.items():
        if item.get("script_profile") != "standardized_simplified":
            raise ValueError(f"Unexpected script profile for {_codepoint(glyph)}")
        if item.get("language") != "zh-Hans":
            raise ValueError(f"Unexpected language tag for {_codepoint(glyph)}")
        if not claim_map[glyph].get("evidence"):
            raise ValueError(f"Missing evidence for {_codepoint(glyph)}")
    return package, character_map, claim_map


def build_layer2_claim(
    glyph: str,
    character: dict[str, Any],
    claim: dict[str, Any],
    source: dict[str, Any],
) -> dict[str, Any]:
    return {
        "claim_id": claim["record_id"],
        "predicate": PREDICATE,
        "classification": "独体字",
        "script_profile": character["script_profile"],
        "language": character["language"],
        "standard": {
            "standard_number": "GF 0013—2009",
            "title": source["title"],
            "publisher": source.get("publisher"),
            "source_id": "gf0013_2009",
            "url": source["url"],
            "section": "6",
            "appendix": "A",
        },
        "subject": {
            "glyph": glyph,
            "unicode_codepoint": _codepoint(glyph),
        },
        "scope": {
            "scope_id": SCOPE_ID,
            "description": SCOPE_LIMITATION,
            "jurisdiction": "Mainland China",
            "language": "zh-Hans",
            "positive_list_only": True,
            "excludes": [
                "traditional forms",
                "historical forms",
                "regional variants",
                "calligraphic variants",
            ],
            "absence_is_not_negative_classification": True,
        },
        "claim_text": claim["claim_text"],
        "evidence": claim["evidence"],
        "status": "source_supported",
    }


def enrich_shard(
    shard: dict[str, Any],
    character_map: dict[str, dict[str, Any]],
    claim_map: dict[str, dict[str, Any]],
    source: dict[str, Any],
) -> tuple[int, int]:
    records = shard.get("records")
    if not isinstance(records, list):
        raise ValueError("Character shard must contain a records array")

    changed = 0
    matched = 0
    for record in records:
        identity = record.get("identity", {})
        glyph = identity.get("glyph")
        if glyph not in character_map:
            continue
        matched += 1
        codepoint = _codepoint(glyph)
        expected = identity.get("unicode_codepoints", [])
        expected_record_id = f"cwsr.character.{codepoint}"
        if expected != [f"{ord(glyph):04X}"] or record.get("record_id") != expected_record_id:
            raise ValueError(
                f"Unicode identity mismatch for {glyph}: expected {expected_record_id}, "
                f"got record_id={record.get('record_id')!r}, codepoints={expected!r}"
            )
        semantics = record.get("entity_semantics")
        if not isinstance(semantics, dict):
            raise ValueError(f"Missing entity_semantics for {codepoint}")

        new_claim = build_layer2_claim(
            glyph, character_map[glyph], claim_map[glyph], source
        )
        existing = semantics.get("classification_claims", [])
        if not isinstance(existing, list):
            raise ValueError(f"classification_claims is not an array for {codepoint}")
        same = [item for item in existing if item.get("claim_id") == new_claim["claim_id"]]
        if same:
            if same[0] != new_claim:
                raise ValueError(f"Conflicting existing GF 0013 claim for {codepoint}")
            continue
        semantics.setdefault("classification_claims", []).append(new_claim)
        changed += 1
    return matched, changed


def _atomic_write(path: Path, content: str) -> None:
    fd, temporary = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
        os.replace(temporary, path)
    except Exception:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def migrate(package_path: Path, corpus_root: Path, write: bool = False) -> dict[str, Any]:
    package, character_map, claim_map = load_package(package_path)
    index_path = corpus_root / "indexes" / "index.json"
    index = json.loads(index_path.read_text(encoding="utf-8"))
    wanted = {_codepoint(glyph) for glyph in character_map}
    entries = [item for item in index.get("entries", []) if item.get("unicode") in wanted]
    indexed = [item["unicode"] for item in entries]
    if len(entries) != 256 or len(set(indexed)) != 256 or set(indexed) != wanted:
        raise ValueError("Layer-2 index does not map each GF 0013 glyph exactly once")

    paths = sorted({corpus_root / item["file"] for item in entries})
    source = next(item for item in package["sources"] if item["source_id"] == "gf0013_2009")
    total_matched = 0
    total_changed = 0
    shard_results = []
    staged_writes: list[tuple[Path, str]] = []

    for path in paths:
        shard = json.loads(path.read_text(encoding="utf-8"))
        matched, changed = enrich_shard(shard, character_map, claim_map, source)
        total_matched += matched
        total_changed += changed
        shard_results.append({"path": str(path.relative_to(corpus_root)), "matched": matched, "changed": changed})
        if write and changed:
            _atomic_write(path, json.dumps(shard, ensure_ascii=False, indent=2) + "\n")

    if total_matched != 256:
        raise ValueError(f"Expected 256 matching Layer-2 records, found {total_matched}")
    return {
        "characters_expected": 256,
        "records_matched": total_matched,
        "claims_added": total_changed,
        "already_integrated": 256 - total_changed,
        "shards": shard_results,
        "mode": "write" if write else "dry-run",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, default=DEFAULT_PACKAGE)
    parser.add_argument("--corpus-root", type=Path, default=DEFAULT_CORPUS)
    parser.add_argument("--write", action="store_true", help="Write the enriched character shards")
    args = parser.parse_args()
    result = migrate(args.package, args.corpus_root, write=args.write)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not args.write:
        print("Dry run only; no files written. Re-run with --write after reviewing the preview.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
