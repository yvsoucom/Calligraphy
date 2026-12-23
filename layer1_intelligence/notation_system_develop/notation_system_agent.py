# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Single front door for Layer-1 notation research and optimization.

Applications submit one natural-language request to NotationSystemAgent. The
router selects a workflow and delegates to the existing specialist components.
An optional reasoning backend may classify intent and synthesize evidence.
Without one, conservative keyword routing is used. No route applies source-code
patches or adopts notation changes automatically.
"""
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional, Protocol

from .patch_proposals import create_patch_draft, review_python_file
from .research_agents import (
    EvidenceSynthesizer, NotationProposalAgent, NotationResearchAgent,
)
from .research_models import to_dict
from .research_workflow import JsonlResearchStore
from .claim_knowledge import AgentClaimReviewAgent, ClaimReviewQueue
from .trusted_source_registry import TrustedSourceRegistry
from .trusted_source_discovery import (
    ProfileProposalQueue, TrustedSourceDiscoveryAgent,
)
from .openai_compatible_source_verifier import OpenAICompatibleTrustedSourceVerifier
from .source_adapters import BraveWebSearch, HttpDocumentReader, LocalCatalogSearch


VALID_TASKS = {"auto", "research", "notation", "code-review", "patch-draft", "source-profile"}


@dataclass
class AgentRequest:
    """A user's natural-language task plus optional execution constraints."""
    instruction: str
    task: str = "auto"
    target_system: str = "Calligraphy Notation"
    target_version: str = ""
    target_path: str = ""
    replacement_text: str = ""
    use_web: bool = False
    catalog_path: str = "layer1_intelligence/knowledge/catalogs/script_reference_catalog.json"
    repository_root: str = "."
    read_limit: int = 5
    evidence_store: str = "layer1_intelligence/notation_system_develop/research_data/evidence.jsonl"
    claim_review_queue: str = "layer1_intelligence/notation_system_develop/research_data/claim_review.jsonl"
    trusted_source_registry: str = "layer1_intelligence/notation_system_develop/research_data/trusted_sources.jsonl"
    trusted_source_proposal_queue: str = "layer1_intelligence/notation_system_develop/research_data/trusted_source_proposals.jsonl"
    trusted_source_candidate: dict = field(default_factory=dict)
    trusted_source_queries: list = field(default_factory=list)
    trusted_source_review_days: int = 180


@dataclass
class AgentPlan:
    task: str
    rationale: str
    actions: list = field(default_factory=list)
    requires_human_review: bool = True


@dataclass
class AgentResult:
    status: str
    plan: AgentPlan
    research: Optional[dict] = None
    notation_proposals: list = field(default_factory=list)
    code_review: Optional[dict] = None
    patch_draft: str = ""
    limitations: list = field(default_factory=list)


class TaskRoutingBackend(Protocol):
    def route(self, instruction: str) -> dict:
        """Return {'task': one of VALID_TASKS excluding auto, 'rationale': str}."""


class AgentRouter:
    """Route a natural-language request conservatively."""

    def __init__(self, backend=None):
        self.backend = backend

    def route(self, request: AgentRequest) -> AgentPlan:
        if request.task not in VALID_TASKS:
            raise ValueError(f"task must be one of {sorted(VALID_TASKS)}")
        if request.task != "auto":
            task = request.task
            rationale = "Explicit task selected by caller."
        elif self.backend is not None:
            decision = self.backend.route(request.instruction)
            if not isinstance(decision, dict) or decision.get("task") not in VALID_TASKS - {"auto"}:
                raise ValueError("Routing backend returned an invalid task")
            task = decision["task"]
            rationale = str(decision.get("rationale", "Selected by reasoning backend."))
        else:
            text = request.instruction.casefold()
            if request.trusted_source_candidate or any(x in text for x in
                    ("trusted source profile", "verify source identity", "register trusted source",
                     "验证来源身份", "可信来源登记")):
                task = "source-profile"
                rationale = "Detected a trusted-source identity and publication verification request."
            elif request.replacement_text or any(x in text for x in
                    ("draft patch", "generate patch", "unified diff", "修改补丁", "生成补丁")):
                task = "patch-draft"
                rationale = "Detected an explicit patch-drafting request."
            elif request.target_path or any(x in text for x in
                    ("review code", "review this file", "optimize code", "代码审查", "优化代码")):
                task = "code-review"
                rationale = "Detected a source-code review request or target file."
            elif any(x in text for x in
                    ("notation", "script", "calligraphy", "stroke", "score",
                     "字法", "书法", "笔画", "章法", "行气", "符号系统")):
                task = "notation"
                rationale = "Detected a notation-design or calligraphy research request."
            else:
                task = "research"
                rationale = "Defaulted to source research because no specialized intent was detected."
        actions = {
            "research": ["discover sources", "read sources", "record evidence", "synthesize findings"],
            "notation": ["discover sources", "read sources", "record evidence", "synthesize findings",
                         "draft notation proposals"],
            "code-review": ["inspect Python source", "create code optimization proposal"],
            "patch-draft": ["compare supplied replacement text", "create reviewable unified diff"],
            "source-profile": ["discover official identity and publication records",
                               "read candidate pages", "verify cited profile evidence",
                               "propose or register a bounded trusted-source profile"],
        }[task]
        return AgentPlan(task=task, rationale=rationale, actions=actions)


