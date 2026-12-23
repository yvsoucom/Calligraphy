"""Agent-assisted, evidence-gated taxonomy mapping for reviewed knowledge.

Candidate retrieval is a suggestion mechanism only. Semantic and evidence
assessments are supplied by an injected agent; acceptance is a separate,
explicit operation performed by a reviewer.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import re
from typing import Any, Callable

try:
    from layer2_notation.notation_system.validation.taxonomy_loader import load_all_domain_taxonomies
except ImportError:
    from taxonomy_loader import load_all_domain_taxonomies


def _tokens(value: str) -> set[str]:
    text = str(value or "").casefold()
    latin = set(re.findall(r"[a-z0-9_]+", text))
    cjk_sequences = re.findall(r"[\u4e00-\u9fff]+", text)
    cjk = {char for sequence in cjk_sequences for char in sequence}
    bigrams = {sequence[index:index + 2] for sequence in cjk_sequences
               for index in range(len(sequence) - 1)}
    return latin | cjk | bigrams


def build_taxonomy_candidate_packet(
    finding: dict[str, Any],
    *,
    taxonomies: dict[str, dict[str, Any]] | None = None,
    limit: int = 12,
) -> dict[str, Any]:
    """Retrieve taxonomy candidates by domain/scope and rank lexical relevance.

    Lexical ranking only orders candidates; it is never a semantic verdict.
    """
    if limit < 1:
        raise ValueError("limit must be positive")
    taxonomies = taxonomies if taxonomies is not None else load_all_domain_taxonomies()
    domain = str(finding.get("domain", "")).upper()
    scope = str(finding.get("scope", ""))
    claim = str(finding.get("claim", ""))
    if domain not in taxonomies or not claim.strip():
        return {"finding_id": finding.get("finding_id"), "domain": domain,
                "scope": scope, "candidates": [], "status": "unmapped"}
    claim_tokens = _tokens(claim)
    candidates = []
    for concept in taxonomies[domain].get("concepts", []):
        if concept.get("domain") != domain or scope not in concept.get("scope", []):
            continue
        if str(concept.get("status", "")).upper() in {"REJECTED", "DEPRECATED", "RETIRED"}:
            continue
        definition = concept.get("definition", {})
        description = " ".join(str(v) for v in definition.values()) if isinstance(definition, dict) else str(definition)
        searchable = " ".join([concept.get("id", ""), description])
        overlap = claim_tokens & _tokens(searchable)
        candidates.append({
            "concept_id": concept["id"], "domain": domain, "scope": scope,
            "definition": definition, "status": concept.get("status"),
            "lexical_relevance": round(len(overlap) / max(1, len(claim_tokens)), 4),
            "ranking_note": "Retrieval hint only; not a semantic or evidence assessment.",
        })
    candidates.sort(key=lambda item: (-item["lexical_relevance"], item["concept_id"]))
    source_ranking = rank_source_evidence(
        finding.get("source_refs", []), finding.get("source_assessments", []),
        domain=domain, scope=scope,
    )
    return {
        "finding_id": finding.get("finding_id"), "node_id": finding.get("node_id"),
        "domain": domain, "scope": scope,
        "claim": claim, "source_refs": list(finding.get("source_refs", [])),
        "source_ranking": source_ranking,
        "evidence_claims": finding.get("evidence_claims", []),
        "evidence_kind": finding.get("evidence_kind"),
        "verification_status": finding.get("verification_status"),
        "limitations": finding.get("limitations", []),
        "candidate_count": len(candidates),
        "candidates": candidates[:limit],
        "status": "candidates_available" if candidates else "unmapped",
    }


def assess_taxonomy_candidates(
    finding: dict[str, Any],
    agent: Callable[[dict[str, Any]], dict[str, Any]],
    *,
    taxonomies: dict[str, dict[str, Any]] | None = None,
    limit: int = 12,
) -> dict[str, Any]:
    """Ask an injected review agent for separate semantic and evidence assessments.

    The agent contract returns {"assessments": [{"concept_id": ..., "semantic":
    {...}, "evidence": {...}}]}. This function validates the structure and
    evidence-reference boundaries but never accepts a mapping.
    """
    packet = build_taxonomy_candidate_packet(finding, taxonomies=taxonomies, limit=limit)
    if not packet["candidates"]:
        return {**packet, "assessments": [], "review_status": "unmapped"}
    response = agent(packet)
    if not isinstance(response, dict) or not isinstance(response.get("assessments"), list):
        raise ValueError("taxonomy mapping agent must return an assessments list")
    allowed = {item["concept_id"] for item in packet["candidates"]}
    source_refs = set(finding.get("source_refs", []))
    validated = []
    for assessment in response["assessments"]:
        if not isinstance(assessment, dict):
            continue
        concept_id = assessment.get("concept_id")
        if concept_id not in allowed:
            continue
        semantic = assessment.get("semantic", {})
        evidence = assessment.get("evidence", {})
        audit = assessment.get("audit", {})
        if not isinstance(semantic, dict) or not isinstance(evidence, dict) or not isinstance(audit, dict):
            continue
        semantic_status = semantic.get("status")
        evidence_status = evidence.get("status")
        if semantic_status not in {"supported", "not_supported", "uncertain"}:
            semantic_status = "uncertain"
        if evidence_status not in {"supports", "does_not_support", "insufficient", "conflicting"}:
            evidence_status = "insufficient"
        cited = evidence.get("source_refs", [])
        if not isinstance(cited, list) or any(ref not in source_refs for ref in cited):
            evidence_status, cited = "insufficient", []
        if evidence_status == "supports" and not cited:
            evidence_status = "insufficient"
        audit_finding = {**finding, "source_refs": list(dict.fromkeys(cited))}
        audit_result = normalize_mapping_audit(audit, audit_finding)
        validated.append({
            "concept_id": concept_id,
            "semantic": {
                "status": semantic_status,
                "domain_match": semantic.get("domain_match") is True,
                "scope_match": semantic.get("scope_match") is True,
                "rationale": str(semantic.get("rationale", "")),
                "limitations": list(semantic.get("limitations", [])),
            },
            "evidence": {
                "status": evidence_status, "source_refs": list(dict.fromkeys(cited)),
                "rationale": str(evidence.get("rationale", "")),
                "limitations": list(evidence.get("limitations", [])),
            },
            "audit": audit_result,
            "eligible_for_explicit_acceptance": (
                semantic_status == "supported"
                and semantic.get("domain_match") is True
                and semantic.get("scope_match") is True
                and evidence_status == "supports"
                and bool(cited)
                and audit_result["status"] == "passed"
            ),
        })
    return {
        **packet, "assessments": validated,
        "review_status": "awaiting_explicit_acceptance" if any(
            item["eligible_for_explicit_acceptance"] for item in validated
        ) else "unmapped_or_insufficient",
        "source_ranking": packet.get("source_ranking", []),
        "review_stages": [
            "source_identity", "authority_scope", "corroboration_and_conflicts",
            "applicability_and_granularity", "rights_review",
        ],
        "acceptance_policy": "Recommendations are not accepted knowledge. All audit stages and semantic/evidence checks must pass before a reviewer may explicitly accept a typed mapping.",
    }

AUDIT_STAGES = (
    "source_identity", "authority_scope", "corroboration_and_conflicts",
    "applicability_and_granularity", "rights_review",
)
TRUST_ORDER = {"high": 3, "medium": 2, "low": 1, "unverified": 0}


def rank_source_evidence(
    source_refs: list[str], assessments: list[dict[str, Any]],
    *, domain: str = "", scope: str = "",
) -> list[dict[str, Any]]:
    """Rank source evidence for this claim, never as a universal reputation score.

    Authority scope and verified identity are claim-specific gates. Unassessed
    sources remain visible at the bottom instead of being silently discarded.
    """
    by_id = {item.get("source_id"): item for item in assessments if isinstance(item, dict)}
    ranked = []
    for source_id in dict.fromkeys(x for x in source_refs if isinstance(x, str) and x):
        item = by_id.get(source_id, {})
        trust = item.get("trust_level", "unverified")
        registry = item.get("registry_status", "not_configured")
        authority = str(item.get("authority_scope", "")).casefold()
        domain_terms = {
            "WORK": ("work", "composition", "structure", "object", "inscription"),
            "RHYTHM": ("rhythm", "tempo", "flow", "cadence", "timing"),
            "PERFORMANCE": ("performance", "gesture", "brush", "pressure", "execution"),
        }.get(str(domain).upper(), ())
        scope_terms = {
            "whole_artwork": ("work", "artwork", "object", "inscription"),
            "whole_work": ("work", "artwork", "object", "inscription"),
            "page": ("page", "layout", "format"),
            "line": ("line", "line-level", "composition", "flow"),
            "character": ("character", "glyph", "script"),
            "stroke": ("stroke", "stroke-feature", "brushstroke"),
        }.get(str(scope).casefold(), ())
        relevant_terms = domain_terms + scope_terms
        scope_match = bool(authority) and (
            "all scopes" in authority
            or ("calligraphy" in authority and not relevant_terms)
            or any(token in authority for token in relevant_terms)
        )
        verified = item.get("verified_identity") is True and registry in {"verified", "not_configured"}
        ranked.append({
            "source_id": source_id,
            "trust_level": trust if trust in TRUST_ORDER else "unverified",
            "trust_rank": TRUST_ORDER.get(trust, 0),
            "verified_identity": item.get("verified_identity") is True,
            "registry_status": registry,
            "authority_scope": item.get("authority_scope", ""),
            "authority_scope_applicability": "declared_relevant" if scope_match else "unproven",
            "independence_group": item.get("independence_group", "") or source_id,
            "rationale": item.get("rationale", ""),
            "verification_basis": item.get("verification_basis", ""),
            "assessment_status": "assessed" if item else "unassessed",
            "_verified_sort": int(verified),
            "_scope_sort": int(scope_match),
        })
    ranked.sort(key=lambda x: (
        -x["_scope_sort"], -x["trust_rank"], -x["_verified_sort"],
        x["independence_group"], x["source_id"],
    ))
    for item in ranked:
        item.pop("_verified_sort", None)
        item.pop("_scope_sort", None)
    return ranked


def normalize_mapping_audit(audit: dict[str, Any], finding: dict[str, Any]) -> dict[str, Any]:
    """Normalize the five required audit stages; missing stages fail closed."""
    allowed = {"passed", "failed", "uncertain", "not_assessed"}
    checks = []
    for stage in AUDIT_STAGES:
        raw = audit.get(stage, {})
        if isinstance(raw, str):
            raw = {"status": raw}
        if not isinstance(raw, dict):
            raw = {}
        status = raw.get("status", "not_assessed")
        if status not in allowed:
            status = "not_assessed"
        checks.append({
            "stage": stage, "status": status,
            "rationale": str(raw.get("rationale", "")),
            "limitations": list(raw.get("limitations", [])),
            "source_refs": list(raw.get("source_refs", [])),
        })
    ranked = rank_source_evidence(
        finding.get("source_refs", []), finding.get("source_assessments", []),
        domain=str(finding.get("domain", "")), scope=str(finding.get("scope", "")),
    )
    ranked_by_id = {item["source_id"]: item for item in ranked}
    allowed_refs = set(ranked_by_id)
    for check in checks:
        if check["status"] == "passed" and not check["rationale"].strip():
            check["status"] = "failed"
            check["limitations"].append("A passed audit stage requires a rationale.")
        if any(ref not in allowed_refs for ref in check["source_refs"]):
            check["status"] = "failed"
            check["limitations"].append("Audit cites a source outside the finding evidence set.")
        if check["stage"] == "source_identity" and check["status"] == "passed":
            if not ranked or any(not item["verified_identity"] for item in ranked):
                check["status"] = "failed"
                check["limitations"].append("Source identity is not verified for every cited source.")
        if check["stage"] == "authority_scope" and check["status"] == "passed":
            if not ranked or any(item["authority_scope_applicability"] != "declared_relevant"
                                 for item in ranked):
                check["status"] = "failed"
                check["limitations"].append("Source authority scope is not demonstrated as applicable.")
    if finding.get("rights", {}).get("status") == "blocked":
        rights_check = next(item for item in checks if item["stage"] == "rights_review")
        rights_check["status"] = "failed"
        rights_check["limitations"].append("Rights status is blocked.")
    failed = any(item["status"] == "failed" for item in checks)
    passed = all(item["status"] == "passed" for item in checks)
    return {
        "status": "failed" if failed else "passed" if passed else "incomplete",
        "checks": checks,
        "source_ranking": ranked,
        "policy": "Source trust ranks evidence for this claim only; it does not establish entailment. Missing audit stages, unverified identities, inapplicable authority scopes, and blocked rights prevent acceptance.",
    }


def select_ranked_applicable_findings(findings: list[dict[str, Any]]) -> dict[str, Any]:
    """Select one strongest accepted finding per node/domain; retain unresolved ties/conflicts."""
    groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for finding in findings:
        if finding.get("review_status") not in {"reviewed", "verified"}:
            continue
        if not isinstance(finding.get("taxonomy_annotation"), dict):
            continue
        key = (str(finding.get("node_id", "")), str(finding.get("domain", "")).upper())
        groups.setdefault(key, []).append(finding)
    selected, unresolved = [], []
    for key, candidates in groups.items():
        def rank(finding):
            ranked = rank_source_evidence(
                finding.get("source_refs", []), finding.get("source_assessments", []),
                domain=str(finding.get("domain", "")), scope=str(finding.get("scope", "")),
            )
            applicable = [item for item in ranked
                          if item["authority_scope_applicability"] == "declared_relevant"]
            return (
                max((item["trust_rank"] for item in applicable), default=0),
                sum(item["trust_rank"] for item in applicable),
                sum(item["verified_identity"] for item in applicable),
            )
        ordered = sorted(candidates, key=lambda x: rank(x), reverse=True)
        explicit_conflict = any(
            str(item.get("contradiction_status", "")).casefold() in {"unresolved", "conflicting"}
            for item in ordered
        )
        no_applicable_authority = rank(ordered[0]) == (0, 0, 0)
        equal_rank = len(ordered) > 1 and rank(ordered[0]) == rank(ordered[1])
        if explicit_conflict or no_applicable_authority or equal_rank:
            unresolved.append({
                "node_id": key[0], "domain": key[1],
                "finding_ids": [x.get("finding_id") for x in ordered],
                "reason": ("unresolved_source_contradiction" if explicit_conflict
                           else "no_applicable_source_authority" if no_applicable_authority
                           else "equal_source_rank_requires_conflict_review"),
            })
            continue
        selected.append(ordered[0])
    selected_rankings = [{
        "finding_id": item.get("finding_id"),
        "node_id": item.get("node_id"),
        "domain": item.get("domain"),
        "source_ranking": rank_source_evidence(
            item.get("source_refs", []), item.get("source_assessments", []),
            domain=str(item.get("domain", "")), scope=str(item.get("scope", "")),
        ),
    } for item in selected]
    return {
        "selected_findings": selected,
        "selected_evidence_rankings": selected_rankings,
        "unresolved_groups": unresolved,
        "selection_policy": "Only reviewed/verified findings with explicitly accepted taxonomy annotations are eligible. Highest claim-specific applicable source rank wins; equal-ranked or explicitly conflicting alternatives remain unresolved.",
    }



def accept_taxonomy_mapping(
    finding: dict[str, Any],
    *,
    concept_id: str,
    value: Any = None,
    expression: dict[str, Any] | None = None,
    reviewer: str,
    taxonomies: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Record an explicit reviewer decision after both assessments pass."""
    if not isinstance(reviewer, str) or not reviewer.strip():
        raise ValueError("reviewer identity is required for explicit acceptance")
    review = finding.get("taxonomy_mapping_review", {})
    assessments = review.get("assessments", []) if isinstance(review, dict) else []
    selected = next((item for item in assessments if item.get("concept_id") == concept_id), None)
    if not selected or not selected.get("eligible_for_explicit_acceptance"):
        raise ValueError("concept cannot be accepted: semantic and evidence assessments must both pass")
    taxonomies = taxonomies if taxonomies is not None else load_all_domain_taxonomies()
    domain = str(finding.get("domain", "")).upper()
    concept = next((item for item in taxonomies.get(domain, {}).get("concepts", [])
                    if item.get("id") == concept_id), None)
    if concept is None or concept.get("domain") != domain or finding.get("scope") not in concept.get("scope", []):
        raise ValueError("accepted concept must match the finding domain and exact scope")
    if domain == "PERFORMANCE":
        if not isinstance(expression, dict) or not expression:
            raise ValueError("PERFORMANCE acceptance requires a non-empty typed expression")
        if any(not isinstance(v, (str, int, float, bool)) and v is not None for v in expression.values()):
            raise ValueError("PERFORMANCE expression values must be scalar")
        annotation = {"concept_id": concept_id, "expression": expression}
    else:
        if value is None:
            raise ValueError(f"{domain} acceptance requires an explicit annotation value")
        annotation = {"concept_id": concept_id, "value": value}
        if domain == "RHYTHM":
            annotation["temporal_role"] = "unknown"
    finding["taxonomy_annotation"] = annotation
    finding["taxonomy_mapping_review"] = {
        **review, "accepted": True, "accepted_concept_id": concept_id,
        "accepted_by": reviewer.strip(), "acceptance_status": "explicitly_accepted",
    }
    return finding
