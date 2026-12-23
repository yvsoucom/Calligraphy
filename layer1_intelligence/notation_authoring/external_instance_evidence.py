"""Validate reviewed external claims for provisional Layer-2 score instances.

External evidence is never written into the trusted Layer-1 corpus by this module.
It can fill a missing character stroke plan only when a human-reviewed, structured
claim supplies an exact glyph sequence, source URL, locator and applicable scope.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import hashlib
import json
from typing import Any
from urllib.parse import urlparse

FEATURES = {
    1: ("heng", "横", "cwsr.work.stroke.family.horizontal"),
    2: ("shu", "竖", "cwsr.work.stroke.family.vertical"),
    3: ("pie", "撇", "cwsr.work.stroke.family.left_falling"),
    4: ("dian", "点", "cwsr.work.stroke.family.dot"),
    5: ("zhe", "折", "cwsr.work.stroke.family.turning"),
}


def _valid_http_url(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    parsed = urlparse(value.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def validate_external_character_evidence(
    record: dict[str, Any], *, script_profile: str
) -> list[str]:
    """Return validation errors; a search hit or snippet alone is never eligible."""
    errors: list[str] = []
    glyph = record.get("glyph")
    if not isinstance(glyph, str) or len(glyph) != 1 or glyph.isspace():
        errors.append("glyph must be exactly one non-whitespace character")
    if record.get("script") != script_profile:
        errors.append("script must exactly match the requested script profile")
    for key in ("jurisdiction", "character_form"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            errors.append(f"{key} is required to establish applicability")
    source = record.get("source")
    if not isinstance(source, dict):
        source = {}
        errors.append("source metadata is required")
    if not isinstance(source.get("title"), str) or not source["title"].strip():
        errors.append("source.title is required")
    if not _valid_http_url(source.get("url")):
        errors.append("source.url must be an absolute HTTP(S) URL")
    if not isinstance(source.get("locator"), str) or not source["locator"].strip():
        errors.append("source.locator is required")
    claim = record.get("evidence_claim")
    if not isinstance(claim, dict):
        claim = {}
        errors.append("evidence_claim is required")
    if claim.get("review_status") != "reviewed":
        errors.append("external evidence must have claim-level review_status='reviewed'")
    for key in ("claim", "evidence_text", "reviewer", "reviewed_at"):
        if not isinstance(claim.get(key), str) or not claim[key].strip():
            errors.append(f"evidence_claim.{key} is required")
    if record.get("rights_status") == "blocked":
        errors.append("rights-blocked evidence cannot be used in a score instance")
    count = record.get("stroke_count")
    codes = record.get("sequence_codes")
    if not isinstance(count, int) or isinstance(count, bool) or count < 1:
        errors.append("stroke_count must be a positive integer")
    if not isinstance(codes, list) or not codes:
        errors.append("sequence_codes must be a non-empty array")
    elif any(type(code) is not int or code not in FEATURES for code in codes):
        errors.append("sequence_codes may contain only integer primary-feature codes 1-5")
    elif isinstance(count, int) and count != len(codes):
        errors.append("stroke_count must equal the sequence_codes length")
    return errors


def apply_provisional_external_evidence(
    score: dict[str, Any],
    records: list[dict[str, Any]] | None,
    *,
    script_profile: str,
) -> dict[str, Any]:
    """Add reviewed-but-unpromoted external sequences to otherwise unresolved glyphs."""
    report: dict[str, Any] = {
        "status": "not_supplied" if not records else "processed",
        "candidate_count": len(records or []),
        "applied_count": 0,
        "rejected": [],
        "policy": (
            "Only claim-level reviewed structured evidence is eligible. External evidence "
            "remains provisional and is not ingested into Layer-1 knowledge. Existing stroke "
            "plans and reviewed local knowledge take precedence."
        ),
    }
    if not records:
        return report

    glyph_records: dict[str, list[dict[str, Any]]] = {}
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            report["rejected"].append({"index": index, "errors": ["record must be an object"]})
            continue
        errors = validate_external_character_evidence(record, script_profile=script_profile)
        if errors:
            report["rejected"].append({"glyph": record.get("glyph"), "errors": errors})
            continue
        glyph_records.setdefault(record["glyph"], []).append(record)

    for glyph, matches in glyph_records.items():
        signatures = {tuple(item["sequence_codes"]) for item in matches}
        if len(signatures) != 1:
            report["rejected"].append({
                "glyph": glyph,
                "errors": ["conflicting external sequences; no candidate was selected"],
            })
            continue
        record = matches[0]
        source = record["source"]
        claim = record["evidence_claim"]
        source_key = source["url"] + "|" + source["locator"]
        source_id = "external-" + hashlib.sha256(source_key.encode("utf-8")).hexdigest()[:16]
        provenance_id = "prov-" + source_id
        if not any(item.get("provenance_id") == provenance_id
                   for item in score.setdefault("provenance", [])):
            score["provenance"].append({
                "provenance_id": provenance_id,
                "epistemic_status": "sourced",
                "source": source["title"],
                "description": (
                    "Externally retrieved, claim-level reviewed evidence used provisionally "
                    "for this score instance only. It has not been promoted to trusted Layer-1 "
                    "knowledge and requires separate source/scope review for promotion."
                ),
                "retrieved_at": source.get("accessed_at") or claim["reviewed_at"],
                "description": (
                    "Externally retrieved, claim-level reviewed evidence used provisionally "
                    "for this score instance only. It has not been promoted to trusted Layer-1 "
                    "knowledge. Source URL: " + source["url"] + "; locator: " + source["locator"]
                ),
            })
        applied_here = False
        for page in score.get("work", {}).get("pages", []):
            for line in page.get("lines", []):
                for character in line.get("characters", []):
                    if character.get("glyph") != glyph or character.get("stroke_plan"):
                        continue
                    strokes = []
                    for stroke_index, code in enumerate(record["sequence_codes"], start=1):
                        feature, name_zh, concept_id = FEATURES[code]
                        strokes.append({
                            "stroke_id": f"{character['character_id']}-stroke-{stroke_index}",
                            "stroke_index": stroke_index,
                            "stroke_type_concept_id": concept_id,
                            "rhythm": {},
                            "performance": {},
                            "information": {
                                "epistemic_status": "sourced",
                                "notes": "Provisional external primary-feature evidence; detailed stroke subtype and brush execution are not supplied.",
                                "attributes": {
                                    "primary_feature_code": code,
                                    "primary_feature": feature,
                                    "primary_feature_name_zh": name_zh,
                                    "external_evidence_status": "reviewed_unpromoted",
                                    "reviewer": claim["reviewer"],
                                    "reviewed_at": claim["reviewed_at"],
                                    "character_form": record["character_form"],
                                    "jurisdiction": record["jurisdiction"],
                                },
                                "source_refs": [source_id],
                                "provenance_refs": [provenance_id],
                            },
                            "source_refs": [source_id],
                        })
                    character["stroke_plan"] = {
                        "plan_status": "complete",
                        "detail_level": "primary_feature",
                        "authoring": {"origin": "external_source_derived_provisional"},
                        "source_refs": [source_id],
                        "strokes": strokes,
                    }
                    applied_here = True
        if applied_here:
            report["applied_count"] += 1
    return report
