"""Resolve explicit reviewed findings into formal CWSR taxonomy annotations.

No semantic concept is inferred from prose. A knowledge record must carry an
explicit taxonomy_annotation with a canonical concept_id and typed value.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

from typing import Any

try:
    from layer2_notation.notation_system.validation.taxonomy_loader import (\n        build_portable_concept_reference, load_all_domain_taxonomies,\n    )
except ImportError:
    from taxonomy_loader import build_portable_concept_reference, load_all_domain_taxonomies


SCOPE_ALIASES = {"whole_artwork": "whole_work"}


def _score_nodes(score: dict[str, Any]) -> dict[str, dict[str, Any]]:
    nodes: dict[str, dict[str, Any]] = {}

    def visit(node: dict[str, Any], id_key: str, child_key: str | None = None) -> None:
        identifier = node.get(id_key)
        if isinstance(identifier, str):
            nodes[identifier] = node
        if child_key:
            child_config = {
                "pages": ("page_id", "lines"),
                "lines": ("line_id", "characters"),
                "characters": ("character_id", None),
            }
            for child in node.get(child_key, []):
                if isinstance(child, dict):
                    visit(child, *child_config[child_key])
        if id_key == "character_id":
            plan = node.get("stroke_plan", {})
            for stroke in plan.get("strokes", []) if isinstance(plan, dict) else []:
                if isinstance(stroke, dict) and isinstance(stroke.get("stroke_id"), str):
                    nodes[stroke["stroke_id"]] = stroke

    visit(score["work"], "work_id", "pages")
    return nodes


def apply_explicit_taxonomy_annotations(
    score: dict[str, Any],
    findings: list[dict[str, Any]],
    *,
    provenance_by_finding: dict[str, str] | None = None,
    taxonomies: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Apply only explicit concept mappings whose domain and scope are valid."""
    taxonomies = taxonomies if taxonomies is not None else load_all_domain_taxonomies()
    concepts = {
        concept["id"]: (domain, concept)
        for domain, payload in taxonomies.items()
        for concept in payload.get("concepts", [])
    }
    nodes = _score_nodes(score)
    provenance_by_finding = provenance_by_finding or {}
    applied: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []

    for finding in findings:
        finding_id = str(finding.get("finding_id") or "finding")
        mapping = finding.get("taxonomy_annotation")
        if not isinstance(mapping, dict):
            continue
        node_id = finding.get("node_id")
        node = nodes.get(node_id)
        if node is None:
            skipped.append({"finding_id": finding_id, "reason": "unknown_score_node"})
            continue
        domain = str(finding.get("domain", "")).upper()
        concept_id = mapping.get("concept_id")
        resolved = concepts.get(concept_id)
        if resolved is None:
            skipped.append({"finding_id": finding_id, "reason": "unknown_taxonomy_concept", "concept_id": concept_id})
            continue
        concept_domain, concept = resolved
        concept_ref = build_portable_concept_reference(
            concept_domain, concept, str(taxonomies[concept_domain]["taxonomy_version"])
        )
        if concept_domain != domain or concept.get("domain") != domain:
            skipped.append({"finding_id": finding_id, "reason": "wrong_taxonomy_domain", "concept_id": concept_id})
            continue
        scope = SCOPE_ALIASES.get(str(finding.get("scope")), str(finding.get("scope")))
        if scope not in concept.get("scope", []):
            skipped.append({"finding_id": finding_id, "reason": "concept_not_valid_at_scope", "concept_id": concept_id, "concept_ref": concept_ref, "scope": scope})
            continue
        if concept.get("status") == "REJECTED":
            skipped.append({"finding_id": finding_id, "reason": "rejected_taxonomy_concept", "concept_id": concept_id})
            continue

        value = mapping.get("value")
        refs = list(dict.fromkeys(finding.get("source_refs", [])))
        provenance_id = provenance_by_finding.get(finding_id)
        provenance_refs = [provenance_id] if provenance_id else []
        safe_id = "".join(ch if ch.isalnum() or ch in "-_" else "-" for ch in finding_id)[:48]
        annotation_id = f"ann-{safe_id or 'finding'}"
        if domain == "WORK":
            annotation = {
                "annotation_id": annotation_id, "concept_id": concept_id, "concept_ref": concept_ref,
                "value": value, "notes": finding.get("claim", ""),
                "source_refs": refs, "provenance_refs": provenance_refs,
            }
            target = node.setdefault("work_concept_annotations", [])
        elif domain == "RHYTHM":
            annotation = {
                "annotation_id": annotation_id, "concept_id": concept_id, "concept_ref": concept_ref,
                "value": value, "temporal_role": mapping.get("temporal_role", "unknown"),
                "notes": finding.get("claim", ""),
                "source_refs": refs, "provenance_refs": provenance_refs,
            }
            target = node.setdefault("rhythm", {}).setdefault("annotations", [])
        elif domain == "PERFORMANCE":
            expression = mapping.get("expression", {})
            if not isinstance(expression, dict) or any(
                not isinstance(v, (str, int, float, bool)) and v is not None
                for v in expression.values()
            ):
                skipped.append({"finding_id": finding_id, "reason": "invalid_performance_expression"})
                continue
            annotation = {
                "event_id": annotation_id, "concept_id": concept_id, "concept_ref": concept_ref,
                "target_ids": [node_id], "sequence_index": len(node.setdefault("performance", {}).setdefault("events", [])),
                "expression": expression, "epistemic_status": "sourced",
                "normative_status": mapping.get("normative_status", "unknown"),
                "notes": finding.get("claim", ""),
                "source_refs": refs, "provenance_refs": provenance_refs,
            }
            target = node["performance"]["events"]
        else:
            skipped.append({"finding_id": finding_id, "reason": "unsupported_domain"})
            continue
        if not any(item.get("concept_id") == concept_id and item.get("annotation_id", item.get("event_id")) == annotation_id for item in target):
            target.append(annotation)
        applied.append({
            "finding_id": finding_id, "node_id": node_id, "domain": domain,
            "scope": scope, "concept_id": concept_id, "concept_ref": concept_ref, "annotation_id": annotation_id,
        })

    return {"applied_count": len(applied), "applied_annotations": applied,
            "skipped": skipped, "skipped_count": len(skipped)}
