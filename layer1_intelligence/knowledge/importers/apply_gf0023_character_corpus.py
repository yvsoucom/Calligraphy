# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
"""Apply a validated GF 0023 review package to the canonical character corpus.

All claims remain explicitly pending human review. The operation is idempotent,
provenance-preserving, schema-validated and intended to run only on an isolated
integration branch.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path, PurePosixPath
import tempfile
from typing import Any

from layer1_intelligence.knowledge.importers import import_cjk_character_corpus
from layer1_intelligence.knowledge.importers import prepare_gf0023_character_corpus_review as review


EXPECTED = 8105
SOURCE_ID = review.SOURCE_ID


def _load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return value


def _safe_path(root: Path, relative: str) -> Path:
    item = PurePosixPath(relative)
    if item.is_absolute() or ".." in item.parts or item.parts[:1] != ("shards",):
        raise ValueError(f"Unsafe shard path: {relative!r}")
    path = (root / Path(*item.parts)).resolve()
    if root.resolve() not in path.parents:
        raise ValueError(f"Shard path escapes corpus root: {relative!r}")
    return path


def _atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=path.parent, delete=False
    ) as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")
        temporary = Path(stream.name)
    os.replace(temporary, path)


def apply_review(review_dir: Path, corpus_root: Path) -> dict[str, Any]:
    manifest_path = review_dir / "manifest.json"
    summary_path = review_dir / "review_summary.json"
    artifact = _load(manifest_path)
    summary = _load(summary_path)

    if artifact.get("artifact_schema") != "gf0023_character_corpus_review_v1":
        raise ValueError("Unsupported GF0023 review artifact schema")
    if artifact.get("source_id") != SOURCE_ID or summary.get("source_id") != SOURCE_ID:
        raise ValueError("Review artifact source identity mismatch")
    if artifact.get("canonical_corpus_modified") is not False:
        raise ValueError("Review artifact must be an unapplied read-only package")
    if artifact.get("apply_status") != "not_applied_review_required":
        raise ValueError("Review artifact is not in the expected unapplied state")
    if summary.get("expected_characters") != EXPECTED:
        raise ValueError("Review summary does not cover all 8,105 standard characters")
    if summary.get("canonical_characters_matched") != EXPECTED:
        raise ValueError("Review summary does not match all canonical characters")
    pdf_sha256 = artifact.get("pdf_sha256")
    if not isinstance(pdf_sha256, str) or len(pdf_sha256) != 64:
        raise ValueError("Review artifact has no valid PDF SHA-256")

    deltas = sorted((review_dir / "shard_deltas").glob("*.gf0023-review.json"))
    if not deltas:
        raise ValueError("No per-shard GF0023 review deltas were found")

    shard_updates: dict[Path, dict[str, Any]] = {}
    modified_records: list[dict[str, Any]] = []
    seen_codepoints: set[str] = set()
    added = already_present = 0

    for delta_path in deltas:
        delta = _load(delta_path)
        if delta.get("source_id") != SOURCE_ID:
            raise ValueError(f"Wrong source ID in delta: {delta_path}")
        target = delta.get("target_shard")
        if not isinstance(target, str):
            raise ValueError(f"Missing target shard in delta: {delta_path}")
        shard_path = _safe_path(corpus_root, target)
        shard = shard_updates.setdefault(shard_path, _load(shard_path))
        records = shard.get("records")
        if not isinstance(records, list):
            raise ValueError(f"Shard has no records array: {target}")

        for patch in delta.get("patches", []):
            cp = patch.get("unicode")
            if not isinstance(cp, str) or cp in seen_codepoints:
                raise ValueError(f"Duplicate or invalid UCS in review deltas: {cp!r}")
            seen_codepoints.add(cp)
            matches = [r for r in records if r.get("record_id") == patch.get("record_id")]
            if len(matches) != 1:
                raise ValueError(f"Expected one target record for {cp}; found {len(matches)}")
            record = matches[0]
            if record.get("identity", {}).get("glyph") != patch.get("glyph"):
                raise ValueError(f"Character glyph mismatch while applying {cp}")
            forms = record.get("forms")
            if not isinstance(forms, list):
                raise ValueError(f"Character {cp} has no forms array")
            form_matches = [
                f for f in forms
                if f.get("form_id") == patch.get("form_id") and f.get("glyph") == patch.get("glyph")
            ]
            if len(form_matches) != 1:
                raise ValueError(f"Expected one exact target glyph form for {cp}; found {len(form_matches)}")
            form = form_matches[0]
            claims = form.setdefault("stroke_order_claims", [])
            if not isinstance(claims, list):
                raise ValueError(f"stroke_order_claims is not an array for {cp}")
            claim = patch.get("claim")
            if not isinstance(claim, dict) or claim.get("claim_id") != f"gf0023-2020-stroke-order-{cp}":
                raise ValueError(f"Invalid GF0023 claim identity for {cp}")
            subject = claim.get("subject", {})
            source_ref = claim.get("source_ref", {})
            extraction = claim.get("extraction", {})
            review_state = claim.get("review", {})
            sequence = claim.get("sequence")
            if subject.get("glyph") != patch.get("glyph") or subject.get("unicode_codepoint") != cp:
                raise ValueError(f"Claim subject identity mismatch for {cp}")
            if source_ref.get("source_id") != SOURCE_ID or source_ref.get("content_sha256") != pdf_sha256:
                raise ValueError(f"Claim source provenance mismatch for {cp}")
            if source_ref.get("role") != "standard" or source_ref.get("source_url") != review.SOURCE_URL:
                raise ValueError(f"Claim source reference role/URL mismatch for {cp}")
            if claim.get("predicate") != "WORK:character_form.stroke_order":
                raise ValueError(f"Unexpected claim predicate for {cp}")
            if not isinstance(sequence, list) or claim.get("stroke_count") != len(sequence):
                raise ValueError(f"Stroke count/sequence length mismatch for {cp}")
            for expected_index, stroke in enumerate(sequence, 1):
                code = stroke.get("primary_feature_code")
                mapped = review.CODE_MAP.get(code)
                if stroke.get("index") != expected_index or mapped is None:
                    raise ValueError(f"Invalid primary stroke-feature sequence for {cp}")
                if stroke.get("feature_zh") != mapped["name_zh"] or stroke.get("feature_en") != mapped["name_en"]:
                    raise ValueError(f"Primary stroke-feature code/name mismatch for {cp}")
            if review_state.get("status") != "pending_human_review" or review_state.get("review_required") is not True:
                raise ValueError(f"GF0023 claim must remain pending human review for {cp}")
            if bool(review_state.get("visual_review_required")) != bool(extraction.get("visual_review_required")):
                raise ValueError(f"Visual-review state mismatch for {cp}")
            if extraction.get("method") not in {"pdftotext", "tesseract_ocr"}:
                raise ValueError(f"Unknown extraction method in claim for {cp}")
            if extraction.get("method") == "tesseract_ocr" and not review_state.get("visual_review_required"):
                raise ValueError(f"OCR-derived claim lacks visual-review requirement for {cp}")
            same = [item for item in claims if item.get("claim_id") == claim["claim_id"]]
            if len(same) > 1:
                raise ValueError(f"Duplicate GF0023 claim already exists for {cp}")
            if same:
                if same[0] != claim:
                    raise ValueError(f"Conflicting GF0023 claim already exists for {cp}")
                already_present += 1
            else:
                if patch.get("operation") != "add":
                    raise ValueError(f"Review delta expected an existing claim for {cp}, but none exists")
                claims.append(claim)
                added += 1
                modified_records.append(record)

    if len(seen_codepoints) != EXPECTED:
        raise ValueError(f"Expected {EXPECTED} unique delta records; found {len(seen_codepoints)}")
    if added + already_present != EXPECTED:
        raise ValueError("GF0023 application coverage accounting failed")

    # Validate all modified canonical character records before writing any files.
    if modified_records:
        import_cjk_character_corpus.validate_records(modified_records)

    corpus_manifest_path = corpus_root / "manifests" / "corpus_manifest.json"
    corpus_manifest = _load(corpus_manifest_path)
    sources = corpus_manifest.setdefault("sources", [])
    existing_sources = [s for s in sources if s.get("source_id") == SOURCE_ID]
    source_record = {
        "source_id": SOURCE_ID,
        "sha256": pdf_sha256,
        "license": "not_asserted",
        "standard": review.STANDARD,
        "url": review.SOURCE_URL,
        "attribution_required": True,
        "redistribution_permission": "not_verified",
        "legal_review_status": "not_assessed",
        "derived_record_license": "not_asserted",
        "notes": "Official-standard-derived primary stroke-feature claims; all claims pending human review. Five codes are not detailed stroke subtypes.",
    }
    if existing_sources:
        if len(existing_sources) != 1 or existing_sources[0] != source_record:
            raise ValueError("Conflicting GF0023 source provenance already exists in corpus manifest")
    else:
        sources.append(source_record)

    annotations = corpus_manifest.setdefault("derived_annotations", [])
    annotation_record = {
        "source_id": SOURCE_ID,
        "standard": review.STANDARD,
        "pdf_sha256": pdf_sha256,
        "claim_type": "standardized_primary_stroke_feature_sequence",
        "character_claim_count": EXPECTED,
        "review_status": "pending_human_review",
        "ocr_visual_review_required": summary.get("ocr_records_requiring_visual_review", 0),
        "canonical_character_identity_modified": False,
        "representation_limitations": [
            "The five codes identify primary stroke-feature classes only.",
            "No detailed subordinate stroke subtype or brush-performance behavior is inferred.",
        ],
    }
    existing_annotations = [a for a in annotations if a.get("source_id") == SOURCE_ID]
    if existing_annotations:
        if len(existing_annotations) != 1 or existing_annotations[0] != annotation_record:
            raise ValueError("Conflicting GF0023 annotation metadata already exists")
    else:
        annotations.append(annotation_record)

    # Write only after every target and provenance conflict has been checked.
    for shard_path, shard in shard_updates.items():
        _atomic_json(shard_path, shard)
    _atomic_json(corpus_manifest_path, corpus_manifest)

    # Full shard/index/manifest/schema validation. The index remains unchanged:
    # GF0023 enriches existing forms and adds no character identities.
    import_cjk_character_corpus.validate_corpus_files(corpus_root)

    result = {
        "status": "integrated_pending_human_review",
        "source_id": SOURCE_ID,
        "expected_characters": EXPECTED,
        "unique_characters_applied_or_present": len(seen_codepoints),
        "new_claims_added": added,
        "identical_claims_already_present": already_present,
        "target_shards": len(shard_updates),
        "canonical_index_modified": False,
        "canonical_manifest_updated": True,
        "schema_validation": "passed",
        "corpus_integrity_validation": "passed",
        "all_claims_pending_human_review": True,
        "ocr_records_requiring_visual_review": summary.get("ocr_records_requiring_visual_review", 0),
        "pdf_sha256": pdf_sha256,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review-dir", type=Path, required=True)
    parser.add_argument("--corpus-root", type=Path, default=Path("layer2_notation/character_corpus"))
    args = parser.parse_args()
    apply_review(args.review_dir, args.corpus_root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
