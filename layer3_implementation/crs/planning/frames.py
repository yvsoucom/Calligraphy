# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

"""Coordinate-frame declarations and explicit affine transforms for CRP."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from math import isfinite
from typing import Iterable, Mapping


class FrameKind(str, Enum):
    PAGE = "PAGE"
    LAYOUT = "LAYOUT"
    LINE = "LINE"
    CHARACTER = "CHARACTER"
    COMPONENT = "COMPONENT"
    STROKE = "STROKE"
    GRID = "GRID"


_SPATIAL_PARENT = {
    FrameKind.PAGE: {None},
    FrameKind.LAYOUT: {FrameKind.PAGE},
    FrameKind.LINE: {FrameKind.PAGE, FrameKind.LAYOUT},
    FrameKind.CHARACTER: {FrameKind.LINE, FrameKind.LAYOUT, FrameKind.PAGE},
    FrameKind.COMPONENT: {FrameKind.CHARACTER, FrameKind.COMPONENT},
    FrameKind.STROKE: {FrameKind.CHARACTER, FrameKind.COMPONENT},
    FrameKind.GRID: {FrameKind.CHARACTER, FrameKind.LINE, FrameKind.LAYOUT, FrameKind.PAGE},
}


@dataclass(frozen=True)
class CoordinateFrame:
    frame_id: str
    kind: FrameKind
    parent_frame_id: str | None = None
    grid_anchor_frame_id: str | None = None
    origin: str = "upper_left"
    x_axis: str = "right"
    y_axis: str = "down"
    units: str = "normalized"
    domain: tuple[float, float, float, float] | None = None

    def __post_init__(self) -> None:
        if not self.frame_id.strip():
            raise ValueError("frame_id must be non-empty")
        if self.kind == FrameKind.GRID:
            if self.grid_anchor_frame_id is None:
                raise ValueError("GRID frames require exactly one declared anchor frame")
            if self.parent_frame_id is not None:
                raise ValueError("GRID frames use grid_anchor_frame_id, not parent_frame_id")
        elif self.grid_anchor_frame_id is not None:
            raise ValueError("only GRID frames may declare grid_anchor_frame_id")
        if self.kind == FrameKind.PAGE and self.parent_frame_id is not None:
            raise ValueError("PAGE is a root spatial frame")
        if self.domain is not None:
            if len(self.domain) != 4 or not all(isfinite(v) for v in self.domain):
                raise ValueError("domain must contain four finite values")
            x0, y0, x1, y1 = self.domain
            if x1 <= x0 or y1 <= y0:
                raise ValueError("frame domain must have positive width and height")


@dataclass(frozen=True)
class CoordinateTransform:
    transform_id: str
    source_frame_id: str
    target_frame_id: str
    matrix: tuple[float, float, float, float, float, float]

    def __post_init__(self) -> None:
        if not all((self.transform_id, self.source_frame_id, self.target_frame_id)):
            raise ValueError("transform and frame IDs must be non-empty")
        if len(self.matrix) != 6 or not all(isfinite(v) for v in self.matrix):
            raise ValueError("2D affine transform requires six finite coefficients")
        a, b, c, d, e, f = self.matrix
        if abs(a * d - b * c) < 1e-12:
            raise ValueError("coordinate transform must be invertible")

    def apply(self, point: tuple[float, float]) -> tuple[float, float]:
        x, y = point
        a, b, c, d, e, f = self.matrix
        return (a * x + c * y + e, b * x + d * y + f)

    def then(self, following: "CoordinateTransform") -> "CoordinateTransform":
        if self.target_frame_id != following.source_frame_id:
            raise ValueError("transform frames do not compose")
        a, b, c, d, e, f = self.matrix
        g, h, i, j, k, l = following.matrix
        return CoordinateTransform(
            transform_id=f"{self.transform_id}+{following.transform_id}",
            source_frame_id=self.source_frame_id,
            target_frame_id=following.target_frame_id,
            matrix=(
                g * a + i * b, h * a + j * b,
                g * c + i * d, h * c + j * d,
                g * e + i * f + k, h * e + j * f + l,
            ),
        )


def validate_frame_graph(frames: Iterable[CoordinateFrame]) -> None:
    """Validate unique IDs, parent/anchor references, allowed parent kinds and acyclicity."""
    by_id: dict[str, CoordinateFrame] = {}
    for frame in frames:
        if frame.frame_id in by_id:
            raise ValueError(f"duplicate frame_id: {frame.frame_id}")
        by_id[frame.frame_id] = frame

    for frame in by_id.values():
        reference = frame.grid_anchor_frame_id if frame.kind == FrameKind.GRID else frame.parent_frame_id
        allowed = _SPATIAL_PARENT[frame.kind]
        if reference is None:
            if None not in allowed:
                raise ValueError(f"{frame.frame_id}: missing explicit parent/anchor")
            continue
        parent = by_id.get(reference)
        if parent is None:
            raise ValueError(f"{frame.frame_id}: unknown parent/anchor {reference}")
        if parent.kind not in allowed - {None}:
            raise ValueError(f"{frame.frame_id}: invalid parent kind {parent.kind.value}")

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(frame_id: str) -> None:
        if frame_id in visiting:
            raise ValueError(f"coordinate-frame cycle at {frame_id}")
        if frame_id in visited:
            return
        visiting.add(frame_id)
        frame = by_id[frame_id]
        parent_id = frame.grid_anchor_frame_id if frame.kind == FrameKind.GRID else frame.parent_frame_id
        if parent_id is not None:
            visit(parent_id)
        visiting.remove(frame_id)
        visited.add(frame_id)

    for frame_id in by_id:
        visit(frame_id)


def require_transform(
    transforms: Mapping[tuple[str, str], CoordinateTransform],
    source_frame_id: str,
    target_frame_id: str,
) -> CoordinateTransform:
    """Return an explicitly declared transform; never assumes identity."""
    if source_frame_id == target_frame_id:
        raise ValueError("same-frame identity must be explicit when a transform is required")
    try:
        return transforms[(source_frame_id, target_frame_id)]
    except KeyError as exc:
        raise ValueError(f"missing explicit transform {source_frame_id} -> {target_frame_id}") from exc
