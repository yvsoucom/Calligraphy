"""Agent-assisted, evidence-gated taxonomy mapping for reviewed knowledge.

Candidate retrieval is a suggestion mechanism only. Semantic and evidence
assessments are supplied by an injected agent; acceptance is a separate,
explicit operation performed by a reviewer.
"""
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
    return {
        "finding_id": finding.get("finding_id"), "node_id": finding.get("node_id"),
        "domain": domain, "scope": scope,
        "claim": claim, "source_refs": list(finding.get("source_refs", [])),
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
        if not isinstance(semantic, dict) or not isinstance(evidence, dict):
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
            "eligible_for_explicit_acceptance": (
                semantic_status == "supported"
                and semantic.get("domain_match") is True
                and semantic.get("scope_match") is True
                and evidence_status == "supports"
                and bool(cited)
            ),
        })
    return {
        **packet, "assessments": validated,
        "review_status": "awaiting_explicit_acceptance" if any(
            item["eligible_for_explicit_acceptance"] for item in validated
        ) else "unmapped_or_insufficient",
        "acceptance_policy": "Agent assessments are recommendations only. A reviewer must explicitly accept a concept and provide its typed annotation value.",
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
