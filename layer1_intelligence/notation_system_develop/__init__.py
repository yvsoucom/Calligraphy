"""Research, design, validation, and evolution of notation systems."""

from .research_models import (
    CodeOptimizationProposal,
    EvidenceRecord,
    NotationChangeProposal,
    SourceRecord,
)
from .research_workflow import discover_sources, record_evidence

__all__ = [
    "CodeOptimizationProposal",
    "EvidenceRecord",
    "NotationChangeProposal",
    "SourceRecord",
    "discover_sources",
    "record_evidence",
]
