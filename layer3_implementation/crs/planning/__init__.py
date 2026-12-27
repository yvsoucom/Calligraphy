# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

"""Typed, implementation-neutral Character Realization Plan (CRP) contracts."""

from .alternatives import AlternativeCandidate, AlternativeGroup, AlternativeState, SelectionMode
from .constraints import Constraint, EpistemicStatus, SemanticBinding
from .frames import CoordinateFrame, CoordinateTransform, FrameKind, validate_frame_graph
from .models import CharacterPlan, CharacterRealizationPlan, ComponentPlan, PlanStatus, StrokePlan
from .provenance import DerivationActivity, PinnedIdentity, ProvenanceRecord
from .relations import Interval, Operand, OperandKind, Relation, RelationKind

__all__ = [
    "AlternativeCandidate", "AlternativeGroup", "AlternativeState", "SelectionMode",
    "Constraint", "EpistemicStatus", "SemanticBinding",
    "CoordinateFrame", "CoordinateTransform", "FrameKind", "validate_frame_graph",
    "CharacterPlan", "CharacterRealizationPlan", "ComponentPlan", "PlanStatus", "StrokePlan",
    "DerivationActivity", "PinnedIdentity", "ProvenanceRecord",
    "Interval", "Operand", "OperandKind", "Relation", "RelationKind",
]
