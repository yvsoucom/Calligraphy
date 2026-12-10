# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Typed records shared by notation research and system-evolution workflows."""

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import uuid4


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class SourceRecord:
    """A traceable external, local, or human-provided information source."""

    title: str
    uri: str = ""
    source_type: str = "web"
    publisher: str = ""
    accessed_at: str = field(default_factory=utc_now)
    evidence_scope: str = ""
    license: str = ""
    source_id: str = field(default_factory=lambda: str(uuid4()))
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EvidenceRecord:
    """A bounded claim extracted from a source; not an automatic truth assertion."""

    question: str
    claim: str
    source: SourceRecord
    evidence_kind: str = "observation"
    confidence: Optional[float] = None
    excerpt: str = ""
    limitations: str = ""
    evidence_id: str = field(default_factory=lambda: str(uuid4()))
    recorded_at: str = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        if self.evidence_kind not in {"observation", "inference", "opinion", "unknown"}:
            raise ValueError("Unsupported evidence_kind")
        if self.confidence is not None and not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0 and 1")


@dataclass
class NotationChangeProposal:
    """A proposed change to a notation system; never changes the active spec itself."""

    title: str
    rationale: str
    proposed_change: str
    target_system: str
    target_version: str = ""
    evidence_ids: List[str] = field(default_factory=list)
    compatibility_impact: str = "unknown"
    validation_plan: List[str] = field(default_factory=list)
    status: str = "PROPOSED"
    reviewer: str = ""
    validation_results: List[str] = field(default_factory=list)
    proposal_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        allowed = {"PROPOSED", "UNDER_REVIEW", "ACCEPTED", "REJECTED", "DEFERRED"}
        if self.status not in allowed:
            raise ValueError(f"status must be one of {sorted(allowed)}")
        if self.status == "ACCEPTED" and not self.validation_plan:
            raise ValueError("An accepted proposal must include a validation_plan")


@dataclass
class CodeOptimizationProposal:
    """A reviewable code improvement, separated from notation-spec changes."""

    target_path: str
    problem: str
    proposed_improvement: str
    expected_benefit: str
    tests_required: List[str] = field(default_factory=list)
    risk: str = "unknown"
    status: str = "PROPOSED"
    validation_results: List[str] = field(default_factory=list)
    proposal_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        if self.status not in {"PROPOSED", "UNDER_REVIEW", "IMPLEMENTED", "VALIDATED", "REJECTED"}:
            raise ValueError("Unsupported code optimization status")


def to_dict(record: Any) -> Dict[str, Any]:
    """Convert a research record (including nested dataclasses) to JSON data."""
    return asdict(record)
