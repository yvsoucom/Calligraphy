"""Neutral interfaces for human, robot, computer, and hybrid realization.

Selection is a runtime decision. It never edits the CRS source instance.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Protocol, Sequence


class AgentKind(str, Enum):
    HUMAN = "human"
    ROBOT = "robot"
    COMPUTER = "computer"
    HYBRID = "hybrid"


@dataclass(frozen=True)
class AgentCapabilities:
    kinds: frozenset[AgentKind]
    capabilities: frozenset[str] = frozenset()
    constraints: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class RealizationRequest:
    crs_instance_id: str
    task_ids: tuple[str, ...]
    requested_capabilities: frozenset[str] = frozenset()
    constraints: dict[str, Any] = field(default_factory=dict)
    source_instance_digest: str | None = None


@dataclass(frozen=True)
class RealizationResult:
    agent_id: str
    agent_kind: AgentKind
    completed_task_ids: tuple[str, ...] = ()
    unsupported_requirements: tuple[str, ...] = ()
    unresolved_work: tuple[str, ...] = ()
    artifacts: tuple[dict[str, Any], ...] = ()
    provenance: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class AgentSelection:
    selected_agent_ids: tuple[str, ...]
    supported_capabilities: frozenset[str]
    unsupported_capabilities: frozenset[str]
    notes: tuple[str, ...] = ()


class RealizationAgent(Protocol):
    """A human-facing adapter, robot controller, computer engine, or coordinator."""

    @property
    def agent_id(self) -> str: ...

    @property
    def kind(self) -> AgentKind: ...

    @property
    def capabilities(self) -> AgentCapabilities: ...

    def realize(self, request: RealizationRequest,
                crs_instance: dict[str, Any]) -> RealizationResult:
        """Return a result without mutating crs_instance or its nested objects."""
        ...


def select_agents(
    agents: Sequence[RealizationAgent],
    request: RealizationRequest,
) -> AgentSelection:
    """Select agents that collectively cover requested capabilities.

    This is a capability match, not a claim that a selected agent can complete
    every task. Constraints and task-specific support are checked by dispatch.
    """
    remaining = set(request.requested_capabilities)
    selected: list[str] = []
    covered: set[str] = set()
    for agent in agents:
        overlap = remaining.intersection(agent.capabilities.capabilities)
        if overlap:
            selected.append(agent.agent_id)
            covered.update(overlap)
            remaining.difference_update(overlap)
    return AgentSelection(
        selected_agent_ids=tuple(selected),
        supported_capabilities=frozenset(covered),
        unsupported_capabilities=frozenset(remaining),
        notes=("Selection is runtime-only; the CRS instance is not modified.",
               "A hybrid coordinator may combine multiple agent kinds."),
    )
