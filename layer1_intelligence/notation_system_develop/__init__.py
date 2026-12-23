"""Research, design, validation, and evolution of notation systems."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from .research_models import CodeOptimizationProposal, EvidenceRecord, NotationChangeProposal, SourceRecord
from .research_workflow import discover_sources, record_evidence
from .research_agents import EvidenceSynthesizer, NotationProposalAgent, NotationResearchAgent, ResearchPlanner
from .notation_system_agent import AgentPlan, AgentRequest, AgentResult, AgentRouter, NotationSystemAgent

__all__ = [
    "CodeOptimizationProposal", "EvidenceRecord", "NotationChangeProposal", "SourceRecord",
    "discover_sources", "record_evidence", "EvidenceSynthesizer", "NotationProposalAgent",
    "NotationResearchAgent", "ResearchPlanner", "AgentRequest", "AgentResult",
    "NotationSystemAgent", "AgentPlan", "AgentRouter",
]
