# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

import json
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.notation_system_develop.optimization import (
    accept_notation_proposal, mark_code_implemented, mark_code_validated,
    review_code_optimization,
)
from layer1_intelligence.notation_system_develop.research_models import (
    CodeOptimizationProposal, NotationChangeProposal, SourceRecord,
)
from layer1_intelligence.notation_system_develop.research_workflow import (
    JsonlResearchStore, discover_sources, record_evidence,
)
from layer1_intelligence.notation_system_develop.source_adapters import LocalCatalogSearch


class StaticProvider:
    def __init__(self, sources):
        self.sources = sources

    def search(self, query):
        return self.sources


class NotationResearchTests(unittest.TestCase):
    def test_local_catalog_search(self):
        with tempfile.TemporaryDirectory() as directory:
            catalog = Path(directory) / "catalog.json"
            catalog.write_text(json.dumps({"scripts": {"xingshu": {
                "name_zh": "行書", "reference_works": [{
                    "title": "Timely Clearing after Snowfall",
                    "artist": "Wang Xizhi", "institution": "Museum",
                    "url": "https://example.org/work",
                    "evidence_scope": "running-script exemplar",
                }]
            }}}), encoding="utf-8")
            results = LocalCatalogSearch(str(catalog)).search("Wang Xizhi")
            self.assertEqual(len(results), 1)
            self.assertEqual(results[0].metadata["script"], "xingshu")

    def test_discovery_deduplicates_sources(self):
        source = SourceRecord(title="Work", uri="https://example.org/work")
        found = discover_sources("work", [StaticProvider([source]), StaticProvider([source])])
        self.assertEqual(len(found), 1)

    def test_evidence_is_appended_as_jsonl(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "evidence.jsonl"
            source = SourceRecord(title="Work", uri="https://example.org/work")
            store = JsonlResearchStore(str(path))
            record_evidence("What is observed?", "A visible feature", source, store)
            row = json.loads(path.read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(row["record_type"], "evidence")
            self.assertEqual(row["record"]["source"]["title"], "Work")

    def test_notation_acceptance_records_validation(self):
        proposal = NotationChangeProposal(
            title="Add rhythm token", rationale="Improve expressiveness",
            proposed_change="Add token R", target_system="CWSR",
            validation_plan=["schema", "render"],
        )
        accept_notation_proposal(
            proposal, reviewer="human reviewer",
            validation_results=["schema passed", "render reviewed"],
        )
        self.assertEqual(proposal.status, "ACCEPTED")
        self.assertEqual(len(proposal.validation_results), 2)

    def test_code_optimization_validation_is_explicit(self):
        proposal = CodeOptimizationProposal(
            target_path="module.py", problem="Repeated computation",
            proposed_improvement="Cache stable lookup",
            expected_benefit="Reduce repeated work", tests_required=["unit test"],
        )
        review_code_optimization(proposal)
        mark_code_implemented(proposal)
        mark_code_validated(proposal, test_results=["unit test passed"])
        self.assertEqual(proposal.status, "VALIDATED")
        self.assertEqual(proposal.validation_results, ["unit test passed"])




    def test_research_agent_records_inspected_source(self):
        from layer1_intelligence.notation_system_develop.research_agents import NotationResearchAgent
        class Provider:
            def search(self, query):
                return [SourceRecord(title="Reference", uri="https://example.org/reference")]
        class Reader:
            def read(self, source):
                return "Visible source text for review."
        report = NotationResearchAgent([Provider()], Reader()).run("Inspect a reference")
        self.assertEqual(len(report.inspected), 1)
        self.assertEqual(report.evidence[0].evidence_kind, "unknown")
        self.assertEqual(report.synthesis["status"], "NEEDS_REVIEW")

    def test_patch_draft_does_not_modify_source(self):
        from layer1_intelligence.notation_system_develop.patch_proposals import create_patch_draft
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.py"
            path.write_text("value = 1\\n", encoding="utf-8")
            patch = create_patch_draft(directory, "sample.py", "value = 2\\n")
            self.assertIn("-value = 1", patch)
            self.assertEqual(path.read_text(encoding="utf-8"), "value = 1\\n")

    def test_safe_reader_rejects_local_addresses(self):
        from layer1_intelligence.notation_system_develop.source_adapters import _validate_public_url
        with self.assertRaises(ValueError):
            _validate_public_url("http://127.0.0.1/private")



    def test_unified_agent_routes_notation_and_creates_proposal(self):
        from layer1_intelligence.notation_system_develop.notation_system_agent import (
            AgentRequest, NotationSystemAgent,
        )
        class Provider:
            def search(self, query):
                return [SourceRecord(title="Exemplar", uri="https://example.org/exemplar")]
        class Reader:
            def read(self, source):
                return "A source passage to inspect."
        class Reasoner:
            def synthesize(self, question, source_texts):
                return {"notation_proposals": [{
                    "title": "Add rhythm annotation",
                    "rationale": "Represent timing variation explicitly.",
                    "proposed_change": "Add a rhythm event token.",
                    "validation_plan": ["schema validation", "render comparison"],
                }]}
        with tempfile.TemporaryDirectory() as directory:
            request = AgentRequest(
                instruction="Research calligraphy notation rhythm and propose improvements",
                target_system="CWSR", evidence_store=str(Path(directory) / "evidence.jsonl"),
            )
            result = NotationSystemAgent(
                providers=[Provider()], reader=Reader(), reasoning_backend=Reasoner()
            ).run(request)
        self.assertEqual(result.plan.task, "notation")
        self.assertEqual(result.notation_proposals[0]["status"], "PROPOSED")
        self.assertEqual(result.status, "COMPLETED_WITH_REVIEW_REQUIRED")

    def test_unified_agent_routes_code_review(self):
        from layer1_intelligence.notation_system_develop.notation_system_agent import (
            AgentRequest, NotationSystemAgent,
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "module.py"
            path.write_text("def f():\\n    return 1\\n", encoding="utf-8")
            result = NotationSystemAgent().run(AgentRequest(
                instruction="Review code", target_path="module.py",
                repository_root=directory,
            ))
        self.assertEqual(result.plan.task, "code-review")
        self.assertEqual(result.code_review["proposal"]["status"], "PROPOSED")

    def test_unified_agent_patch_route_only_returns_diff(self):
        from layer1_intelligence.notation_system_develop.notation_system_agent import (
            AgentRequest, NotationSystemAgent,
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "module.py"
            path.write_text("value = 1\\n", encoding="utf-8")
            result = NotationSystemAgent().run(AgentRequest(
                instruction="Draft patch", target_path="module.py",
                replacement_text="value = 2\\n", repository_root=directory,
            ))
            self.assertIn("-value = 1", result.patch_draft)
            self.assertEqual(path.read_text(encoding="utf-8"), "value = 1\\n")


if __name__ == "__main__":
    unittest.main()
