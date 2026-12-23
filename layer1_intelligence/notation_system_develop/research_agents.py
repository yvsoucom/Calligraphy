# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Composable, provider-independent notation research agents."""
from dataclasses import dataclass, field
from typing import List, Protocol
from .research_models import NotationChangeProposal, SourceRecord
from .research_workflow import JsonlResearchStore, discover_sources, record_evidence
from .claim_knowledge import (
    AgentClaimReviewAgent, ClaimLevelKnowledgeAgent, ClaimReviewQueue,
)


class ReasoningBackend(Protocol):
    def synthesize(self, question: str, source_texts: List[dict]) -> dict: ...


@dataclass
class ResearchReport:
    question: str
    sources: list = field(default_factory=list)
    inspected: list = field(default_factory=list)
    evidence: list = field(default_factory=list)
    synthesis: dict = field(default_factory=dict)
    proposals: list = field(default_factory=list)
    claims: list = field(default_factory=list)
    limitations: list = field(default_factory=list)
    selected_provider: str = ""
    research_fallback_status: str = "not_attempted"


class ResearchPlanner:
    def plan(self, question):
        if not question.strip():
            raise ValueError("A research question is required")
        return {"question":question.strip(), "queries":[question.strip()]}


class EvidenceSynthesizer:
    def __init__(self, backend=None):
        self.backend=backend
    def synthesize(self, question, inspected):
        if self.backend:
            result=self.backend.synthesize(question, inspected)
            if not isinstance(result,dict):
                raise TypeError("Reasoning backend must return a dictionary")
            return result
        return {"status":"NEEDS_REVIEW","summary":"Sources retrieved; no reasoning backend is configured.",
                "source_count":len(inspected),"claims":[],"agreements":[],"contradictions":[],
                "knowledge_gaps":["Connect a reasoning backend or review the source texts manually."],
                "limitations":["Search snippets and page text are not verified facts."]}


class NotationResearchAgent:
    def __init__(self, providers, reader, store=None, synthesizer=None,
                 claim_review_queue=None, claim_review_agent=None,
                 fallback_on_empty=False):
        self.providers=list(providers); self.reader=reader; self.store=store
        self.synthesizer=synthesizer or EvidenceSynthesizer()
        self.claim_review_queue=claim_review_queue
        self.claim_review_agent=claim_review_agent
        self.fallback_on_empty=bool(fallback_on_empty)

    def _inspect_provider(self, provider, question, read_limit, report):
        try:
            sources=discover_sources(question,[provider])
        except Exception as exc:
            report.limitations.append(
                f"Provider {type(provider).__name__} search failed: {exc}"
            )
            return [], [], []
        inspected, evidence = [], []
        for source in sources[:max(1,read_limit)]:
            try:
                body=self.reader.read(source)
                inspected.append({"source_id":source.source_id,"title":source.title,
                                  "uri":source.uri,"text":body[:20000]})
                evidence.append(record_evidence(
                    question,"Source text retrieved for review.",source,self.store,
                    evidence_kind="unknown",excerpt=body[:1000],
                    limitations="Retrieval is not verification; claims require source-level review."))
            except Exception as exc:
                report.limitations.append(f"{source.uri}: {exc}")
        return sources, inspected, evidence

    def run(self, question, read_limit=8):
        plan=ResearchPlanner().plan(question)
        report=ResearchReport(question=question)
        if self.fallback_on_empty:
            # Providers are ordered by the caller: local catalog first, public web
            # last. Advance only when the current provider cannot yield readable
            # source material; never combine a weak local hit with web results.
            selected_sources=[]
            for provider in self.providers:
                sources, inspected, evidence = self._inspect_provider(
                    provider, question, read_limit, report
                )
                report.sources.extend(sources)
                if inspected:
                    report.inspected=inspected
                    report.evidence=evidence
                    report.selected_provider=type(provider).__name__
                    break
            report.research_fallback_status = (
                "source_text_retrieved" if report.inspected
                else "all_providers_failed_or_returned_no_readable_sources"
            )
        else:
            report.sources=discover_sources(plan["queries"][0],self.providers)
            unique={}
            for source in report.sources:
                unique.setdefault((source.uri.rstrip("/").casefold(),source.title.casefold()),source)
            report.sources=list(unique.values())
            for source in report.sources[:max(1,read_limit)]:
                try:
                    body=self.reader.read(source)
                    report.inspected.append({"source_id":source.source_id,"title":source.title,
                                             "uri":source.uri,"text":body[:20000]})
                    report.evidence.append(record_evidence(
                        question,"Source text retrieved for review.",source,self.store,
                        evidence_kind="unknown",excerpt=body[:1000],
                        limitations="Retrieval is not verification; claims require source-level review."))
                except Exception as exc:
                    report.limitations.append(f"{source.uri}: {exc}")
        report.synthesis=self.synthesizer.synthesize(question,report.inspected)
        class _SynthesisClaims:
            def extract(self, _question, _sources):
                return report.synthesis.get("claims", [])
        report.claims = ClaimLevelKnowledgeAgent(_SynthesisClaims()).extract(
            question, report.inspected
        )
        source_ids = {item["source_id"] for item in report.inspected}
        for claim in report.claims:
            missing = {e.source_id for e in claim.evidence} - source_ids
            if missing:
                raise ValueError(
                    "Claim evidence references sources not inspected in this run: "
                    + ", ".join(sorted(missing))
                )
        if self.claim_review_queue is not None and report.claims:
            self.claim_review_queue.submit(report.claims)
            if self.claim_review_agent is not None:
                for claim in report.claims:
                    decision = self.claim_review_agent.review(claim, report.inspected)
                    self.claim_review_queue.review(
                        claim, decision["decision"], decision["reviewer"],
                        decision["rationale"], review_method=decision["review_method"],
                        source_assessments=decision["source_assessments"],
                    )
        return report


class NotationProposalAgent:
    def propose(self, report, target_system, target_version=""):
        proposals=[]
        for item in report.synthesis.get("notation_proposals",[]):
            proposals.append(NotationChangeProposal(
                title=str(item.get("title","Notation improvement proposal")),
                rationale=str(item.get("rationale","Derived from reviewed research synthesis.")),
                proposed_change=str(item.get("proposed_change","")),
                target_system=target_system,target_version=target_version,
                evidence_ids=[e.evidence_id for e in report.evidence],
                compatibility_impact=str(item.get("compatibility_impact","unknown")),
                validation_plan=[str(x) for x in item.get("validation_plan",[])],
                status="PROPOSED"))
        report.proposals.extend(proposals)
        return proposals
