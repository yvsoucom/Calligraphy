"""Independent brush-action execution and qualitative dynamics simulation."""
from .brush_engine import compile_brush_actions
from .dynamics import simulate_brush_dynamics

__all__ = ["compile_brush_actions", "simulate_brush_dynamics"]
