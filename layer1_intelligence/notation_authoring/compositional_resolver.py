"""Evidence-aware component-order resolver.

This module is glyph- and poem-independent. It derives only constraints supported
by applicable evidence; it never invents component membership or stroke order.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations
from collections import defaultdict
from copy import deepcopy
from typing import Any

REQUIRED_EVIDENCE_FIELDS = (
    "evidence_id", "source_id", "publisher", "title", "url",
    "claim_type", "locator", "jurisdiction", "script_profile",
    "character_form", "rights_status",
)
QUADRANT_PRECEDENCE = (
    ("upper_left", "lower_left", "vertical_top_to_bottom"),
    ("upper_right", "lower_right", "vertical_top_to_bottom"),
    ("upper_left", "upper_right", "horizontal_left_to_right"),
    ("lower_left", "lower_right", "horizontal_left_to_right"),
)


def validate_evidence(evidence: dict[str, Any]) -> list[str]:
    errors = [f"missing {key}" for key in REQUIRED_EVIDENCE_FIELDS if not evidence.get(key)]
    if evidence.get("claim_type") not in {
        "decomposition", "internal_stroke_order", "cross_component_order", "exception_rule",
    }:
        errors.append("claim_type is not a supported evidence claim")
    if evidence.get("rights_status") not in {
        "public_domain", "open_access", "licensed", "permission_granted", "metadata_only", "unknown",
    }:
        errors.append("rights_status is not a recognized value")
    return errors


def evidence_applies(evidence: dict[str, Any], *, script_profile: str,
                     character_form: str, jurisdiction: str | None = None) -> tuple[bool, list[str]]:
    errors = validate_evidence(evidence)
    if evidence.get("script_profile") != script_profile:
        errors.append("script_profile mismatch")
    if evidence.get("character_form") != character_form:
        errors.append("character_form mismatch")
    if jurisdiction and evidence.get("jurisdiction") != jurisdiction:
        errors.append("jurisdiction mismatch")
    return not errors, errors


def _topological_orders(nodes: list[str], edges: list[dict[str, Any]],
                        limit: int = 256) -> tuple[list[list[str]], bool]:
    outgoing: dict[str, set[str]] = defaultdict(set)
    indegree = {node: 0 for node in nodes}
    for edge in edges:
        before, after = edge["before"], edge["after"]
        if before in indegree and after in indegree and after not in outgoing[before]:
            outgoing[before].add(after)
            indegree[after] += 1
    orders: list[list[str]] = []
    truncated = False

    def visit(prefix: list[str], degrees: dict[str, int], remaining: set[str]) -> None:
        nonlocal truncated
        if len(orders) >= limit:
            truncated = True
            return
        if not remaining:
            orders.append(prefix[:])
            return
        for node in sorted(n for n in remaining if degrees[n] == 0):
            next_degrees = degrees.copy()
            for child in outgoing[node]:
                next_degrees[child] -= 1
            visit(prefix + [node], next_degrees, remaining - {node})
            if truncated:
                return

    visit([], indegree, set(nodes))
    return orders, truncated


def _validate_internal_sequences(components: list[dict[str, Any]],
                                 applicable: dict[str, dict[str, Any]],
                                 errors: list[str]) -> list[dict[str, Any]]:
    """Retain component stroke sequences only when independently evidence-backed."""
    result = []
    for component in components:
        cid = component.get("component_id")
        sequence = component.get("internal_stroke_sequence")
        refs = component.get("internal_order_evidence_refs", [])
        if sequence is None:
            if refs:
                errors.append(f"component {cid} cites internal-order evidence but supplies no sequence")
            result.append({"component_id": cid, "status": "not_provided",
                           "stroke_ids": [], "evidence_refs": []})
            continue
        if not isinstance(sequence, list) or not sequence:
            errors.append(f"component {cid} internal_stroke_sequence must be a non-empty list")
            continue
        if any(not isinstance(x, str) or not x for x in sequence) or len(set(sequence)) != len(sequence):
            errors.append(f"component {cid} internal sequence has invalid or duplicate stroke identifiers")
        if not refs:
            errors.append(f"component {cid} internal sequence has no evidence")
        for ref in refs:
            source = applicable.get(ref)
            if source is None:
                errors.append(f"component {cid} internal-order evidence {ref!r} is absent or inapplicable")
            elif source.get("claim_type") != "internal_stroke_order":
                errors.append(f"component {cid} evidence {ref!r} has wrong claim type; expected internal_stroke_order")
        verified = bool(refs) and all(
            ref in applicable and applicable[ref].get("claim_type") == "internal_stroke_order"
            for ref in refs
        )
        result.append({"component_id": cid,
                       "status": "source_verified" if verified else "evidence_unresolved",
                       "stroke_ids": list(sequence), "evidence_refs": list(refs)})
    return result


def _exception_component_match(rule: dict[str, Any], components: list[dict[str, Any]]) -> tuple[bool, str]:
    """Require an exception to identify the component structure it applies to.

    A script/form match alone is insufficient: an enclosure/center-first or other
    exceptional ordering rule is character-structure-specific. Supported selectors
    are exact component IDs, component count, positions, roles and component names.
    All supplied selectors must match. An empty/missing selector fails closed.
    """
    selector = rule.get("applies_when")
    if not isinstance(selector, dict) or not selector:
        return False, "exception has no character-component applicability selector"
    ids = {str(item.get("component_id")) for item in components}
    positions = {str(item.get("position")) for item in components if item.get("position") is not None}
    roles = {str(item.get("role")) for item in components if item.get("role") is not None}
    names = {str(item.get("name") or item.get("component_name") or item.get("glyph"))
             for item in components
             if item.get("name") or item.get("component_name") or item.get("glyph")}
    if "component_count" in selector and selector["component_count"] != len(components):
        return False, "exception component_count does not match this character"
    if "component_ids" in selector and not set(map(str, selector["component_ids"])).issubset(ids):
        return False, "exception component_ids do not match this character"
    if "positions" in selector and not set(map(str, selector["positions"])).issubset(positions):
        return False, "exception positions do not match this character"
    if "roles" in selector and not set(map(str, selector["roles"])).issubset(roles):
        return False, "exception roles do not match this character"
    if "component_names" in selector and not set(map(str, selector["component_names"])).issubset(names):
        return False, "exception component_names do not match this character"
    supported = {"component_count", "component_ids", "positions", "roles", "component_names"}
    if not (set(selector) & supported):
        return False, "exception selector contains no supported structural condition"
    return True, "exception component structure matches"


def build_precedence_graph(components: list[dict[str, Any]], evidence: list[dict[str, Any]], *,
                           script_profile: str, character_form: str,
                           jurisdiction: str | None = None, max_orders: int = 256) -> dict[str, Any]:
    """Build a provenance-carrying partial order for a sourced decomposition.

    Four quadrants yield only pairwise constraints, not a forced total order.
    Two-/three-part layouts get no positional ordering unless applicable evidence
    explicitly supplies edges. Exceptions override only named general rule IDs.
    """
    errors: list[str] = []
    ids = [item.get("component_id") for item in components]
    if any(not item for item in ids):
        errors.append("every component requires component_id")
    if len(set(ids)) != len(ids):
        errors.append("component_id values must be unique")
    if not components:
        errors.append("decomposition has no components")

    applicable: dict[str, dict[str, Any]] = {}
    rejected: list[dict[str, Any]] = []
    for item in evidence:
        ok, reasons = evidence_applies(item, script_profile=script_profile,
                                       character_form=character_form, jurisdiction=jurisdiction)
        if ok:
            applicable[item["evidence_id"]] = item
        else:
            rejected.append({"evidence_id": item.get("evidence_id"), "reasons": reasons})

    # Exceptional rules are not globally applicable merely because their source
    # matches script/form/jurisdiction. They must match this character's actual
    # component structure before they can add precedence or override a general rule.
    rejected_exceptions: list[dict[str, Any]] = []
    for evidence_id, source in list(applicable.items()):
        if source.get("claim_type") != "exception_rule":
            continue
        matches, reason = _exception_component_match(source, components)
        if not matches:
            applicable.pop(evidence_id)
            rejected_exceptions.append({"evidence_id": evidence_id, "reason": reason})

    decomposition_refs = [ref for item in components
                          for ref in item.get("decomposition_evidence_refs", [])]
    if not decomposition_refs:
        errors.append("decomposition has no cited evidence")
    rejected_by_id = {item["evidence_id"]: item["reasons"] for item in rejected}
    for ref in decomposition_refs:
        if ref not in applicable:
            errors.extend(rejected_by_id.get(ref, [f"decomposition evidence {ref!r} is absent"]))
        elif applicable[ref]["claim_type"] != "decomposition":
            errors.append(f"decomposition evidence {ref!r} has wrong claim type")

    internal_sequences = _validate_internal_sequences(components, applicable, errors)
    nodes = [str(value) for value in ids if value]
    edges: list[dict[str, Any]] = []

    def add_edge(before: str, after: str, rule_id: str, evidence_ref: str) -> None:
        if before == after:
            errors.append("self-precedence edge is invalid")
            return
        if evidence_ref not in applicable:
            errors.append(f"edge {rule_id} lacks applicable evidence {evidence_ref!r}")
            return
        source = applicable[evidence_ref]
        if source["claim_type"] not in {"cross_component_order", "exception_rule"}:
            errors.append(f"edge {rule_id} evidence has wrong claim type; expected cross_component_order or exception_rule")
            return
        edges.append({"before": before, "after": after, "rule_id": rule_id,
                      "evidence_ref": evidence_ref, "epistemic_status": "rule_derived",
                      "exception": source["claim_type"] == "exception_rule"})

    by_position = {item.get("position"): item.get("component_id") for item in components}
    quadrant_positions = {position for pair in QUADRANT_PRECEDENCE for position in pair[:2]}
    if len(components) == 4 and quadrant_positions.issubset(by_position):
        generic_ref = next((ref for ref, source in applicable.items()
                            if source["claim_type"] == "cross_component_order"
                            and source.get("rule_family") in {
                                "left_to_right_top_to_bottom", "generic_component_order"}), None)
        if generic_ref:
            for before_pos, after_pos, rule in QUADRANT_PRECEDENCE:
                add_edge(by_position[before_pos], by_position[after_pos], rule, generic_ref)
        else:
            errors.append("four-quadrant layout requires sourced left-right/top-bottom rule evidence")

    for rule in (item for item in evidence
                 if item.get("evidence_id") in applicable and item.get("precedence")):
        for relation in rule.get("precedence", []):
            add_edge(str(relation.get("before")), str(relation.get("after")),
                     str(relation.get("rule_id") or rule.get("rule_id") or rule["evidence_id"]),
                     rule["evidence_id"])

    overridden = {rule_id for source in applicable.values()
                  if source.get("claim_type") == "exception_rule"
                  for rule_id in source.get("overrides_rule_ids", [])}
    if overridden:
        edges = [edge for edge in edges
                 if edge["exception"] or edge["rule_id"] not in overridden]

    for edge in edges:
        if edge["before"] not in nodes or edge["after"] not in nodes:
            errors.append(f"edge references unknown component: {edge['before']} -> {edge['after']}")
    valid_edges = [edge for edge in edges if edge["before"] in nodes and edge["after"] in nodes]
    orders, truncated = _topological_orders(nodes, valid_edges, max_orders)
    if not orders:
        status = "conflict_cycle" if nodes and valid_edges else "unresolved"
    elif len(orders) == 1 and not truncated:
        status = "unique_order"
    else:
        status = "multiple_valid_orders"
    return {
        "resolver": "evidence_aware_compositional_resolver_v2",
        "epistemic_status": "rule_derived", "script_profile": script_profile,
        "character_form": character_form, "jurisdiction": jurisdiction,
        "component_ids": nodes, "edges": valid_edges, "candidate_orders": orders,
        "orders_truncated": truncated, "resolution_status": status,
        "internal_sequences": internal_sequences,
        "applicable_evidence_ids": sorted(applicable), "rejected_evidence": rejected,
        "rejected_exceptions": rejected_exceptions,
        "overridden_general_rule_ids": sorted(overridden),
        "errors": sorted(set(errors)),
        "audit": {"status": "pending", "reviewer": None, "decision": None, "notes": ""},
        "acceptance": {"status": "not_accepted", "accepted_by": None, "rationale": None},
    }


def audit_resolution(result: dict[str, Any], *, reviewer: str,
                     decision: str, notes: str = "") -> dict[str, Any]:
    if not reviewer.strip():
        raise ValueError("reviewer is required")
    if decision not in {"approve", "reject", "needs_revision"}:
        raise ValueError("decision must be approve, reject, or needs_revision")
    audited = deepcopy(result)
    audited["audit"] = {"status": "reviewed", "reviewer": reviewer,
                        "decision": decision, "notes": notes}
    audited["acceptance"] = {"status": "not_accepted", "accepted_by": None, "rationale": None}
    return audited


def accept_resolution(result: dict[str, Any], *, accepted_by: str,
                      rationale: str) -> dict[str, Any]:
    if result.get("audit", {}).get("status") != "reviewed" or result["audit"].get("decision") != "approve":
        raise ValueError("resolution requires an approved audit before acceptance")
    if result.get("errors"):
        raise ValueError("resolution with validation errors cannot be accepted")
    if result.get("resolution_status") != "unique_order":
        raise ValueError("only a unique, determinate order can be accepted")
    if not accepted_by.strip() or not rationale.strip():
        raise ValueError("accepted_by and rationale are required")
    accepted = deepcopy(result)
    accepted["acceptance"] = {"status": "accepted", "accepted_by": accepted_by,
                              "rationale": rationale}
    return accepted


def is_usable_by_composer(result: dict[str, Any]) -> bool:
    return (result.get("epistemic_status") == "rule_derived"
            and result.get("resolution_status") == "unique_order"
            and not result.get("errors")
            and result.get("audit", {}).get("decision") == "approve"
            and result.get("acceptance", {}).get("status") == "accepted")
