# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.notation_system_develop.claim_knowledge import (
    AcceptedKnowledgeCorpus, ClaimLevelKnowledgeAgent, ClaimReviewQueue,
    EvidenceLocation, KnowledgeClaim,
)


def candidate():
    return KnowledgeClaim(
        text="The source depicts a continuous horizontal stroke.",
        domain="WORK",
        claim_kind="direct_observation",
        evidence=[EvidenceLocation(
            source_id="src-1", source_uri="https://example.org/page",
            source_title="Example page", quote="A continuous horizontal stroke",
            paragraph=3, page="12", section="Stroke forms",
        )],
    )


class ClaimKnowledgeTests(unittest.TestCase):
    def test_extraction_requires_evidence_and_stays_pending(self):
        class Backend:
            def extract(self, question, sources):
                return [{
                    "text": "A pause is prescribed between these actions.",
                    "domain": "RHYTHM",
                    "claim_kind": "pedagogical_principle",
                    "evidence": [{
                        "source_id": "s", "source_uri": "https://example.org",
                        "source_title": "Manual", "quote": "Pause before continuing",
                        "paragraph": 2,
                    }],
                }]
        claims = ClaimLevelKnowledgeAgent(Backend()).extract("rhythm", [])
        self.assertEqual(len(claims), 1)
        self.assertEqual(claims[0].review_status, "pending")

    def test_invalid_claim_without_exact_evidence_is_rejected(self):
        claim = candidate()
        claim.evidence[0].quote = ""
        with self.assertRaises(ValueError):
            claim.validate()

    def test_pending_claim_cannot_be_promoted(self):
        with tempfile.TemporaryDirectory() as directory:
            corpus = AcceptedKnowledgeCorpus(str(Path(directory) / "corpus.jsonl"))
            with self.assertRaises(ValueError):
                corpus.promote(candidate())

    def test_review_then_promote(self):
        with tempfile.TemporaryDirectory() as directory:
            claim = candidate()
            queue = ClaimReviewQueue(str(Path(directory) / "review.jsonl"))
            corpus = AcceptedKnowledgeCorpus(str(Path(directory) / "corpus.jsonl"))
            self.assertEqual(queue.submit([claim]), 1)
            queue.review(claim, "accepted", "human-reviewer", "Evidence checked.")
            corpus.promote(claim)
            self.assertTrue(Path(directory, "corpus.jsonl").is_file())

    def test_three_domains_and_claim_kinds_are_enforced(self):
        claim = candidate()
        claim.domain = "STYLE"
        with self.assertRaises(ValueError):
            claim.validate()


if __name__ == "__main__":
    unittest.main()