class NotationSystemAgent:
    """One agent route that coordinates every current research-system capability."""

    def __init__(self, *, reasoning_backend=None, routing_backend=None,
                 claim_review_backend=None, trusted_source_verification_backend=None,
                 reader=None, providers=None):
        self.reasoning_backend = reasoning_backend
        self.routing_backend = routing_backend
        self.claim_review_backend = claim_review_backend
        self.trusted_source_verification_backend = (
            trusted_source_verification_backend
            if trusted_source_verification_backend is not None
            else OpenAICompatibleTrustedSourceVerifier.from_env(required=False)
        )
        self.reader = reader or HttpDocumentReader()
        self.providers = list(providers) if providers is not None else None

    def _providers(self, request):
        if self.providers is not None:
            return self.providers
        providers = []
        catalog = Path(request.catalog_path)
        if catalog.is_file():
            providers.append(LocalCatalogSearch(str(catalog)))
        if request.use_web:
            providers.append(BraveWebSearch())
        return providers

    def run(self, request: AgentRequest) -> AgentResult:
        if not request.instruction.strip():
            raise ValueError("instruction must not be empty")
        plan = AgentRouter(self.routing_backend).route(request)
        result = AgentResult(status="COMPLETED_WITH_REVIEW_REQUIRED", plan=plan)
        if plan.task in {"research", "notation"}:
            providers = self._providers(request)
            if not providers:
                raise RuntimeError(
                    "No source provider configured. Add a local catalog, inject providers, "
                    "or enable web search with BRAVE_SEARCH_API_KEY."
                )
            store = JsonlResearchStore(request.evidence_store)
            synthesizer = EvidenceSynthesizer(self.reasoning_backend)
            review_queue = ClaimReviewQueue(request.claim_review_queue)
            source_registry = TrustedSourceRegistry(request.trusted_source_registry)
            claim_reviewer = (
                AgentClaimReviewAgent(
                    self.claim_review_backend, source_registry=source_registry
                ) if self.claim_review_backend is not None else None
            )
            report = NotationResearchAgent(
                providers, self.reader, store=store, synthesizer=synthesizer,
                claim_review_queue=review_queue, claim_review_agent=claim_reviewer,
                fallback_on_empty=True,
            ).run(request.instruction, read_limit=max(1, min(request.read_limit, 20)))
            result.research = {
                "question": report.question,
                "sources": [to_dict(x) for x in report.sources],
                "inspected": report.inspected,
                "evidence": [to_dict(x) for x in report.evidence],
                "synthesis": report.synthesis,
                "claims": [to_dict(x) for x in report.claims],
                "selected_provider": report.selected_provider,
                "research_fallback_status": report.research_fallback_status,
                "limitations": list(report.limitations),
            }
            result.limitations.extend(report.limitations)
            if plan.task == "notation":
                proposals = NotationProposalAgent().propose(
                    report, request.target_system, request.target_version
                )
                result.notation_proposals = [to_dict(x) for x in proposals]
                if not proposals:
                    result.limitations.append(
                        "No notation proposal was generated. A reasoning backend must return "
                        "reviewed 'notation_proposals' entries; no proposal is inferred from search snippets."
                    )
        elif plan.task == "source-profile":
            if self.trusted_source_verification_backend is None:
                raise RuntimeError("source-profile requires a trusted-source verification backend")
            if not request.trusted_source_candidate:
                raise ValueError("source-profile requires trusted_source_candidate; discovery queries are generated automatically when omitted")
            registry = TrustedSourceRegistry(request.trusted_source_registry)
            discovery = TrustedSourceDiscoveryAgent(
                self._providers(request), self.reader,
                self.trusted_source_verification_backend,
                ProfileProposalQueue(request.trusted_source_proposal_queue),
                registry,
            )
            result.research = discovery.discover(
                request.trusted_source_candidate, request.trusted_source_queries,
                read_limit=request.read_limit,
                review_days=request.trusted_source_review_days,
            )
            result.status = result.research["status"]
            result.limitations.extend(result.research.get("limitations", []))
        elif plan.task == "code-review":
            if not request.target_path:
                raise ValueError("code-review requires target_path")
            review = review_python_file(request.repository_root, request.target_path)
            result.code_review = {
                "findings": review["findings"],
                "source_sha256": review["source_sha256"],
                "proposal": to_dict(review["proposal"]),
            }
        elif plan.task == "patch-draft":
            if not request.target_path:
                raise ValueError("patch-draft requires target_path")
            if not request.replacement_text:
                raise ValueError("patch-draft requires replacement_text")
            result.patch_draft = create_patch_draft(
                request.repository_root, request.target_path, request.replacement_text
            )
            if not result.patch_draft:
                result.limitations.append("The supplied replacement is identical to the current file.")
        return result
