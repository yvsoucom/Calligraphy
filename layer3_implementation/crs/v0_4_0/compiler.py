# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
"""Compile CWSR v1.2.1/v1.2.2 into the CRS v0.4.0 Character Realization Plan contract.

This first implementation preserves source identity and semantic traceability. It
intentionally does not infer stroke paths, brush trajectories, or executable
spatial constraints from stroke-family labels.
"""
from __future__ import annotations
import hashlib
import json
from typing import Any
from .knowledge_adapter import load_repository_knowledge

COMPILER_NAME = "cwsr-v1.2.x-to-crs-crp"
COMPILER_VERSION = "0.4.2"

def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")

def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()

def _id(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value

def compile_cwsr_to_crp(score: dict, knowledge_bundle: dict | None = None) -> dict:
    """Compile the score plus evidence-backed local knowledge into a deterministic CRP."""
    knowledge = knowledge_bundle if knowledge_bundle is not None else load_repository_knowledge()
    if not isinstance(score, dict) or score.get("schema_id") != "cwsr.calligraphy_score":
        raise ValueError("expected a CWSR calligraphy score object")
    if score.get("schema_version") not in {"1.2.1", "1.2.2"}:
        raise ValueError("only CWSR schema versions 1.2.1 and 1.2.2 are supported")
    score_id = _id(score.get("score_id"), "score_id")
    score_hash = sha256_json(score)
    work = score.get("work")
    if not isinstance(work, dict):
        raise ValueError("work must be an object")
    pages = work.get("pages")
    if not isinstance(pages, list) or not pages:
        raise ValueError("work.pages must be a non-empty array")

    frames, characters, constraints, relations = [], [], [], []
    unresolved_strokes = 0
    unresolved_target_strokes = 0
    unresolved_component_memberships = 0
    primary_feature_strokes = 0
    geometry_strokes = 0
    compound_strokes = 0
    decomposition_fallbacks = 0
    decomposition_candidates = 0
    source_provenance = score.get("provenance", [])
    evidence_ids = {p.get("provenance_id") for p in source_provenance if isinstance(p, dict) and isinstance(p.get("provenance_id"), str)}
    evidence_ids.add("prov:cwsr-source")
    for page_index, page in enumerate(pages, 1):
        page_id = _id(page.get("page_id"), "page_id")
        page_frame = f"frame:{page_id}:page"
        layout_frame = f"frame:{page_id}:layout"
        frames.extend([
            {"frame_id": page_frame, "kind": "PAGE", "origin": "upper_left", "x_axis": "right", "y_axis": "down", "units": "profile_unit"},
            {"frame_id": layout_frame, "kind": "LAYOUT", "parent_frame_id": page_frame, "origin": "upper_left", "x_axis": "right", "y_axis": "down", "units": "relative_unit"}
        ])
        lines = page.get("lines", [])
        if not isinstance(lines, list):
            raise ValueError(f"{page_id}.lines must be an array")
        for line_index, line in enumerate(lines, 1):
            line_id = _id(line.get("line_id"), "line_id")
            line_frame = f"frame:{line_id}:line"
            frames.append({"frame_id": line_frame, "kind": "LINE", "parent_frame_id": layout_frame,
                           "origin": "upper_left", "x_axis": "right", "y_axis": "down", "units": "relative_unit"})
            chars = line.get("characters", [])
            if not isinstance(chars, list):
                raise ValueError(f"{line_id}.characters must be an array")
            for char_index, char in enumerate(chars, 1):
                char_id = _id(char.get("character_id"), "character_id")
                glyph = _id(char.get("glyph"), f"{char_id}.glyph")
                char_frame = f"frame:{char_id}:character"
                frames.append({"frame_id": char_frame, "kind": "CHARACTER", "parent_frame_id": line_frame,
                               "origin": "upper_left", "x_axis": "right", "y_axis": "down", "units": "relative_unit"})
                stroke_plan = char.get("stroke_plan") or {}
                source_strokes = stroke_plan.get("strokes", [])
                if not isinstance(source_strokes, list):
                    raise ValueError(f"{char_id}.stroke_plan.strokes must be an array")
                strokes = []
                glyph_geometry = knowledge.get("stroke_geometry", {}).get(glyph, {})
                geometry_by_index = {item["stroke_index"]: item for item in glyph_geometry.get("strokes", [])}
                compound_by_index = knowledge.get("compound_stroke_types", {}).get(glyph, {})
                for stroke in source_strokes:
                    stroke_id = _id(stroke.get("stroke_id"), "stroke_id")
                    stroke_index = int(stroke.get("stroke_index", len(strokes) + 1))
                    source_info = stroke.get("information") or {}
                    attributes = source_info.get("attributes") or {}
                    source_refs = source_info.get("provenance_refs", [])
                    stroke_provenance = next((ref for ref in source_refs if ref in evidence_ids), "prov:cwsr-source")
                    compound = compound_by_index.get(str(stroke_index), compound_by_index.get(stroke_index))
                    primary_name = attributes.get("primary_feature_name_zh")
                    primary_feature = attributes.get("primary_feature")
                    geometry_item = geometry_by_index.get(stroke_index)
                    classification = {"level": "UNCLASSIFIED", "status": "UNRESOLVED"}
                    stroke_status = "UNRESOLVED"
                    if isinstance(compound, dict) and compound.get("concept_id"):
                        classification = {"level": "COMPOUND_TYPE", "status": compound.get("status", "REVIEWED"),
                            "name_zh": compound.get("name_zh"), "name_en": compound.get("name_en"),
                            "concept_id": compound["concept_id"], "source_id": compound.get("source_id"),
                            "source_locator": compound.get("source_locator"), "confidence": compound.get("confidence")}
                        classification = {k:v for k,v in classification.items() if v is not None}
                        compound_strokes += 1
                        stroke_status = "PARTIALLY_RESOLVED"
                    elif primary_name and attributes.get("source_id"):
                        classification = {"level": "PRIMARY_FEATURE", "status": attributes.get("evidence_status", "SOURCED"),
                            "name_zh": primary_name, "concept_id": stroke.get("stroke_type_concept_id"),
                            "source_id": attributes.get("source_id"), "source_locator": attributes.get("source_locator"),
                            "confidence": attributes.get("confidence")}
                        classification = {k:v for k,v in classification.items() if v is not None}
                        primary_feature_strokes += 1
                        stroke_status = "PARTIALLY_RESOLVED"
                    elif geometry_item:
                        classification = {"level": "GEOMETRY_ONLY", "status": "SOURCED",
                            "source_id": glyph_geometry.get("source_id"),
                            "source_locator": glyph_geometry.get("source_locator")}
                        classification = {k:v for k,v in classification.items() if v is not None}
                        stroke_status = "PARTIALLY_RESOLVED"
                    geometry = None
                    if geometry_item:
                        geometry = {
                            "source_kind": glyph_geometry.get("source_kind", "FONT_DERIVED_CENTERLINE"),
                            "coordinate_frame": char_frame, "source_id": glyph_geometry.get("source_id"),
                            "source_locator": glyph_geometry.get("source_locator"),
                            "source_blob_sha": glyph_geometry.get("source_blob_sha"),
                            "license": glyph_geometry.get("license"),
                            "not_brush_execution": bool(glyph_geometry.get("not_brush_execution", True)),
                            "grid_systems": glyph_geometry.get("grid_systems", ["JIUGONGGE", "MIZIGE"]),
                            "start": geometry_item["start"], "middle": geometry_item["middle"], "end": geometry_item["end"]
                        }
                        geometry_strokes += 1
                        stroke_status = "PARTIALLY_RESOLVED"
                    if stroke_status == "UNRESOLVED":
                        unresolved_strokes += 1
                    # A source label or font-derived landmark is not a solved CRS
                    # realization. Require reviewed compound type and non-font
                    # calligraphic geometry before a stroke is score-instance-ready.
                    membership_source = stroke.get("component_membership")
                    membership_source = membership_source if isinstance(membership_source, dict) else {}
                    membership = {
                        "status": membership_source.get("status", "UNRESOLVED"),
                        "component_id": membership_source.get("component_id"),
                        "component_sequence_index": membership_source.get("component_sequence_index", stroke.get("component_sequence_index")),
                        "character_sequence_index": membership_source.get("character_sequence_index", stroke.get("character_sequence_index", stroke_index)),
                        "review_required": membership_source.get("review_required", True),
                        "source_refs": list(membership_source.get("source_refs", stroke.get("source_refs", []))),
                        "provenance_refs": list(membership_source.get("provenance_refs", [])),
                    }
                    if membership_source.get("reason"):
                        membership["reason"] = membership_source["reason"]
                    membership_ready = (
                        membership.get("status") == "ASSIGNED"
                        and isinstance(membership.get("component_id"), str)
                        and bool(membership.get("component_id"))
                        and isinstance(membership.get("component_sequence_index"), int)
                        and isinstance(membership.get("character_sequence_index"), int)
                        and membership.get("review_required") is False
                    )
                    if not membership_ready:
                        unresolved_component_memberships += 1
                    if not (
                        classification.get("level") == "COMPOUND_TYPE"
                        and classification.get("status") == "REVIEWED"
                        and geometry is not None
                        and geometry.get("source_kind") in {
                            "CALLIGRAPHIC_EXEMPLAR",
                            "REVIEWED_RELATIVE_DESCRIPTION",
                        }
                        and membership_ready
                    ):
                        unresolved_target_strokes += 1
                    stroke_record = {"stroke_id": stroke_id, "source_event_ref": stroke_id,
                        "status": stroke_status, "provenance_ref": stroke_provenance,
                        "classification": classification,
                        "component_membership": membership,
                        "character_sequence_index": stroke.get("character_sequence_index", stroke_index),
                        "component_sequence_index": stroke.get("component_sequence_index")}
                    if stroke.get("stroke_type_concept_id"):
                        stroke_record["stroke_type_concept_id"] = stroke["stroke_type_concept_id"]
                    if geometry:
                        stroke_record["geometry"] = geometry
                    strokes.append(stroke_record)

                decomposition = knowledge.get("character_decompositions", {}).get(glyph)
                component_records = []
                if isinstance(decomposition, dict) and decomposition.get("components"):
                    decomposition_candidates += 1
                    source_status = decomposition.get("structure_status", "SOURCE_DECOMPOSITION_CANDIDATE")
                    source_ref = decomposition.get("provenance_ref", "prov:cwsr-source")
                    source_id = decomposition.get("source_id")
                    source_locator = decomposition.get("source_locator")
                    source_license = decomposition.get("license")
                    def add_component(node, component_id, role, position=None):
                        child_nodes = node.get("components", []) if isinstance(node, dict) else []
                        child_ids = [component_id + ":" + str(i) for i in range(1, len(child_nodes)+1)]
                        record = {"component_id": component_id, "source_event_ref": char_id,
                            "status": "PARTIALLY_RESOLVED", "glyph": node.get("glyph") if isinstance(node, dict) else str(node),
                            "role": role, "structure_status": source_status, "review_required": True,
                            "source_id": source_id, "source_locator": source_locator, "license": source_license,
                            "provenance_ref": source_ref}
                        if position:
                            record["position"] = position
                        if isinstance(node, dict) and node.get("operator"):
                            record["structure_operator"] = node["operator"]
                        if child_ids:
                            record["child_component_ids"] = child_ids
                        component_records.append(record)
                        for child_index, child in enumerate(child_nodes):
                            op = node.get("operator", "")
                            positions = {"a": ["left-to-right", "right-of"], "d": ["top-to-bottom", "below"],
                                "d/t": ["top-to-bottom-touching", "below-touching"], "stl": ["outer-enclosure", "inside-enclosure"],
                                "wtl": ["containing-main-form", "within-top-left"], "lock": ["interlocked-primary", "interlocked-secondary"],
                                "rd": ["repeated-downward", "repeated-downward"]}.get(op, ["component-part", "component-part"])
                            child_id = child_ids[child_index]
                            child_role = "intermediate_decomposition" if isinstance(child, dict) and child.get("components") else "structural_component"
                            add_component(child, child_id, child_role, positions[min(child_index, len(positions)-1)])
                    root_node = {"glyph": glyph, "operator": decomposition.get("operator"), "components": decomposition["components"]}
                    add_component(root_node, char_id + ":component:root", "decomposition_root")
                else:
                    decomposition_fallbacks += 1
                    component_records.append({"component_id": f"{char_id}:component:whole-glyph",
                        "source_event_ref": char_id, "status": "PARTIALLY_RESOLVED", "glyph": glyph,
                        "role": "whole_glyph_fallback", "structure_status": "WHOLE_GLYPH_FALLBACK",
                        "provenance_ref": "prov:cwsr-source"})
                characters.append({
                    "character_id": char_id, "source_event_ref": char_id, "target_frame_id": char_frame,
                    "status": "PARTIALLY_RESOLVED", "components": component_records, "strokes": strokes,
                    "unresolved_reasons": (["Exact-glyph component decomposition requires a reviewed IDS or character-study record."]
                        if decomposition is None else []) + (["One or more stroke classifications or landmarks still require evidence."]
                        if unresolved_strokes else []),
                    "provenance_ref": "prov-user-authored-text" if "prov-user-authored-text" in evidence_ids else "prov:cwsr-source"
                })

            line_layout = line.get("layout") or {}
            spacing = line_layout.get("spacing") or {}
            char_gap = spacing.get("character_gap")
            if isinstance(char_gap, (int, float)) and not isinstance(char_gap, bool):
                char_frames = [f"frame:{c['character_id']}:character" for c in chars]
                for gap_index, (left, right) in enumerate(zip(char_frames, char_frames[1:]), 1):
                    relation = {
                        "relation_id": f"relation:{line_id}:character-spacing:{gap_index}",
                        "kind": "spacing",
                        "operands": [
                            {"operand_id": f"operand:{line_id}:{gap_index}:left", "kind": "FRAME", "reference_id": left, "frame_id": line_frame},
                            {"operand_id": f"operand:{line_id}:{gap_index}:right", "kind": "FRAME", "reference_id": right, "frame_id": line_frame}
                        ],
                        "frame_id": line_frame, "value": char_gap, "units": "relative_unit"
                    }
                    relations.append(relation)
                    constraints.append({"constraint_id": f"constraint:{line_id}:character-spacing:{gap_index}",
                        "scope_id": line_frame, "relation": relation,
                        "epistemic_status": "PROFILE_CONFIGURED" if line_layout.get("origin") == "composer_default" else "AUTHORED"})

        for gap_index, (left_line, right_line) in enumerate(zip(lines, lines[1:]), 1):
            left_layout = left_line.get("layout") or {}
            line_gap = (left_layout.get("spacing") or {}).get("line_gap")
            if isinstance(line_gap, (int, float)) and not isinstance(line_gap, bool):
                left_frame = f"frame:{left_line['line_id']}:line"
                right_frame = f"frame:{right_line['line_id']}:line"
                relation = {
                    "relation_id": f"relation:{page_id}:line-spacing:{gap_index}", "kind": "spacing",
                    "operands": [
                        {"operand_id": f"operand:{page_id}:{gap_index}:left", "kind": "FRAME", "reference_id": left_frame, "frame_id": layout_frame},
                        {"operand_id": f"operand:{page_id}:{gap_index}:right", "kind": "FRAME", "reference_id": right_frame, "frame_id": layout_frame}
                    ],
                    "frame_id": layout_frame, "value": line_gap, "units": "relative_unit"
                }
                relations.append(relation)
                constraints.append({"constraint_id": f"constraint:{page_id}:line-spacing:{gap_index}",
                    "scope_id": f"frame:{page_id}:page", "relation": relation,
                    "epistemic_status": "PROFILE_CONFIGURED" if left_layout.get("origin") == "composer_default" else "AUTHORED"})

    plan_id = f"crp:{score_id}:0.4.0"
    identities = [
        {"kind": "SOURCE_SCORE", "identity": score_id, "revision": str(score.get("score_version", "unknown")),
         "uri": "layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_v1.2.1.geometry_free_candidate.json",
         "sha256": score_hash},
        {"kind": "ALGORITHM", "identity": COMPILER_NAME, "revision": COMPILER_VERSION},
        {"kind": "PLAN", "identity": plan_id, "revision": "0.4.1-review-1"}
    ]
    for item in source_provenance:
        if isinstance(item, dict) and isinstance(item.get("provenance_id"), str):
            identities.append({"kind": "EVIDENCE", "identity": item["provenance_id"],
                               "revision": str(item.get("epistemic_status", "unknown"))})
    identities.append({"kind": "EVIDENCE", "identity": "prov:cwsr-source", "revision": "1"})
    if knowledge.get("character_decompositions"):
        identities.append({"kind": "EVIDENCE", "identity": "prov:knowledge-cjk-decomp-mit",
            "revision": "c29b391fd6267e7a3541387e03a3dd60b1cd34d1",
            "uri": "https://github.com/amake/cjk-decomp/blob/c29b391fd6267e7a3541387e03a3dd60b1cd34d1/cjk-decomp.txt"})
    taxonomy = score.get("taxonomy_versions") or {}
    if taxonomy.get("taxonomy_manifest_version"):
        identities.append({"kind": "TAXONOMY", "identity": "taxonomy:manifest",
                           "revision": str(taxonomy["taxonomy_manifest_version"])})
    for domain, version in (taxonomy.get("domains") or {}).items():
        identities.append({"kind": "TAXONOMY", "identity": f"taxonomy:{domain}",
                           "revision": str(version)})
    return {
        "crs_schema_id": "crs.realization_specification",
        "crs_schema_version": "0.4.0",
        "plan_id": plan_id,
        "plan_version": "0.4.1-review-1",
        "source_score_ref": score_id,
        "status": "PARTIALLY_RESOLVED",
        "frames": frames,
        "transforms": [],
        "constraints": constraints,
        "characters": characters,
        "relations": relations,
        "provenance": {
            "record_id": f"prov-record:{plan_id}",
"identities": identities,
            "activities": [{
                "activity_id": f"activity:compile:{plan_id}",
                "algorithm": {"kind": "ALGORITHM", "identity": COMPILER_NAME, "revision": COMPILER_VERSION},
                "parent_refs": [score_id], "output_refs": [plan_id]
            }]
        },
        "uncertainty": {
            "unresolved_constraint_ids": [],
            "alternative_groups": [],
            "diagnostics": [{
                "diagnostic_id": "diag:stroke-geometry-unresolved",
                "severity": "WARNING",
                "code": "STROKE_GEOMETRY_NOT_AUTHORED",
                "message": f"{unresolved_strokes} strokes lack any source classification; {unresolved_target_strokes} strokes remain unresolved for CRS score-instance generation, including {unresolved_component_memberships} with unresolved component membership. {primary_feature_strokes} have only primary-feature labels, {compound_strokes} have compound labels, and {geometry_strokes} have source geometry landmarks. Font-derived landmarks do not count as calligraphic realization geometry. {decomposition_fallbacks} character occurrences use whole-glyph fallback pending exact decomposition.",
                "source_refs": [score_id]
            }, {"diagnostic_id": "diag:character-decomposition-pending", "severity": "WARNING",
                "code": "EXACT_GLYPH_DECOMPOSITION_PENDING",
                "message": f"{decomposition_candidates} character occurrences have only sourced pictorial decomposition candidates pending exact-glyph/script review; {decomposition_fallbacks} have no component candidate.",
                "source_refs": [score_id]},
                {"diagnostic_id": "diag:score-instance-generation-blocked", "severity": "ERROR",
                "code": "CRS_SCORE_INSTANCE_BLOCKED_UNRESOLVED_STROKES",
                "message": f"CRS score-instance generation is blocked: {unresolved_target_strokes} stroke records do not yet have both reviewed compound classification and calligraphic (non-font-derived) relative geometry.",
                "source_refs": [score_id]}]
        }
    }


def assert_score_instance_ready(plan: dict) -> None:
    """Fail closed unless every stroke has reviewed type and calligraphic geometry."""
    unresolved = []
    for character in plan.get("characters", []):
        for stroke in character.get("strokes", []):
            classification = stroke.get("classification") or {}
            geometry = stroke.get("geometry") or {}
            ready = (
                stroke.get("status") == "RESOLVED"
                and classification.get("level") == "COMPOUND_TYPE"
                and classification.get("status") == "REVIEWED"
                and geometry.get("source_kind") in {
                    "CALLIGRAPHIC_EXEMPLAR",
                    "REVIEWED_RELATIVE_DESCRIPTION",
                }
                and all(key in geometry for key in ("start", "middle", "end"))
                and (stroke.get("component_membership") or {}).get("status") == "ASSIGNED"
                and isinstance((stroke.get("component_membership") or {}).get("component_id"), str)
                and isinstance((stroke.get("component_membership") or {}).get("component_sequence_index"), int)
                and isinstance(stroke.get("character_sequence_index"), int)
                and (stroke.get("component_membership") or {}).get("review_required") is False
            )
            if not ready:
                unresolved.append(stroke.get("stroke_id", "<unknown>"))
    if unresolved:
        raise ValueError(
            f"CRS score-instance generation blocked: {len(unresolved)} unresolved "
            f"stroke(s); first unresolved IDs: {', '.join(unresolved[:10])}"
        )
