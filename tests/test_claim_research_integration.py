# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.notation_system_develop.research_agents import (
    EvidenceSynthesizer, NotationResearchAgent,
)
from layer1_intelligence.notation_system_develop.research_models import SourceRecord
from layer1_intelligence.notation_system_develop.claim_knowledge import ClaimReviewQueue


class Provider:
    def search(self, query):
        return [SourceRecord(title="Practice source", uri="https://example.org/source")]


class Reader:
    def read(self, source):
        return "A visible vertical column is arranged from top to bottom."


class Backend:
    def synthesize(self, question, inspected):
        source = inspected[0]
        return {
            "status": "NEEDS_REVIEW",
            "claims": [{
                "text": "The described example uses a vertical top-to-bottom arrangement.",
                "domain": "WORK",
                "claim_kind": "direct_observation",
                "evidence": [{
                    "source_id": source["source_id"],
                    "source_uri": source["uri"],
                    "source_title": source["title"],
                    "quote": "A visible vertical column is arranged from top to bottom.",
                    "paragraph": 1,
                }],
            }],
        }


class ClaimResearchIntegrationTests(unittest.TestCase):
    def test_research_run_extracts_and_submits_pending_claims(self):
        with tempfile.TemporaryDirectory() as directory:
            queue = ClaimReviewQueue(str(Path(directory) / "claims.jsonl"))
            agent = NotationResearchAgent(
                [Provider()], Reader(),
                synthesizer=EvidenceSynthesizer(Backend()),
                claim_review_queue=queue,
            )
            report = agent.run("Describe the page structure")
            self.assertEqual(len(report.claims), 1)
            self.assertEqual(report.claims[0].review_status, "pending")
            self.assertTrue(Path(directory, "claims.jsonl").is_file())

    def test_default_synthesizer_does_not_invent_claims(self):
        report = NotationResearchAgent(
            [Provider()], Reader(), synthesizer=EvidenceSynthesizer()
        ).run("Describe the page structure")
        self.assertEqual(report.claims, [])


if __name__ == "__main__":
    unittest.main()
