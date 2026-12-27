# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

"""Typed spatial/topological relation vocabulary for CRP.

Only relations with explicit operand, direction and value semantics are executable.
Unknown relation names are rejected rather than interpreted heuristically.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from math import isfinite


class OperandKind(str, Enum):
    FRAME = "FRAME"
    REGION = "REGION"
    POINT = "POINT"
    DISTANCE = "DISTANCE"
    RATIO = "RATIO"
    AREA = "AREA"
    INTERVAL = "INTERVAL"


class RelationKind(str, Enum):
    INSIDE = "inside"
    CONTAINS = "contains"
    OVERLAPS = "overlaps"
    NEAR = "near"
    ADJACENT = "adjacent"
    TOUCHES = "touches"
    CROSSES = "crosses"
    CROSSES_OVER = "crosses_over"
    CROSSES_UNDER = "crosses_under"
    SPACING = "spacing"
    PROPORTION = "proportion"
    NEGATIVE_SPACE = "negative_space"
    ALIGNED = "aligned"


@dataclass(frozen=True)
class Operand:
    operand_id: str
    kind: OperandKind
    reference_id: str
    frame_id: str | None = None

    def __post_init__(self) -> None:
        if not self.operand_id or not self.reference_id:
            raise ValueError("operand_id and reference_id must be non-empty")


@dataclass(frozen=True)
class Interval:
    lower: float
    upper: float
    lower_inclusive: bool = True
    upper_inclusive: bool = True
    units: str | None = None

    def __post_init__(self) -> None:
        if not isfinite(self.lower) or not isfinite(self.upper) or self.lower > self.upper:
            raise ValueError("interval bounds must be finite and lower <= upper")
        if self.lower == self.upper and not (self.lower_inclusive and self.upper_inclusive):
            raise ValueError("a zero-width interval must include its single value")


@dataclass(frozen=True)
class Relation:
    relation_id: str
    kind: RelationKind
    operands: tuple[Operand, ...]
    frame_id: str | None = None
    value: float | Interval | None = None
    units: str | None = None
    tolerance: float | None = None

    def __post_init__(self) -> None:
        if not self.relation_id:
            raise ValueError("relation_id must be non-empty")
        if len({o.operand_id for o in self.operands}) != len(self.operands):
            raise ValueError("relation operand IDs must be unique")
        if self.kind in {RelationKind.INSIDE, RelationKind.CONTAINS, RelationKind.OVERLAPS,
                         RelationKind.NEAR, RelationKind.ADJACENT, RelationKind.TOUCHES,
                         RelationKind.CROSSES, RelationKind.CROSSES_OVER, RelationKind.CROSSES_UNDER,
                         RelationKind.SPACING, RelationKind.PROPORTION, RelationKind.ALIGNED}:
            if len(self.operands) != 2:
                raise ValueError(f"{self.kind.value} requires exactly two operands")
        elif self.kind == RelationKind.NEGATIVE_SPACE:
            if len(self.operands) not in {1, 2}:
                raise ValueError("negative_space requires one region or a pair of bounding operands")
        if self.kind in {RelationKind.INSIDE, RelationKind.CONTAINS, RelationKind.OVERLAPS,
                         RelationKind.ADJACENT, RelationKind.TOUCHES}:
            if any(o.kind not in {OperandKind.REGION, OperandKind.FRAME} for o in self.operands):
                raise ValueError(f"{self.kind.value} requires region/frame operands")
        if self.kind in {RelationKind.NEAR, RelationKind.SPACING}:
            if not self.units:
                raise ValueError(f"{self.kind.value} requires explicit distance units")
            if self.value is None:
                raise ValueError(f"{self.kind.value} requires an explicit distance value or interval")
        if self.kind == RelationKind.PROPORTION:
            if not isinstance(self.value, (float, int)) or self.value <= 0:
                raise ValueError("proportion requires a positive numeric ratio")
            if self.units not in {None, "ratio"}:
                raise ValueError("proportion units must be omitted or 'ratio'")
        if self.kind == RelationKind.NEGATIVE_SPACE and self.value is not None:
            if not isinstance(self.value, (float, int)) or self.value < 0:
                raise ValueError("negative-space area must be non-negative")
        if self.tolerance is not None and (not isfinite(self.tolerance) or self.tolerance < 0):
            raise ValueError("tolerance must be finite and non-negative")
        if isinstance(self.value, (float, int)) and not isfinite(float(self.value)):
            raise ValueError("relation value must be finite")


SYMMETRIC_RELATIONS = frozenset({
    RelationKind.OVERLAPS, RelationKind.NEAR, RelationKind.ADJACENT,
    RelationKind.TOUCHES, RelationKind.CROSSES, RelationKind.SPACING,
    RelationKind.PROPORTION, RelationKind.ALIGNED,
})
INVERSE_RELATIONS = {
    RelationKind.INSIDE: RelationKind.CONTAINS,
    RelationKind.CONTAINS: RelationKind.INSIDE,
    RelationKind.CROSSES_OVER: RelationKind.CROSSES_UNDER,
    RelationKind.CROSSES_UNDER: RelationKind.CROSSES_OVER,
}
