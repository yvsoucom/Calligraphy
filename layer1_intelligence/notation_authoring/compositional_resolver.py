"""Evidence-aware compositional resolution and precedence-graph engine.

This module is glyph- and poem-independent. It derives only ordering constraints
from an explicitly evidenced decomposition and applicable rules. It never
invents component membership or internal stroke sequences.
"""
from __future__ import annotations

from collections import defaultdict, deque
from copy import deepcopy
from itertools import islice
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
    """Return missing/invalid metadata errors; do not infer source authority."""
    errors = [f"missing {key}" for key in REQUIRED_EVIDENCE_FIELDS
              if not evidence.get(key)]
    if evidence.get("claim_type") not in {
        "decomposition", "internal_stroke_order", "cross_component_order",
        "exception_rule",
    }:
        errors.append("claim_type is not a supported evidence claim")
    if evidence.get("rights_status") not in {
        "public_domain", "open_access", "licensed", "permission_granted",
        "metadata_only", "unknown",
    }:
        errors.append("rights_status is not a recognized value")
    return errors


def evidence_applies(
    evidence: dict[str, Any], *, script_profile: str,
    character_form: str, jurisdiction: str | None = None,
) -> tuple[bool, list[str]]:
    """Applicability is exact; unknown/mismatched scope is not silently accepted."""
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
        if before not in indegree or after not in indegree:
            continue
        if after not in outgoing[before]:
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
        available = sorted(node for node in remaining if degrees[node] == 0)
        if not available:
            return
        for node in available:
            next_degrees = degrees.copy()
            next_remaining = remaining - {node}
            for child in outgoing[node]:
                next_degrees[child] -= 1
            visit(prefix + [node], next_degrees, next_remaining)
            if truncated:
                return

    visit([], indegree, set(nodes))
    return orders, truncated


