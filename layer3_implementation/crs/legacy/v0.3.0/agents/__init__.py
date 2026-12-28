"""Performer-neutral CRS realization-agent contracts."""
from .protocols import (
    AgentCapabilities,
    AgentKind,
    AgentSelection,
    RealizationAgent,
    RealizationRequest,
    RealizationResult,
    select_agents,
)

__all__ = [
    "AgentCapabilities", "AgentKind", "AgentSelection",
    "RealizationAgent", "RealizationRequest", "RealizationResult",
    "select_agents",
]
