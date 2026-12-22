# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
import unittest

from layer1_intelligence.notation_system_develop.claim_knowledge import (
    AgentClaimReviewAgent, EvidenceLocation, KnowledgeClaim,
)


def make_claim():
    return KnowledgeClaim(
        text="The source records the historical object's dimensions.",
        domain="WORK",
        claim_kind="direct_observation",
        evidence=[EvidenceLocation(
            source_id="museum-1", source_uri="https://museum.example/object",
            source_title="Museum collection record", quote="Height: 32 cm",
            section="Object details",
        )],
    )


class ReviewBackend:
    def __init__(self, trust="high", verified=True):
        self.trust = trust
        self.verified = verified

    def review_claim(self, claim, inspected_sources):
        return {
            "decision": "accepted",
            "rationale": "The claim is directly supported within the source's collection-record authority.",
            "source_assessments": [{
                "source_id": claim["evidence"][0]["source_id"],
                "category": "museum_library",
                "trust_level": self.trust,
                "authority_scope": "Museum's own collection metadata and object description",
                "rationale": "The institution is responsible for the collection record.",
                "verification_basis": "Official institutional collection page and identifiable object record",
                "independence_group": "museum-collection-database",
                "verified_identity": self.verified,
            }],
        }


class AgentClaimReviewTests(unittest.TestCase):
    def test_verified_high_authority_source_can_be_agent_accepted(self):
        decision = AgentClaimReviewAgent(ReviewBackend()).review(make_claim(), [{"source_id": "museum-1", "uri": "https://museum.example/object", "text": "Height: 32 cm"}])
        self.assertEqual(decision["decision"], "accepted")
        self.assertEqual(decision["review_method"], "agent")

    def test_low_trust_source_cannot_be_auto_accepted(self):
        decision = AgentClaimReviewAgent(
            ReviewBackend(trust="low", verified=False)
        ).review(make_claim(), [{"source_id": "museum-1", "uri": "https://museum.example/object", "text": "Height: 32 cm"}])
        self.assertEqual(decision["decision"], "deferred")

    def test_every_evidence_source_must_be_assessed(self):
        class IncompleteBackend:
            def review_claim(self, claim, inspected_sources):
                return {"decision": "accepted", "rationale": "Looks plausible.",
                        "source_assessments": []}
        with self.assertRaises(ValueError):
            AgentClaimReviewAgent(IncompleteBackend()).review(make_claim(), [{"source_id": "museum-1", "uri": "https://museum.example/object", "text": "Height: 32 cm"}])


if __name__ == "__main__":
    unittest.main()
