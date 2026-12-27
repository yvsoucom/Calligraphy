# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
"""Evidence-gated stroke-sequence composition from verified character components.

Component-local sequences are preserved as chains. Cross-component ordering is
accepted only as explicit, sourced constraints. A unique topological ordering
is required; ambiguity and cycles are returned as unresolved outcomes.
"""
from __future__ import annotations

from copy import deepcopy
import heapq
from typing import Any


def infer_component_stroke_sequence(
    component_tree: dict[str, Any],
    component_stroke_sequences: dict[str, list[dict[str, Any]]],
    cross_component_constraints: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Merge exact component-local sequences when sourced constraints yield one order.

    Constraint endpoints use {"component_glyph": str, "stroke_index": int}.
    Every cross-component edge must carry at least one source reference.
    """
    if not isinstance(component_tree, dict) or component_tree.get("analysis_kind") != "external_graphic_structure":
        return {"status": "unresolved", "reason": "component_tree_missing_or_unsupported"}
    root = component_tree.get("root")
    if not isinstance(root, dict) or root.get("decomposition_status") != "verified_exact_glyph":
        return {"status": "unresolved", "reason": "root_not_verified_exact_glyph"}

    leaves: list[str] = []
    def visit(node: dict[str, Any]) -> None:
        children = node.get("children", [])
        if children:
            for child in children:
                if not isinstance(child, dict):
                    raise ValueError("component tree children must be objects")
                visit(child)
        else:
            if node.get("decomposition_status") != "verified_exact_glyph":
                raise ValueError(f"component leaf {node.get('glyph')!r} is not verified")
            glyph = node.get("glyph")
            if not isinstance(glyph, str) or not glyph:
                raise ValueError("verified component leaf requires a glyph")
            leaves.append(glyph)
    try:
        visit(root)
    except ValueError as exc:
        return {"status": "unresolved", "reason": str(exc)}
    if len(leaves) != len(set(leaves)):
        return {"status": "unresolved", "reason": "duplicate_component_leaf_glyph"}

    nodes: dict[tuple[str, int], dict[str, Any]] = {}
    edges: dict[tuple[str, int], set[tuple[str, int]]] = {}
    indegree: dict[tuple[str, int], int] = {}
    for glyph in leaves:
        sequence = component_stroke_sequences.get(glyph)
        if not isinstance(sequence, list) or not sequence:
            return {"status": "unresolved", "reason": f"component_sequence_missing:{glyph}"}
        previous = None
        for index, stroke in enumerate(sequence, 1):
            if not isinstance(stroke, dict) or not stroke.get("stroke_type_concept_id"):
                return {"status": "unresolved", "reason": f"invalid_component_stroke:{glyph}:{index}"}
            if not isinstance(stroke.get("rhythm"), dict) or not isinstance(stroke.get("performance"), dict):
                return {"status": "unresolved", "reason": f"missing_rhythm_performance:{glyph}:{index}"}
            info = stroke.get("information", {})
            refs = stroke.get("source_refs") or (info.get("source_refs", []) if isinstance(info, dict) else [])
            if not isinstance(refs, list) or not refs or any(not isinstance(ref, str) or not ref for ref in refs):
                return {"status": "unresolved", "reason": f"component_sequence_source_missing:{glyph}:{index}"}
            key = (glyph, index)
            nodes[key] = deepcopy(stroke)
            edges[key] = set()
            indegree[key] = 0
            if previous is not None:
                edges[previous].add(key)
                indegree[key] += 1
            previous = key

    for constraint in cross_component_constraints or []:
        if not isinstance(constraint, dict) or not constraint.get("source_refs"):
            return {"status": "unresolved", "reason": "cross_component_constraint_requires_sources"}
        try:
            before = (constraint["before"]["component_glyph"], constraint["before"]["stroke_index"])
            after = (constraint["after"]["component_glyph"], constraint["after"]["stroke_index"])
        except (KeyError, TypeError):
            return {"status": "unresolved", "reason": "malformed_cross_component_constraint"}
        if before not in nodes or after not in nodes or before == after:
            return {"status": "unresolved", "reason": "constraint_endpoint_not_in_component_sequences"}
        if after not in edges[before]:
            edges[before].add(after)
            indegree[after] += 1

    degrees = dict(indegree)
    ready = [key for key, degree in degrees.items() if degree == 0]
    heapq.heapify(ready)
    ordered = []
    unique_order = True
    while ready:
        if len(ready) != 1:
            unique_order = False
        current = heapq.heappop(ready)
        ordered.append(current)
        for target in sorted(edges[current]):
            degrees[target] -= 1
            if degrees[target] == 0:
                heapq.heappush(ready, target)
    if len(ordered) != len(nodes):
        return {"status": "unresolved", "reason": "precedence_cycle"}
    if not unique_order:
        return {"status": "ambiguous", "reason": "multiple_valid_topological_orders",
                "candidate_stroke_count": len(nodes)}
    return {
        "status": "unique",
        "ordered_strokes": [
            {"component_glyph": glyph, "component_sequence_index": index,
             "stroke": nodes[(glyph, index)]}
            for glyph, index in ordered
        ],
        "source_refs": sorted(
            {ref for item in (cross_component_constraints or []) for ref in item.get("source_refs", [])}
            | {ref for stroke in nodes.values()
               for ref in (stroke.get("source_refs") or stroke.get("information", {}).get("source_refs", []))}
        ),
        "ordering_method": "unique_topological_sort_of_component_local_chains_and_sourced_cross_component_constraints",
    }
