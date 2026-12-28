# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

"""Immutable Character Realization Plan data models."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .alternatives import AlternativeGroup
from .constraints import Constraint
from .frames import CoordinateFrame, CoordinateTransform
from .provenance import ProvenanceRecord
from .relations import Relation


class PlanStatus(str, Enum):
    READY = "READY"
    PARTIALLY_RESOLVED = "PARTIALLY_RESOLVED"
    UNRESOLVED = "UNRESOLVED"
    UNSUPPORTED = "UNSUPPORTED"


@dataclass(frozen=True)
class PlanDiagnostic:
    diagnostic_id: str
    severity: str
    code: str
    message: str
    source_refs: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not all((self.diagnostic_id, self.code, self.message)):
            raise ValueError("diagnostic ID, code and message are required")
        if self.severity not in {"INFO", "WARNING", "ERROR"}:
            raise ValueError("severity must be INFO, WARNING or ERROR")


@dataclass(frozen=True)
class StrokePlan:
    stroke_id: str
    source_event_ref: str
    status: PlanStatus
    constraint_refs: tuple[str, ...] = ()
    provenance_ref: str | None = None


@dataclass(frozen=True)
class ComponentPlan:
    component_id: str
    source_event_ref: str
    status: PlanStatus
    child_component_ids: tuple[str, ...] = ()
    stroke_plans: tuple[StrokePlan, ...] = ()
    constraint_refs: tuple[str, ...] = ()
    provenance_ref: str | None = None


@dataclass(frozen=True)
class CharacterPlan:
    character_id: str
    source_event_ref: str
    target_frame_id: str
    method_id: str | None
    status: PlanStatus
    components: tuple[ComponentPlan, ...] = ()
    strokes: tuple[StrokePlan, ...] = ()
    constraint_refs: tuple[str, ...] = ()
    unresolved_reasons: tuple[str, ...] = ()
    provenance_ref: str | None = None

    def __post_init__(self) -> None:
        if not all((self.character_id, self.source_event_ref, self.target_frame_id)):
            raise ValueError("character plan requires source identity and target frame")
        if self.status == PlanStatus.READY and self.unresolved_reasons:
            raise ValueError("READY character plan cannot carry unresolved reasons")
        if self.status in {PlanStatus.UNRESOLVED, PlanStatus.UNSUPPORTED} and not self.unresolved_reasons:
            raise ValueError("unresolved/unsupported character plan requires explicit reasons")


@dataclass(frozen=True)
class RelationGraph:
    relations: tuple[Relation, ...] = ()


@dataclass(frozen=True)
class UncertaintySet:
    unresolved_constraint_ids: tuple[str, ...] = ()
    alternative_groups: tuple[AlternativeGroup, ...] = ()
    diagnostics: tuple[PlanDiagnostic, ...] = ()


@dataclass(frozen=True)
class CharacterRealizationPlan:
    plan_id: str
    plan_version: str
    source_score_ref: str
    status: PlanStatus
    frames: tuple[CoordinateFrame, ...]
    transforms: tuple[CoordinateTransform, ...]
    constraints: tuple[Constraint, ...]
    characters: tuple[CharacterPlan, ...]
    relation_graph: RelationGraph
    provenance: ProvenanceRecord
    uncertainty: UncertaintySet = UncertaintySet()

    def __post_init__(self) -> None:
        if not all((self.plan_id, self.plan_version, self.source_score_ref)):
            raise ValueError("plan identity, version and source score reference are required")
        ids = [frame.frame_id for frame in self.frames]
        if len(ids) != len(set(ids)):
            raise ValueError("plan frame IDs must be unique")
        constraint_ids = [item.constraint_id for item in self.constraints]
        if len(constraint_ids) != len(set(constraint_ids)):
            raise ValueError("plan constraint IDs must be unique")
        character_ids = [item.character_id for item in self.characters]
        if len(character_ids) != len(set(character_ids)):
            raise ValueError("plan character IDs must be unique")
