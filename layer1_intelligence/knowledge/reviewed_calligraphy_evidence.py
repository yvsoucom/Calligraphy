"""Exact-scope reviewed evidence application for calligraphy components and compound strokes.

Source ratings describe source suitability; they never promote claims. This module
only applies records whose exact glyph/script scope and explicit review gates match.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any


def _source_provenance(source: dict[str, Any]) -> dict[str, Any]:
    source_id = source["source_id"]
    return {
        "provenance_id": f"prov-source-{source_id}",
        "epistemic_status": "sourced",
        "source": source.get("publisher") or source.get("title") or source_id,
        "description": (
            f"{source.get('title', source_id)}. URL: {source['url']}. "
            f"Source suitability rating: {source.get('reliability_assessment', {}).get('overall_score', 'not rated')}/5 "
            f"for {source.get('reliability_assessment', {}).get('purpose', 'unspecified purpose')}. "
            "This rating does not verify an individual claim; claim locators and review scope are recorded in Layer 1."
        ),
    }


def apply_reviewed_component_evidence(
    score: dict[str, Any],
    records: list[dict[str, Any]],
    sources: list[dict[str, Any]],
    *,
    script_profile: str,
    character_form: str | None = None,
) -> dict[str, Any]:
    """Materialize exact-glyph component trees and ordered stroke refs.

    A record is eligible only when review_status=mapped_reviewed, verification_status
    =reviewed_exact_scope, script_profile matches exactly, and every stroke is
    mapped exactly once. No source rating can satisfy these gates.
    """
    source_by_id = {s.get("source_id"): s for s in sources if isinstance(s, dict)}
    record_by_key = {
        (r.get("glyph"), r.get("script_profile")): r
        for r in records if isinstance(r, dict)
    }
    applied_occurrences = 0
    applied_glyphs: set[str] = set()
    skipped: list[dict[str, str]] = []
    provenance = score.setdefault("provenance", [])
    known_provenance = {p.get("provenance_id") for p in provenance if isinstance(p, dict)}

    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                glyph = character.get("glyph")
                record = record_by_key.get((glyph, script_profile))
                if not record:
                    continue
                if (record.get("review_status") != "mapped_reviewed"
                        or record.get("verification_status") != "reviewed_exact_scope"
                        or not record.get("reviewer")
                        or not character_form
                        or record.get("character_form") != character_form):
                    skipped.append({"glyph": str(glyph), "reason": "record_not_reviewed_for_exact_scope"})
                    continue
                source_ids = record.get("source_refs", [])
                if not source_ids or any(source_id not in source_by_id for source_id in source_ids):
                    skipped.append({"glyph": str(glyph), "reason": "missing_registered_source"})
                    continue
                plan = character.get("stroke_plan", {})
                strokes = plan.get("strokes", []) if isinstance(plan, dict) else []
                if not strokes:
                    skipped.append({"glyph": str(glyph), "reason": "stroke_plan_unavailable"})
                    continue
                expected = list(range(1, len(strokes) + 1))
                mappings: dict[int, tuple[str, int]] = {}
                components = record.get("components", [])
                valid = bool(components)
                for component in components:
                    cid = component.get("component_id")
                    indices = component.get("stroke_indices")
                    if not isinstance(cid, str) or not isinstance(indices, list) or not indices:
                        valid = False
                        break
                    for local_index, global_index in enumerate(indices, start=1):
                        if (not isinstance(global_index, int) or isinstance(global_index, bool)
                                or global_index < 1 or global_index > len(strokes)
                                or global_index in mappings):
                            valid = False
                            break
                        mappings[global_index] = (cid, local_index)
                    if not valid:
                        break
                if not valid or sorted(mappings) != expected:
                    skipped.append({"glyph": str(glyph), "reason": "stroke_mapping_not_total_and_unique"})
                    continue

                id_map = {
                    item["component_id"]: f"{character['character_id']}:component:{item['component_id']}"
                    for item in components
                }
                typed_components = []
                for item in components:
                    typed = {
                        "component_id": id_map[item["component_id"]],
                        "glyph": item["glyph"],
                        "role": item.get("role", "structural_component"),
                        "decomposition_status": "verified_exact_glyph",
                        "origin": "sourced",
                        "stroke_refs": [
                            strokes[index - 1]["stroke_id"] for index in item["stroke_indices"]
                        ],
                        "source_refs": list(source_ids),
                        "provenance_refs": [f"prov-source-{sid}" for sid in source_ids],
                        "confidence": record.get("confidence", 1.0),
                        "notes": (
                            f"Reviewed exact-glyph {script_profile} component mapping; "
                            f"reviewed by {record['reviewer']}."
                        ),
                    }
                    if item.get("position"):
                        typed["position"] = item["position"]
                    if item.get("parent_component_id"):
                        typed["parent_component_id"] = id_map[item["parent_component_id"]]
                    if item.get("child_component_ids"):
                        typed["child_component_ids"] = [
                            id_map[cid] for cid in item["child_component_ids"]
                        ]
                    typed_components.append(typed)

                for source_id in source_ids:
                    prov = _source_provenance(source_by_id[source_id])
                    if prov["provenance_id"] not in known_provenance:
                        provenance.append(prov)
                        known_provenance.add(prov["provenance_id"])
                character["components"] = typed_components
                attributes = character.setdefault("information", {}).setdefault("attributes", {})
                attributes["character_component_structure"] = {
                    "status": "REVIEWED_EXACT_GLYPH",
                    "evidence_record_id": record.get("record_id"),
                    "review_status": record["review_status"],
                    "verification_status": record["verification_status"],
                    "reviewer": record["reviewer"],
                    "source_refs": list(source_ids),
                    "provenance_refs": [f"prov-source-{sid}" for sid in source_ids],
                    "review_required": False,
                }
                applied_occurrences += 1
                applied_glyphs.add(glyph)

    return {
        "reviewed_evidence_available": bool(records),
        "applied_occurrences": applied_occurrences,
        "applied_glyphs": sorted(applied_glyphs),
        "skipped": skipped,
        "policy": "Only exact glyph/script records with explicit reviewed status and total unique stroke mappings are materialized; source ratings alone never promote records.",
    }


def apply_reviewed_compound_stroke_evidence(
    score: dict[str, Any],
    records: list[dict[str, Any]],
    *,
    script_profile: str,
    character_form: str | None = None,
) -> dict[str, Any]:
    """Apply exact glyph/script/form/stroke compound constituent evidence only."""
    by_key = {
        (r.get("glyph"), r.get("script_profile"), r.get("stroke_index")): r
        for r in records if isinstance(r, dict)
    }
    applied = 0
    unresolved_records = 0
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                plan = character.get("stroke_plan", {})
                for stroke in plan.get("strokes", []) if isinstance(plan, dict) else []:
                    record = by_key.get((character.get("glyph"), script_profile, stroke.get("stroke_index")))
                    if not record:
                        continue
                    constituents = record.get("constituent_ids")
                    if (record.get("review_status") != "mapped_reviewed"
                            or record.get("verification_status") != "reviewed_exact_scope"
                            or not record.get("reviewer")
                            or not character_form
                            or record.get("character_form") != character_form
                            or not record.get("source_refs")
                            or not isinstance(constituents, list) or not constituents
                            or any(not isinstance(x, str) or not x for x in constituents)):
                        unresolved_records += 1
                        continue
                    stroke["component_stroke_ids"] = list(constituents)
                    stroke["compound_stroke_structure"] = {
                        "status": "CONSTITUENT_SEQUENCE_AUTHORED",
                        "constituent_stroke_ids": list(constituents),
                        "sequence_order": "explicit_order",
                        "review_required": False,
                        "authoring_origin": "reviewed_source_evidence",
                        "source_refs": list(record["source_refs"]),
                    }
                    applied += 1
    return {
        "reviewed_compound_records_applied": applied,
        "compound_records_rejected_or_incomplete": unresolved_records,
        "policy": "Compound constituents are applied only from reviewed exact-glyph/script/stroke records; taxonomy labels and component-tree evidence are not sufficient.",
    }
