# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.notation_system_develop.research_models import SourceRecord
from layer1_intelligence.notation_system_develop.trusted_source_registry import TrustedSourceRegistry
from layer1_intelligence.notation_system_develop.trusted_source_discovery import (
    ProfileProposalQueue, TrustedSourceDiscoveryAgent, build_discovery_queries,
)


class Provider:
    def search(self, query):
        if "official" in query and "publication" not in query:
            return [SourceRecord(title="Institution about", uri="https://museum.example/about")]
        return [SourceRecord(title="Publisher record", uri="https://journal.example/article/1")]


class Reader:
    def read(self, source):
        if "museum.example" in source.uri:
            return "The Example Museum is a public museum. Its collection catalogue documents object metadata."
        return "Publication record: Example Museum collection study. Author: A. Scholar. Journal record."


class Verifier:
    def __init__(self, decision="verified", missing_role=False):
        self.decision = decision
        self.missing_role = missing_role

    def assess_profile(self, candidate, inspected):
        evidence = [
            {"source_id": inspected[0]["source_id"], "uri": inspected[0]["uri"],
             "title": inspected[0]["title"], "role": "identity",
             "excerpt": "The Example Museum is a public museum."},
            {"source_id": inspected[0]["source_id"], "uri": inspected[0]["uri"],
             "title": inspected[0]["title"], "role": "official_domain",
             "excerpt": "Its collection catalogue documents object metadata."},
            {"source_id": inspected[1]["source_id"], "uri": inspected[1]["uri"],
             "title": inspected[1]["title"], "role": "publication",
             "excerpt": "Publication record: Example Museum collection study."},
            {"source_id": inspected[1]["source_id"], "uri": inspected[1]["uri"],
             "title": inspected[1]["title"], "role": "authority_scope",
             "excerpt": "Journal record."},
        ]
        if self.missing_role:
            evidence = [item for item in evidence if item["role"] != "publication"]
        return {
            "source_key": "example-museum",
            "display_name": "Example Museum",
            "category": "museum_library",
            "official_urls": ["https://museum.example/about"],
            "official_domains": ["museum.example"],
            "expertise": ["collection cataloguing"],
            "authority_scopes": ["its own collection records"],
            "independence_group": "example-museum",
            "evidence": evidence,
            "decision": self.decision,
            "rationale": "Official identity page and independent publication record support this bounded profile.",
            "proposal_id": "proposal-1",
            "proposed_at": "2026-12-23T00:00:00+00:00",
        }


class TrustedSourceDiscoveryTests(unittest.TestCase):
    def build_agent(self, tmp, verifier):
        registry = TrustedSourceRegistry(str(Path(tmp) / "registry.jsonl"))
        queue = ProfileProposalQueue(str(Path(tmp) / "proposals.jsonl"))
        agent = TrustedSourceDiscoveryAgent(
            [Provider()], Reader(), verifier, queue, registry
        )
        candidate = {
            "display_name": "Example Museum",
            "category": "museum_library",
            "expertise": ["collection cataloguing"],
            "authority_scopes": ["its own collection records"],
        }
        return agent, registry, candidate

    def test_candidate_generates_identity_and_publication_queries(self):
        queries = build_discovery_queries({
            "display_name": "Example Museum",
            "category": "museum_library",
            "expertise": ["collection cataloguing"],
            "authority_scopes": ["its own collection records"],
        })
        self.assertTrue(any("official website" in query for query in queries))
        self.assertTrue(any("publications catalogue" in query for query in queries))
        self.assertTrue(any("collection catalogue" in query for query in queries))

    def test_verified_evidence_profile_is_registered(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent, registry, candidate = self.build_agent(tmp, Verifier())
            result = agent.discover(candidate, ["official museum", "publication"], read_limit=5)
            self.assertEqual(result["status"], "VERIFIED_AND_REGISTERED")
            self.assertEqual(registry.latest("example-museum")["status"], "verified")
            self.assertEqual(registry.latest("example-museum")["profile_version"], 1)

    def test_discover_generates_queries_when_none_are_supplied(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent, registry, candidate = self.build_agent(tmp, Verifier())
            result = agent.discover(candidate)
            self.assertEqual(result["status"], "VERIFIED_AND_REGISTERED")
            self.assertGreaterEqual(len(result["queries"]), 2)

    def test_provisional_proposal_is_not_registered(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent, registry, candidate = self.build_agent(tmp, Verifier("provisional"))
            result = agent.discover(candidate, ["official museum", "publication"])
            self.assertEqual(result["status"], "PROVISIONAL_PROPOSAL")
            self.assertIsNone(registry.latest("example-museum"))

    def test_verified_decision_without_required_roles_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent, registry, candidate = self.build_agent(tmp, Verifier(missing_role=True))
            with self.assertRaises(ValueError):
                agent.discover(candidate, ["official museum", "publication"])
            self.assertIsNone(registry.latest("example-museum"))

    def test_evidence_excerpt_must_exist_in_inspected_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent, registry, candidate = self.build_agent(tmp, Verifier())
            class BadExcerptVerifier(Verifier):
                def assess_profile(self, candidate, inspected):
                    result = super().assess_profile(candidate, inspected)
                    result["evidence"][0]["excerpt"] = "A fabricated identity statement."
                    return result
            agent.backend = BadExcerptVerifier()
            with self.assertRaises(ValueError):
                agent.discover(candidate, ["official museum", "publication"])
            self.assertIsNone(registry.latest("example-museum"))

    def test_verified_proposal_requires_two_distinct_hosts(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent, registry, candidate = self.build_agent(tmp, Verifier())
            class SameHostProvider:
                def search(self, query):
                    suffix = "about" if "official" in query else "publications"
                    return [SourceRecord(
                        title="Institution page" if suffix == "about" else "Publication record",
                        uri=f"https://museum.example/{suffix}",
                    )]
            class CombinedReader:
                def read(self, source):
                    return (
                        "The Example Museum is a public museum. "
                        "Its collection catalogue documents object metadata. "
                        "Publication record: Example Museum collection study. "
                        "Author: A. Scholar. Journal record."
                    )
            agent.providers = [SameHostProvider()]
            agent.reader = CombinedReader()
            with self.assertRaises(ValueError):
                agent.discover(candidate, ["official museum", "publication"])
            self.assertIsNone(registry.latest("example-museum"))


if __name__ == "__main__":
    unittest.main()
