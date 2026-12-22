# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Claim-level evidence, review, contradiction, and corpus-promotion primitives.

This module deliberately does not implement an LLM. A configured extraction
backend may propose claims; all proposals remain pending agent review.
"""
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional
from uuid import uuid4


DOMAINS = {"WORK", "RHYTHM", "PERFORMANCE"}
CLAIM_KINDS = {
    "direct_observation",
    "scholarly_interpretation",
    "pedagogical_principle",
}
REVIEW_STATUSES = {"pending", "accepted", "rejected", "revision_requested", "deferred"}
CONTRADICTION_TYPES = {
    "direct_conflict", "scope_difference", "historical_change",
    "terminology_difference", "methodological_difference", "apparent_conflict",
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class EvidenceLocation:
    """A precise, source-relative location supporting or qualifying one claim."""
    source_id: str
    source_uri: str
    source_title: str
    quote: str
    paragraph: Optional[int] = None
    page: Optional[str] = None
    section: str = ""
    line_start: Optional[int] = None
    line_end: Optional[int] = None
    locator_note: str = ""
    accessed_at: str = ""
    license: str = ""

    def validate(self) -> None:
        if not self.source_id or not self.source_uri or not self.source_title:
            raise ValueError("Evidence must identify its source by id, URI, and title")
        if not self.quote.strip():
            raise ValueError("Evidence must include an exact, non-empty supporting quotation")
        if self.paragraph is not None and self.paragraph < 1:
            raise ValueError("paragraph must be a 1-based positive integer")
        if self.line_start is not None and self.line_start < 1:
            raise ValueError("line_start must be positive")
        if self.line_end is not None and self.line_start is not None and self.line_end < self.line_start:
            raise ValueError("line_end cannot precede line_start")


@dataclass
class KnowledgeClaim:
    """A single bounded proposition; never treated as accepted by extraction."""
    text: str
    domain: str
    claim_kind: str
    evidence: List[EvidenceLocation]
    scope_level: str = ""
    script: str = ""
    tradition_or_style: str = ""
    historical_period: str = ""
    qualifications: List[str] = field(default_factory=list)
    uncertainty: str = ""
    confidence: Optional[float] = None
    review_status: str = "pending"
    reviewer: str = ""
    review_note: str = ""
    review_method: str = ""
    review_rationale: str = ""
    source_assessments: List[Dict[str, Any]] = field(default_factory=list)
    claim_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=_now)
    accepted_at: str = ""

    def validate(self) -> None:
        if self.domain not in DOMAINS:
            raise ValueError(f"domain must be one of {sorted(DOMAINS)}")
        if self.claim_kind not in CLAIM_KINDS:
            raise ValueError(f"claim_kind must be one of {sorted(CLAIM_KINDS)}")
        if self.review_status not in REVIEW_STATUSES:
            raise ValueError(f"review_status must be one of {sorted(REVIEW_STATUSES)}")
        if not self.text.strip():
            raise ValueError("claim text must not be empty")
        if not self.evidence:
            raise ValueError("every claim must have at least one evidence location")
        if self.confidence is not None and not 0 <= self.confidence <= 1:
            raise ValueError("confidence must be between 0 and 1")
        for location in self.evidence:
            location.validate()
        if self.review_status == "accepted" and not (self.reviewer and self.accepted_at):
            raise ValueError("accepted claims require reviewer identity and accepted_at")


@dataclass
class ClaimRelation:
    """An explicit relation between two claims, including unresolved conflicts."""
    claim_id_a: str
    claim_id_b: str
    relation_type: str
    explanation: str
    status: str = "unresolved"
    relation_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=_now)

    def validate(self) -> None:
        if self.claim_id_a == self.claim_id_b:
            raise ValueError("a claim cannot contradict itself")
        if self.relation_type not in CONTRADICTION_TYPES:
            raise ValueError(f"relation_type must be one of {sorted(CONTRADICTION_TYPES)}")
        if self.status not in {"unresolved", "reviewed", "resolved", "not_a_conflict"}:
            raise ValueError("unsupported contradiction review status")



SOURCE_TRUST_LEVELS = {"high", "medium", "low", "unverified"}
SOURCE_CATEGORIES = {
    "government_archive", "university", "peer_reviewed",
    "museum_library", "recognized_expert", "practitioner",
    "publisher", "general_website", "social_media", "unknown",
}


@dataclass
class SourceTrustAssessment:
    """Claim-specific assessment of a source's authority and reliability."""
    source_id: str
    category: str
    trust_level: str
    authority_scope: str
    rationale: str
    verification_basis: str
    independence_group: str = ""
    verified_identity: bool = False
    registry_profile_version: Optional[int] = None
    registry_status: str = "not_configured"

    def validate(self) -> None:
        if self.category not in SOURCE_CATEGORIES:
            raise ValueError("unsupported source category")
        if self.trust_level not in SOURCE_TRUST_LEVELS:
            raise ValueError("unsupported source trust level")
        if not all((self.source_id, self.authority_scope, self.rationale,
                    self.verification_basis)):
            raise ValueError("source trust assessment requires scope, rationale and verification basis")
        if self.trust_level == "high" and not self.verified_identity:
            raise ValueError("high-trust sources require verified institutional/author identity")


