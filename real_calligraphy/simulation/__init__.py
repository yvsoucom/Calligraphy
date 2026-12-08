"""Composable CWSR stroke execution and knowledge-guidance primitives."""

from .engine import STYLE_EXECUTION_PROFILES, simulate_stroke, progressive_frames
from ..knowledge import build_execution_guidance

__all__ = [
    "STYLE_EXECUTION_PROFILES",
    "simulate_stroke",
    "progressive_frames",
    "build_execution_guidance",
]
