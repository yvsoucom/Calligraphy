# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

"""Typed CRP constraints and optional Layer-2 semantic bindings."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .relations import Relation


class EpistemicStatus(str, Enum):
    AUTHORED = "AUTHORED"
    REVIEWED = "REVIEWED"
    SOURCED = "SOURCED"
    PROFILE_CONFIGURED = "PROFILE_CONFIGURED"
    ALGORITHM_INFERRED = "ALGORITHM_INFERRED"
    UNRESOLVED = "UNRESOLVED"
    UNSUPPORTED = "UNSUPPORTED"


@dataclass(frozen=True)
class SemanticBinding:
    taxonomy_domain: str
    concept_id: str
    taxonomy_version: str
    mapping_rule_id: str
    mapping_rule_version: str
    source_score_event_id: str | None = None
    source_field_pointer: str | None = None
    source_scope: str | None = None
    provenance_ref: str | None = None

    def __post_init__(self) -> None:
        if self.taxonomy_domain not in {"WORK", "RHYTHM", "PERFORMANCE"}:
            raise ValueError("taxonomy_domain must be WORK, RHYTHM or PERFORMANCE")
        required = (self.concept_id, self.taxonomy_version, self.mapping_rule_id, self.mapping_rule_version)
        if not all(value and value.strip() for value in required):
            raise ValueError("semantic binding requires exact concept, taxonomy version and mapping-rule identity")
        if self.source_field_pointer is not None and not self.source_field_pointer.startswith("/"):
            raise ValueError("source_field_pointer must be a JSON Pointer")


@dataclass(frozen=True)
class Constraint:
    constraint_id: str
    scope_id: str
    relation: Relation
    epistemic_status: EpistemicStatus
    semantic_binding: SemanticBinding | None = None
    inheritance_policy_id: str | None = None

    def __post_init__(self) -> None:
        if not self.constraint_id or not self.scope_id:
            raise ValueError("constraint_id and scope_id must be non-empty")
        if self.inheritance_policy_id == "":
            raise ValueError("inheritance_policy_id must be omitted or non-empty")