class ClaimReviewBackend:
    """Backend contract: review_claim(claim_dict) returns decision and source assessments."""
    def review_claim(self, claim: dict, inspected_sources: List[dict]) -> dict:
        raise NotImplementedError


class AgentClaimReviewAgent:
    """Autonomous first-line reviewer; human review remains an escalation path."""
    def __init__(self, backend, reviewer_id="claim-evidence-review-agent",
                 source_registry=None):
        self.backend = backend
        self.reviewer_id = reviewer_id
        self.source_registry = source_registry

    def review(self, claim: KnowledgeClaim, inspected_sources: List[dict]) -> dict:
        claim.validate()
        if self.backend is None:
            raise RuntimeError("A claim-review backend is required for agent review")
        source_map = {item["source_id"]: item for item in inspected_sources}
        for evidence in claim.evidence:
            source = source_map.get(evidence.source_id)
            if source is None:
                raise ValueError("Claim evidence source was not inspected for review")
            if source.get("uri") != evidence.source_uri:
                raise ValueError("Evidence URI does not match inspected source")
            normalize = lambda value: re.sub(r"\s+", " ", value).strip()
            if normalize(evidence.quote) not in normalize(source.get("text", "")):
                raise ValueError("Exact evidence quotation cannot be located in inspected source text")
        review_sources = []
        registry_matches = {}
        for source in inspected_sources:
            enriched = dict(source)
            if self.source_registry is not None:
                match = self.source_registry.resolve(source.get("uri", ""))
                enriched["trusted_source_registry"] = match
                registry_matches[source.get("source_id")] = match
            review_sources.append(enriched)
        raw = self.backend.review_claim(asdict(claim), review_sources)
        if not isinstance(raw, dict):
            raise TypeError("Claim review backend must return an object")
        assessments = [SourceTrustAssessment(**item) for item in raw.get("source_assessments", [])]
        for item in assessments:
            if self.source_registry is not None:
                match = registry_matches.get(item.source_id) or {
                    "registry_status": "unmatched", "profile": None
                }
                profile = match.get("profile") or {}
                item.registry_status = match.get("registry_status", "unmatched")
                item.registry_profile_version = profile.get("profile_version")
                # A category mismatch means the backend's source classification
                # conflicts with the independently recorded registry identity.
                if profile and profile.get("category") != item.category:
                    item.registry_status = "category_mismatch"
                # Registry establishes identity/provenance only. The backend
                # must still assess whether its authority scope supports this claim.
                if item.registry_status != "verified":
                    item.verified_identity = False
                    # Preserve the backend's rationale but downgrade its trust
                    # label until registry identity is current and consistent.
                    if item.trust_level == "high":
                        item.trust_level = "unverified"
            item.validate()
        expected = {item.source_id for item in claim.evidence}
        assessed = {item.source_id for item in assessments}
        if assessed != expected:
            raise ValueError("Agent must assess every cited source and no unrelated source")
        decision = str(raw.get("decision", "deferred"))
        if decision not in {"accepted", "rejected", "revision_requested", "deferred"}:
            raise ValueError("unsupported agent review decision")
        # Conservative deterministic acceptance gate. One verified high-trust
        # source or two independent medium-trust sources are required.
        high = any(
            x.trust_level == "high" and x.verified_identity
            and (self.source_registry is None or x.registry_status == "verified")
            for x in assessments
        )
        medium_groups = {
            x.independence_group for x in assessments
            if x.trust_level == "medium" and x.independence_group
        }
        corroborated = len(medium_groups) >= 2
        if decision == "accepted" and not (high or corroborated):
            decision = "deferred"
        rationale = str(raw.get("rationale", "")).strip()
        if not rationale:
            raise ValueError("agent review must explain its decision")
        return {
            "decision": decision,
            "reviewer": self.reviewer_id,
            "review_method": "agent",
            "rationale": rationale,
            "source_assessments": [asdict(x) for x in assessments],
            "reviewed_at": _now(),
        }

