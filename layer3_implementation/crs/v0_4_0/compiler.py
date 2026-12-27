# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
"""Compile CWSR v1.2.1 into the CRS v0.4.0 Character Realization Plan contract.

This first implementation preserves source identity and semantic traceability. It
intentionally does not infer stroke paths, brush trajectories, or executable
spatial constraints from stroke-family labels.
"""
from __future__ import annotations
import hashlib
import json
from typing import Any

COMPILER_NAME = "cwsr-v1.2.1-to-crs-crp"
COMPILER_VERSION = "0.4.0"

def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")

def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()

def _id(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value

def compile_cwsr_to_crp(score: dict) -> dict:
    """Create a deterministic CRP without copying execution geometry from Layer 2."""
    if not isinstance(score, dict) or score.get("schema_id") != "cwsr.calligraphy_score":
        raise ValueError("expected a CWSR calligraphy score object")
    if score.get("schema_version") != "1.2.1":
        raise ValueError("only CWSR schema version 1.2.1 is supported")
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
                for stroke in source_strokes:
                    stroke_id = _id(stroke.get("stroke_id"), "stroke_id")
                    source_info = stroke.get("information") or {}
                    source_refs = source_info.get("provenance_refs", [])
                    stroke_provenance = next((ref for ref in source_refs if ref in evidence_ids), "prov:cwsr-source")
                    strokes.append({"stroke_id": stroke_id, "source_event_ref": stroke_id,
                                    "status": "UNRESOLVED", "provenance_ref": stroke_provenance})
                    unresolved_strokes += 1
                characters.append({
                    "character_id": char_id, "source_event_ref": char_id, "target_frame_id": char_frame,
                    "status": "PARTIALLY_RESOLVED", "strokes": strokes,
                    "unresolved_reasons": ["No target stroke trajectories or brush geometry are authored in the geometry-free Layer-2 score."]
                                   if strokes else ["No stroke plan is authored for this character."],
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
        {"kind": "PLAN", "identity": plan_id, "revision": "0.4.0-review-1"}
    ]
    for item in source_provenance:
        if isinstance(item, dict) and isinstance(item.get("provenance_id"), str):
            identities.append({"kind": "EVIDENCE", "identity": item["provenance_id"],
                               "revision": str(item.get("epistemic_status", "unknown"))})
    identities.append({"kind": "EVIDENCE", "identity": "prov:cwsr-source", "revision": "1"})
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
        "plan_version": "0.4.0-review-1",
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
                "message": f"{unresolved_strokes} source stroke units have no target trajectory in the geometry-free score; no paths were synthesized.",
                "source_refs": [score_id]
            }]
        }
    }
