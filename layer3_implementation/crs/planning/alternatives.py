# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

"""Auditable alternative groups with explicit single/multi-select semantics."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class AlternativeState(str, Enum):
    PROPOSED = "PROPOSED"
    SELECTED = "SELECTED"
    REJECTED = "REJECTED"
    SUPERSEDED = "SUPERSEDED"


class SelectionMode(str, Enum):
    SINGLE = "SINGLE"
    MULTI = "MULTI"


@dataclass(frozen=True)
class AlternativeCandidate:
    candidate_id: str
    revision: str
    state: AlternativeState = AlternativeState.PROPOSED
    depends_on: tuple[str, ...] = ()
    review_event_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.candidate_id or not self.revision:
            raise ValueError("candidate_id and revision must be non-empty")
        if self.candidate_id in self.depends_on:
            raise ValueError("candidate cannot depend on itself")
        if len(set(self.depends_on)) != len(self.depends_on):
            raise ValueError("candidate dependencies must be unique")
        if self.state in {AlternativeState.SELECTED, AlternativeState.REJECTED, AlternativeState.SUPERSEDED}:
            if not self.review_event_ids:
                raise ValueError("a decided candidate requires at least one review event")


@dataclass(frozen=True)
class AlternativeGroup:
    group_id: str
    revision: str
    selection_mode: SelectionMode
    candidates: tuple[AlternativeCandidate, ...]
    decision_revision: str | None = None

    def __post_init__(self) -> None:
        if not self.group_id or not self.revision:
            raise ValueError("group_id and revision must be non-empty")
        ids = [candidate.candidate_id for candidate in self.candidates]
        if len(ids) != len(set(ids)):
            raise ValueError("candidate IDs must be unique within an alternative group")
        known = set(ids)
        for candidate in self.candidates:
            unknown = set(candidate.depends_on) - known
            if unknown:
                raise ValueError(f"{candidate.candidate_id}: unknown dependencies {sorted(unknown)}")
        selected = [c for c in self.candidates if c.state == AlternativeState.SELECTED]
        if self.selection_mode == SelectionMode.SINGLE and len(selected) > 1:
            raise ValueError("single-select group cannot have multiple selected candidates")
        if selected and not self.decision_revision:
            raise ValueError("selected alternatives require an explicit decision_revision")
        self._validate_dependency_acyclicity()

    def _validate_dependency_acyclicity(self) -> None:
        by_id = {c.candidate_id: c for c in self.candidates}
        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(candidate_id: str) -> None:
            if candidate_id in visiting:
                raise ValueError(f"alternative dependency cycle at {candidate_id}")
            if candidate_id in visited:
                return
            visiting.add(candidate_id)
            for dependency in by_id[candidate_id].depends_on:
                visit(dependency)
            visiting.remove(candidate_id)
            visited.add(candidate_id)

        for candidate_id in by_id:
            visit(candidate_id)