def build_precedence_graph(
    components: list[dict[str, Any]],
    evidence: list[dict[str, Any]],
    *,
    script_profile: str,
    character_form: str,
    jurisdiction: str | None = None,
    max_orders: int = 256,
) -> dict[str, Any]:
    """Build a provenance-carrying partial order for one verified decomposition.

    Component records require stable ids and explicit positions. Generic
    quadrant constraints are applied only to four named quadrant positions.
    Special rules are explicit sourced edges; they do not erase generic edges.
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
        ok, reasons = evidence_applies(
            item, script_profile=script_profile,
            character_form=character_form, jurisdiction=jurisdiction,
        )
        if ok:
            applicable[item["evidence_id"]] = item
        else:
            rejected.append({"evidence_id": item.get("evidence_id"), "reasons": reasons})

    decomposition_refs = [
        ref for item in components for ref in item.get("decomposition_evidence_refs", [])
    ]
    if not decomposition_refs:
        errors.append("decomposition has no cited evidence")
    rejected_by_id = {item["evidence_id"]: item["reasons"] for item in rejected}
    for ref in decomposition_refs:
        if ref not in applicable:
            reasons = rejected_by_id.get(ref)
            if reasons:
                errors.extend(f"decomposition evidence {ref!r}: {reason}" for reason in reasons)
            else:
                errors.append(f"decomposition evidence {ref!r} is absent")
        elif applicable[ref]["claim_type"] != "decomposition":
            errors.append(f"decomposition evidence {ref!r} has wrong claim type")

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
        edges.append({
            "before": before, "after": after, "rule_id": rule_id,
            "evidence_ref": evidence_ref, "epistemic_status": "rule_derived",
        })

    by_position = {item.get("position"): item.get("component_id") for item in components}
    if len(components) == 4 and all(pos in by_position for pos, _, _ in (
        ("upper_left", "lower_left", "vertical_top_to_bottom"),
        ("upper_right", "lower_right", "vertical_top_to_bottom"),
        ("upper_left", "upper_right", "horizontal_left_to_right"),
        ("lower_left", "lower_right", "horizontal_left_to_right"),
    )):
        generic_rule_ref = next((
            ref for ref, source in applicable.items()
            if source["claim_type"] == "cross_component_order"
            and source.get("rule_family") in {"left_to_right_top_to_bottom", "generic_component_order"}
        ), None)
        if generic_rule_ref:
            for before_pos, after_pos, rule in QUADRANT_PRECEDENCE:
                add_edge(by_position[before_pos], by_position[after_pos], rule, generic_rule_ref)
        else:
            errors.append("four-quadrant layout requires sourced left-right/top-bottom rule evidence")

    for rule in (item for item in evidence
                 if item.get("evidence_id") in applicable and item.get("precedence")):
        for relation in rule.get("precedence", []):
            add_edge(str(relation.get("before")), str(relation.get("after")),
                     str(rule.get("rule_id") or rule["evidence_id"]), rule["evidence_id"])

    for edge in edges:
        if edge["before"] not in nodes or edge["after"] not in nodes:
            errors.append(f"edge references unknown component: {edge['before']} -> {edge['after']}")

    valid_edges = [edge for edge in edges
                   if edge["before"] in nodes and edge["after"] in nodes]
    orders, truncated = _topological_orders(nodes, valid_edges, max_orders)
    if not orders:
        status = "conflict_cycle" if nodes and valid_edges else "unresolved"
    elif len(orders) == 1 and not truncated:
        status = "unique_order"
    else:
        status = "multiple_valid_orders"

    return {
        "resolver": "evidence_aware_compositional_resolver_v1",
        "epistemic_status": "rule_derived",
        "script_profile": script_profile,
        "character_form": character_form,
        "jurisdiction": jurisdiction,
        "component_ids": nodes,
        "edges": valid_edges,
        "candidate_orders": orders,
        "orders_truncated": truncated,
        "resolution_status": status,
        "applicable_evidence_ids": sorted(applicable),
        "rejected_evidence": rejected,
        "errors": sorted(set(errors)),
        "audit": {"status": "pending", "reviewer": None, "decision": None, "notes": ""},
        "acceptance": {"status": "not_accepted", "accepted_by": None, "rationale": None},
    }


def audit_resolution(
    result: dict[str, Any], *, reviewer: str, decision: str, notes: str = "",
) -> dict[str, Any]:
    """Record an independent audit; acceptance is a separate explicit action."""
    if not reviewer.strip():
        raise ValueError("reviewer is required")
    if decision not in {"approve", "reject", "needs_revision"}:
        raise ValueError("decision must be approve, reject, or needs_revision")
    audited = deepcopy(result)
    audited["audit"] = {
        "status": "reviewed", "reviewer": reviewer,
        "decision": decision, "notes": notes,
    }
    audited["acceptance"] = {
        "status": "not_accepted", "accepted_by": None, "rationale": None,
    }
    return audited


def accept_resolution(
    result: dict[str, Any], *, accepted_by: str, rationale: str,
) -> dict[str, Any]:
    """Accept only an audited, approved, error-free determinate derivation."""
    if result.get("audit", {}).get("status") != "reviewed" or result["audit"].get("decision") != "approve":
        raise ValueError("resolution requires an approved audit before acceptance")
    if result.get("errors"):
        raise ValueError("resolution with validation errors cannot be accepted")
    if result.get("resolution_status") != "unique_order":
        raise ValueError("only a unique, determinate order can be accepted")
    if not accepted_by.strip() or not rationale.strip():
        raise ValueError("accepted_by and rationale are required")
    accepted = deepcopy(result)
    accepted["acceptance"] = {
        "status": "accepted", "accepted_by": accepted_by, "rationale": rationale,
    }
    return accepted


def is_usable_by_composer(result: dict[str, Any]) -> bool:
    """Composer gate: never treat pending/rejected/ambiguous derivations as canonical."""
    return (
        result.get("epistemic_status") == "rule_derived"
        and result.get("resolution_status") == "unique_order"
        and not result.get("errors")
        and result.get("audit", {}).get("decision") == "approve"
        and result.get("acceptance", {}).get("status") == "accepted"
    )
