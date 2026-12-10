# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Proposal gates for notation evolution and code optimization.

This module records proposed improvements. It deliberately does not rewrite the
active notation specification or source code automatically.
"""

from .research_models import CodeOptimizationProposal, NotationChangeProposal


def review_notation_proposal(proposal: NotationChangeProposal) -> NotationChangeProposal:
    """Move a proposal into review; evidence and validation remain explicit."""
    if proposal.status not in {"PROPOSED", "UNDER_REVIEW"}:
        raise ValueError("Only proposed changes can enter review")
    proposal.status = "UNDER_REVIEW"
    return proposal


def accept_notation_proposal(
    proposal: NotationChangeProposal,
    *,
    reviewer: str,
    validation_results: list,
) -> NotationChangeProposal:
    """Accept only after a named review and recorded validation results."""
    if not reviewer.strip():
        raise ValueError("A reviewer identity is required")
    if not validation_results or not proposal.validation_plan:
        raise ValueError("Validation plan and results are required")
    proposal.reviewer = reviewer
    proposal.validation_results = [str(item) for item in validation_results]
    proposal.status = "ACCEPTED"
    return proposal


def review_code_optimization(
    proposal: CodeOptimizationProposal,
) -> CodeOptimizationProposal:
    """Mark a code improvement as under review without modifying source files."""
    if proposal.status != "PROPOSED":
        raise ValueError("Only proposed code changes can enter review")
    proposal.status = "UNDER_REVIEW"
    return proposal


def mark_code_implemented(
    proposal: CodeOptimizationProposal,
) -> CodeOptimizationProposal:
    if proposal.status != "UNDER_REVIEW":
        raise ValueError("Code proposal must be under review before implementation")
    proposal.status = "IMPLEMENTED"
    return proposal


def mark_code_validated(
    proposal: CodeOptimizationProposal,
    *,
    test_results: list,
) -> CodeOptimizationProposal:
    if proposal.status != "IMPLEMENTED":
        raise ValueError("Only implemented code proposals can be validated")
    if not test_results:
        raise ValueError("Validation requires recorded test results")
    proposal.validation_results = [str(item) for item in test_results]
    proposal.status = "VALIDATED"
    return proposal