class ClaimExtractionBackend:
    """Protocol-like base class: implement extract(question, inspected_sources)."""
    def extract(self, question: str, inspected_sources: List[dict]) -> List[dict]:
        raise NotImplementedError


class ClaimLevelKnowledgeAgent:
    """Turns already-read source pages into evidence-linked review candidates."""
    def __init__(self, backend=None):
        self.backend = backend

    def extract(self, question: str, inspected_sources: List[dict]) -> List[KnowledgeClaim]:
        if self.backend is None:
            return []
        raw = self.backend.extract(question, inspected_sources)
        if not isinstance(raw, list):
            raise TypeError("Extraction backend must return a list of claim objects")
        claims = []
        for item in raw:
            if not isinstance(item, dict):
                raise TypeError("Each extracted claim must be an object")
            evidence = [EvidenceLocation(**entry) for entry in item.get("evidence", [])]
            claim = KnowledgeClaim(
                text=str(item.get("text", "")),
                domain=str(item.get("domain", "")),
                claim_kind=str(item.get("claim_kind", "")),
                evidence=evidence,
                scope_level=str(item.get("scope_level", "")),
                script=str(item.get("script", "")),
                tradition_or_style=str(item.get("tradition_or_style", "")),
                historical_period=str(item.get("historical_period", "")),
                qualifications=[str(x) for x in item.get("qualifications", [])],
                uncertainty=str(item.get("uncertainty", "")),
                confidence=item.get("confidence"),
            )
            claim.validate()
            claims.append(claim)
        return claims


class ClaimReviewQueue:
    """Append-only JSONL review queue; updates are recorded as new events."""
    def __init__(self, path: str):
        self.path = Path(path)

    def submit(self, claims: Iterable[KnowledgeClaim]) -> int:
        count = 0
        for claim in claims:
            claim.validate()
            if claim.review_status != "pending":
                raise ValueError("only pending claims may be submitted")
            self._append({"event": "claim_submitted", "claim": asdict(claim), "at": _now()})
            count += 1
        return count

    def review(self, claim: KnowledgeClaim, status: str, reviewer: str, note: str = "",
               review_method: str = "human", source_assessments: Optional[List[dict]] = None) -> None:
        if status not in REVIEW_STATUSES - {"pending"}:
            raise ValueError("review status must be a reviewer decision")
        if not reviewer.strip():
            raise ValueError("reviewer is required")
        claim.review_status = status
        claim.reviewer = reviewer
        claim.review_note = note
        claim.review_method = review_method
        claim.review_rationale = note
        claim.source_assessments = source_assessments or []
        if status == "accepted":
            claim.accepted_at = _now()
        claim.validate()
        self._append({"event": "claim_reviewed", "claim": asdict(claim), "at": _now()})

    def _append(self, record: Dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")


class AcceptedKnowledgeCorpus:
    """Append accepted claims only; no extraction or pending claim can enter."""
    def __init__(self, path: str):
        self.path = Path(path)

    def promote(self, claim: KnowledgeClaim) -> None:
        claim.validate()
        if claim.review_status != "accepted":
            raise ValueError("only explicitly accepted claims can be promoted")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({
                "record_type": "accepted_knowledge_claim",
                "schema_version": "1.0.0",
                "claim": asdict(claim),
                "promoted_at": _now(),
            }, ensure_ascii=False) + "\n")


def detect_candidate_contradictions(claims: Iterable[KnowledgeClaim], backend=None) -> List[ClaimRelation]:
    """Use a supplied comparator; never infer contradiction from keyword overlap."""
    claims = list(claims)
    if backend is None:
        return []
    raw = backend.compare(claims)
    relations = [ClaimRelation(**item) for item in raw]
    known = {claim.claim_id for claim in claims}
    for relation in relations:
        relation.validate()
        if relation.claim_id_a not in known or relation.claim_id_b not in known:
            raise ValueError("contradiction relation references an unknown claim")
    return relations
