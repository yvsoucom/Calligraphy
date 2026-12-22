# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.notation_system_develop.trusted_source_registry import (
    TrustedSourceProfile, TrustedSourceRegistry,
)
from layer1_intelligence.notation_system_develop.claim_knowledge import (
    AgentClaimReviewAgent, EvidenceLocation, KnowledgeClaim,
)


def profile(due="2099-01-01T00:00:00+00:00", version=1):
    return TrustedSourceProfile(
        source_key="museum-example",
        display_name="Example Museum",
        category="museum_library",
        official_urls=["https://museum.example/"],
        official_domains=["museum.example"],
        expertise=["collection management", "object cataloguing"],
        authority_scopes=["the museum's own collection records and object metadata"],
        verification_evidence=["Official institutional about page identifies the museum"],
        independence_group="example-museum",
        identity_verified=True,
        status="verified",
        verified_at="2026-01-01T00:00:00+00:00",
        review_due_at=due,
        profile_version=version,
    )


def claim():
    return KnowledgeClaim(
        text="The museum record gives the object's height as 32 cm.",
        domain="WORK",
        claim_kind="direct_observation",
        evidence=[EvidenceLocation(
            source_id="museum-record-1",
            source_uri="https://museum.example/object/123",
            source_title="Object record",
            quote="Height: 32 cm",
        )],
    )


class Backend:
    def __init__(self):
        self.seen_profile = None

    def review_claim(self, claim_data, sources):
        self.seen_profile = sources[0].get("trusted_source_registry")
        return {
            "decision": "accepted",
            "rationale": "The quoted field is within the museum's declared collection-record authority.",
            "source_assessments": [{
                "source_id": "museum-record-1",
                "category": "museum_library",
                "trust_level": "high",
                "authority_scope": "the museum's own object catalogue record",
                "rationale": "The record is maintained by the collecting institution.",
                "verification_basis": "Registry profile and official object record",
                "independence_group": "example-museum",
                "verified_identity": True,
            }],
        }


class TrustedSourceRegistryTests(unittest.TestCase):
    def test_verified_profile_matches_official_domain(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = TrustedSourceRegistry(str(Path(tmp) / "registry.jsonl"))
            registry.record(profile())
            result = registry.resolve("https://museum.example/object/123")
            self.assertEqual(result["registry_status"], "verified")
            self.assertEqual(result["profile"]["source_key"], "museum-example")

    def test_stale_profile_is_not_currently_verified(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = TrustedSourceRegistry(str(Path(tmp) / "registry.jsonl"))
            registry.record(profile(due="2020-01-01T00:00:00+00:00"))
            self.assertEqual(
                registry.resolve("https://museum.example/object/123")["registry_status"],
                "stale",
            )

    def test_profile_history_is_append_only_and_versioned(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = TrustedSourceRegistry(str(Path(tmp) / "registry.jsonl"))
            registry.record(profile())
            registry.record(profile(version=2))
            self.assertEqual(len(registry.history("museum-example")), 2)
            with self.assertRaises(ValueError):
                registry.record(profile(version=2))

    def test_registry_identity_is_required_for_high_trust_acceptance(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = TrustedSourceRegistry(str(Path(tmp) / "registry.jsonl"))
            registry.record(profile())
            backend = Backend()
            result = AgentClaimReviewAgent(
                backend, source_registry=registry
            ).review(claim(), [{
                "source_id": "museum-record-1",
                "uri": "https://museum.example/object/123",
                "text": "Height: 32 cm",
            }])
            self.assertEqual(result["decision"], "accepted")
            self.assertEqual(backend.seen_profile["registry_status"], "verified")
            self.assertEqual(result["source_assessments"][0]["registry_profile_version"], 1)

    def test_registry_category_must_match_review_assessment(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = TrustedSourceRegistry(str(Path(tmp) / "registry.jsonl"))
            registry.record(profile())
            class MisclassifiedBackend(Backend):
                def review_claim(self, claim_data, sources):
                    self.seen_profile = sources[0].get("trusted_source_registry")
                    result = super().review_claim(claim_data, sources)
                    result["source_assessments"][0]["category"] = "university"
                    return result
            result = AgentClaimReviewAgent(
                MisclassifiedBackend(), source_registry=registry
            ).review(claim(), [{
                "source_id": "museum-record-1",
                "uri": "https://museum.example/object/123",
                "text": "Height: 32 cm",
            }])
            self.assertEqual(result["decision"], "deferred")
            self.assertEqual(
                result["source_assessments"][0]["registry_status"],
                "category_mismatch",
            )

    def test_unregistered_source_cannot_use_high_trust_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = TrustedSourceRegistry(str(Path(tmp) / "registry.jsonl"))
            result = AgentClaimReviewAgent(
                Backend(), source_registry=registry
            ).review(claim(), [{
                "source_id": "museum-record-1",
                "uri": "https://museum.example/object/123",
                "text": "Height: 32 cm",
            }])
            self.assertEqual(result["decision"], "deferred")
            self.assertEqual(result["source_assessments"][0]["registry_status"], "unmatched")


if __name__ == "__main__":
    unittest.main()
