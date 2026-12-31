"""Build a read-only review artifact for GF 0023—2020 character-corpus enrichment.

This tool never writes to the canonical Layer-2 corpus. It validates every
extracted standard row against the canonical index and emits deterministic
per-shard patches for human review before any separate application step.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT

from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
from typing import Any

EXPECTED = 8105
SOURCE_ID = "moe_gf0023_2020"
SOURCE_URL = "https://www.moe.gov.cn/jyb_sjzl/ziliao/A19/202103/W020210318300204215237.pdf"
STANDARD = "GF 0023—2020"
TITLE = "通用规范汉字笔顺规范 / Stroke Orders of The Commonly Used Standard Chinese Characters"
PUBLISHER = "中华人民共和国教育部 / 国家语言文字工作委员会"
CODE_MAP = {
    1: {"name_zh": "横", "name_en": "heng"},
    2: {"name_zh": "竖", "name_en": "shu"},
    3: {"name_zh": "撇", "name_en": "pie"},
    4: {"name_zh": "点", "name_en": "dian"},
    5: {"name_zh": "折", "name_en": "zhe"},
}


def _load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return value


def _safe_corpus_path(corpus_root: Path, relative: str) -> Path:
    item = PurePosixPath(relative)
    if item.is_absolute() or ".." in item.parts:
        raise ValueError(f"Unsafe corpus index path: {relative!r}")
    root = corpus_root.resolve()
    path = (corpus_root / Path(*item.parts)).resolve()
    if root not in path.parents:
        raise ValueError(f"Corpus path escapes corpus root: {relative!r}")
    return path


def _source_reference(row: dict[str, Any], pdf_sha256: str) -> dict[str, Any]:
    cp = row["unicode_codepoint"]
    return {
        "schema_id": "cwsr.source_reference",
        "schema_version": "1.0.0",
        "source_ref_id": f"src-{SOURCE_ID}-{cp}",
        "source_id": SOURCE_ID,
        "document_id": "gf0023_2020_official_pdf",
        "role": "standard",
        "locator": row["source_locator"],
        "source_url": SOURCE_URL,
        "content_sha256": pdf_sha256,
        "notes": (
            "GF 0023—2020 standard-derived primary stroke-feature sequence. "
            "The five numeric codes are not detailed stroke subtypes. "
            "Source-document redistribution permission is not verified; "
            "this record is retained in a review artifact pending human review."
        ),
    }


def build_claim(row: dict[str, Any], pdf_sha256: str) -> dict[str, Any]:
    codes = row["sequence_codes"]
    return {
        "claim_id": f"gf0023-2020-stroke-order-{row['unicode_codepoint']}",
        "predicate": "WORK:character_form.stroke_order",
        "claim_type": "standardized_primary_stroke_feature_sequence",
        "standard": {
            "standard_number": STANDARD,
            "title": TITLE,
            "publisher": PUBLISHER,
            "source_id": SOURCE_ID,
            "url": SOURCE_URL,
        },
        "subject": {
            "glyph": row["glyph"],
            "unicode_codepoint": row["unicode_codepoint"],
            "script_profile": "kaishu",
            "language": "zh-Hans",
            "jurisdiction": "Mainland China",
            "character_form": "GF 0023—2020 standardized simplified-Chinese form",
        },
        "stroke_count": row["stroke_count"],
        "sequence": [
            {
                "index": index,
                "primary_feature_code": code,
                "feature_zh": CODE_MAP[code]["name_zh"],
                "feature_en": CODE_MAP[code]["name_en"],
            }
            for index, code in enumerate(codes, 1)
        ],
        "representation_limitations": [
            "Codes 1–5 identify only the standard's five primary stroke-feature classes.",
            "They do not identify every subordinate stroke subtype or compound-stroke structure.",
            "No brush pressure, speed, angle, trajectory or calligrapher-specific gesture is inferred.",
            "The standard's scope is its standardized simplified-Chinese character forms; it does not establish historical or calligraphic variants.",
        ],
        "source_ref": _source_reference(row, pdf_sha256),
        "extraction": {
            "method": row["extraction_method"],
            "pdf_page": row["pdf_page"],
            "standard_table_serial": row["standard_table_serial"],
            "visual_review_required": bool(row.get("visual_review_required")),
        },
        "review": {
            "status": "pending_human_review",
            "review_required": True,
            "visual_review_required": bool(row.get("visual_review_required")),
            "checks": [
                "Confirm the exact printed glyph and UCS identity.",
                "Confirm the printed stroke count and every primary feature code.",
                "Confirm the source page and table-row locator.",
            ],
        },
    }


def prepare_review(
    extraction_path: Path, corpus_root: Path, output_dir: Path
) -> dict[str, Any]:
    package = _load_json(extraction_path)
    rows = package.get("records")
    if not isinstance(rows, list) or len(rows) != EXPECTED:
        raise ValueError(f"Expected {EXPECTED} extracted records; got {len(rows) if isinstance(rows, list) else 'no records'}")
    if package.get("source", {}).get("source_id") != SOURCE_ID:
        raise ValueError("Extraction package has the wrong GF 0023 source identity")
    pdf_sha256 = package.get("source", {}).get("pdf_sha256")
    if not isinstance(pdf_sha256, str) or len(pdf_sha256) != 64:
        raise ValueError("Extraction package is missing the source PDF SHA-256")
    if package.get("extraction", {}).get("validation_status") != "structurally_validated_pending_source_visual_review":
        raise ValueError("Extraction package is not in the expected validated/pending-review state")

    by_codepoint: dict[str, dict[str, Any]] = {}
    for row in rows:
        cp = row.get("unicode_codepoint")
        glyph = row.get("glyph")
        if not isinstance(cp, str) or not cp.startswith("U+"):
            raise ValueError(f"Invalid Unicode identity in extracted row: {cp!r}")
        if cp in by_codepoint:
            raise ValueError(f"Duplicate extracted UCS identity: {cp}")
        if not isinstance(glyph, str) or len(glyph) != 1 or ord(glyph) != int(cp[2:], 16):
            raise ValueError(f"Glyph/UCS mismatch for {cp}: {glyph!r}")
        codes = row.get("sequence_codes")
        count = row.get("stroke_count")
        if not isinstance(codes, list) or not codes or any(type(code) is not int or code not in CODE_MAP for code in codes):
            raise ValueError(f"Invalid primary feature sequence for {cp}")
        if type(count) is not int or count != len(codes):
            raise ValueError(f"Stroke count/sequence length mismatch for {cp}")
        if row.get("extraction_method") not in {"pdftotext", "tesseract_ocr"}:
            raise ValueError(f"Unknown extraction method for {cp}")
        if not row.get("source_locator"):
            raise ValueError(f"Missing source locator for {cp}")
        by_codepoint[cp] = row
    if len(by_codepoint) != EXPECTED:
        raise ValueError(f"Expected {EXPECTED} unique UCS identities; got {len(by_codepoint)}")

    index_path = corpus_root / "indexes" / "index.json"
    index = _load_json(index_path)
    index_entries = index.get("entries")
    if not isinstance(index_entries, list):
        raise ValueError("Canonical character-corpus index has no entries array")
    wanted = set(by_codepoint)
    indexed: dict[str, dict[str, Any]] = {}
    for entry in index_entries:
        cp = entry.get("unicode")
        if cp in wanted:
            if cp in indexed:
                raise ValueError(f"Duplicate canonical index entry for {cp}")
            indexed[cp] = entry
    missing = sorted(wanted - set(indexed))
    if missing:
        raise ValueError(f"{len(missing)} GF 0023 characters are absent from the canonical corpus index: {missing[:20]}")

    shard_cache: dict[str, dict[str, Any]] = {}
    patches: dict[str, list[dict[str, Any]]] = defaultdict(list)
    operation_counts = {"add": 0, "already_present": 0}
    visual_review_count = 0
    extraction_methods = {"pdftotext": 0, "tesseract_ocr": 0}
    for cp in sorted(wanted, key=lambda value: int(value[2:], 16)):
        row = by_codepoint[cp]
        entry = indexed[cp]
        relative = entry.get("file")
        if not isinstance(relative, str):
            raise ValueError(f"Missing shard path for {cp}")
        shard_path = _safe_corpus_path(corpus_root, relative)
        shard_key = relative
        if shard_key not in shard_cache:
            shard_cache[shard_key] = _load_json(shard_path)
        shard = shard_cache[shard_key]
        matches = [
            record for record in shard.get("records", [])
            if record.get("identity", {}).get("unicode_codepoints") == [cp[2:]]
        ]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one canonical record for {cp}; found {len(matches)}")
        record = matches[0]
        if record.get("identity", {}).get("glyph") != row["glyph"]:
            raise ValueError(f"Canonical glyph/identity mismatch for {cp}")
        if record.get("record_id") != f"cwsr.character.{cp}":
            raise ValueError(f"Unexpected canonical record ID for {cp}: {record.get('record_id')!r}")
        forms = record.get("forms")
        if not isinstance(forms, list):
            raise ValueError(f"Canonical record {cp} has no forms array")
        form_matches = [form for form in forms if form.get("glyph") == row["glyph"]]
        if len(form_matches) != 1:
            raise ValueError(f"Expected exactly one exact-glyph form for {cp}; found {len(form_matches)}")
        form = form_matches[0]
        claim = build_claim(row, pdf_sha256)
        existing = form.get("stroke_order_claims", [])
        if not isinstance(existing, list):
            raise ValueError(f"stroke_order_claims is not an array for {cp}")
        same = [item for item in existing if item.get("claim_id") == claim["claim_id"]]
        if len(same) > 1:
            raise ValueError(f"Duplicate GF 0023 claim IDs already exist for {cp}")
        if same and same[0] != claim:
            raise ValueError(f"Conflicting existing GF 0023 claim for {cp}")
        operation = "already_present" if same else "add"
        operation_counts[operation] += 1
        extraction_methods[row["extraction_method"]] += 1
        if row.get("visual_review_required"):
            visual_review_count += 1
        patches[relative].append({
            "operation": operation,
            "record_id": record["record_id"],
            "unicode": cp,
            "glyph": row["glyph"],
            "form_id": form.get("form_id"),
            "claim": claim,
        })

    if operation_counts["add"] + operation_counts["already_present"] != EXPECTED:
        raise ValueError("Internal coverage accounting error")

    if output_dir.exists():
        shutil.rmtree(output_dir)
    delta_dir = output_dir / "shard_deltas"
    delta_dir.mkdir(parents=True)
    shard_summaries = []
    for relative, items in sorted(patches.items()):
        name = Path(relative).name.replace(".json", ".gf0023-review.json")
        output_path = delta_dir / name
        output_path.write_text(
            json.dumps({"source_id": SOURCE_ID, "target_shard": relative, "patches": items},
                       ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        shard_summaries.append({
            "target_shard": relative,
            "artifact_file": f"shard_deltas/{name}",
            "records": len(items),
            "add": sum(item["operation"] == "add" for item in items),
            "already_present": sum(item["operation"] == "already_present" for item in items),
        })

    summary = {
        "status": "ready_for_human_review",
        "canonical_corpus_modified": False,
        "canonical_corpus_commit_created": False,
        "source_id": SOURCE_ID,
        "standard": STANDARD,
        "expected_characters": EXPECTED,
        "extracted_characters": len(by_codepoint),
        "canonical_characters_matched": EXPECTED,
        "proposed_claims_to_add": operation_counts["add"],
        "identical_claims_already_present": operation_counts["already_present"],
        "text_layer_records": extraction_methods["pdftotext"],
        "ocr_records_requiring_visual_review": visual_review_count,
        "ocr_records": extraction_methods["tesseract_ocr"],
        "target_shards": len(shard_summaries),
        "pdf_sha256": pdf_sha256,
        "rights": {
            "source_document_redistribution_permission": "not_verified",
            "source_derived_record_license": "not_asserted",
            "attribution_required": True,
            "legal_review_status": "not_assessed",
        },
        "limitations": [
            "This package contains proposed deltas, not modified canonical character shards.",
            "Every claim remains pending human review; OCR-derived rows additionally require visual verification.",
            "The five codes represent primary stroke-feature classes only, not detailed stroke subtypes.",
            "No brush-performance, trajectory, pressure, speed or angle data are inferred.",
            "No source PDF pages or images are embedded in the artifact.",
        ],
        "shards": shard_summaries,
    }
    (output_dir / "review_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    manifest = {
        "artifact_schema": "gf0023_character_corpus_review_v1",
        "source_id": SOURCE_ID,
        "standard": STANDARD,
        "pdf_sha256": pdf_sha256,
        "expected_characters": EXPECTED,
        "review_summary": "review_summary.json",
        "shard_delta_directory": "shard_deltas/",
        "canonical_corpus_modified": False,
        "apply_status": "not_applied_review_required",
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extraction", type=Path, required=True,
                        help="Validated full GF 0023 extraction JSON package")
    parser.add_argument("--corpus-root", type=Path,
                        default=Path("layer2_notation/character_corpus"))
    parser.add_argument("--output-dir", type=Path,
                        default=Path("build/gf0023_2020/corpus_review"))
    args = parser.parse_args()
    result = prepare_review(args.extraction, args.corpus_root, args.output_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print("Review artifact created. Canonical Layer-2 corpus was not modified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
