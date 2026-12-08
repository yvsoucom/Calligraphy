"""Brush-action execution and procedural visualization backends."""
from .artistic import simulate_artistic_writing
from .brush_engine import compile_brush_actions
from .dynamics import simulate_brush_dynamics
from .renderer import render_brush_svg

__all__ = [
    "compile_brush_actions",
    "simulate_brush_dynamics",
    "simulate_artistic_writing",
    "render_brush_svg",
]
