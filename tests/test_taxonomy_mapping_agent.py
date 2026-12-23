# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

import unittest

from layer1_intelligence.notation_authoring.taxonomy_mapping_agent import (
    accept_taxonomy_mapping, assess_taxonomy_candidates, build_taxonomy_candidate_packet,
    rank_source_evidence, select_ranked_applicable_findings,
)


def passing_audit():
    return {stage: {"status": "passed", "rationale": "Fixture explicitly audited."}
            for stage in ("source_identity", "authority_scope",
                          "corroboration_and_conflicts",
                          "applicability_and_granularity", "rights_review")}


class TaxonomyMappingAgentTests(unittest.TestCase):
    def setUp(self):
        self.taxonomies = {
            "WORK": {"concepts": [
                {"id": "cwsr.work.balance", "domain": "WORK", "scope": ["line"],
                 "definition": {"en": "Perceived compositional balance."}, "status": "PROPOSED"},
                {"id": "cwsr.work.white_space", "domain": "WORK", "scope": ["page"],
                 "definition": {"en": "Observable negative-space organization."}, "status": "PROPOSED"},
            ]},
            "RHYTHM": {"concepts": [
                {"id": "cwsr.rhythm.line.rhythm.line_pulse", "domain": "RHYTHM", "scope": ["line"],
                 "definition": {"en": "Recurring or irregular accents across a line."}, "status": "PROPOSED"},
            ]},
            "PERFORMANCE": {"concepts": [
                {"id": "cwsr.performance.character.performance.brush_gesture",
                 "domain": "PERFORMANCE", "scope": ["character"],
                 "definition": {"en": "Brush gesture."}, "status": "PROPOSED"},
            ]},
        }
        self.finding = {
            "finding_id": "f1", "node_id": "line-1", "domain": "WORK",
            "scope": "line", "claim": "The line has balanced composition.",
            "source_refs": ["src:1"],
            "source_assessments": [{
                "source_id": "src:1", "category": "museum_library",
                "trust_level": "high", "authority_scope": "calligraphy work composition",
                "rationale": "Institutional source relevant to the claim.",
                "verification_basis": "Official source record checked.",
                "independence_group": "museum-a", "verified_identity": True,
                "registry_status": "verified",
            }],
        }

    def test_candidate_retrieval_filters_domain_and_exact_scope(self):
        packet = build_taxonomy_candidate_packet(self.finding, taxonomies=self.taxonomies)
        self.assertEqual([x["concept_id"] for x in packet["candidates"]], ["cwsr.work.balance"])

    def test_agent_assessment_requires_both_semantic_and_evidence_support(self):
        def agent(packet):
            return {"assessments": [{
                "concept_id": "cwsr.work.balance",
                "semantic": {"status": "supported", "domain_match": True, "scope_match": True,
                             "rationale": "The claim concerns compositional balance."},
                "evidence": {"status": "supports", "source_refs": ["src:1"],
                             "rationale": "The cited source directly documents the claim."},
                "audit": passing_audit(),
            }]}
        result = assess_taxonomy_candidates(self.finding, agent, taxonomies=self.taxonomies)
        self.assertEqual(result["review_status"], "awaiting_explicit_acceptance")
        self.assertTrue(result["assessments"][0]["eligible_for_explicit_acceptance"])
        self.assertNotIn("taxonomy_annotation", self.finding)

    def test_invalid_or_unrelated_evidence_cannot_pass(self):
        def agent(packet):
            return {"assessments": [{
                "concept_id": "cwsr.work.balance",
                "semantic": {"status": "supported", "domain_match": True, "scope_match": True},
                "evidence": {"status": "supports", "source_refs": ["invented:source"]},
            }]}
        result = assess_taxonomy_candidates(self.finding, agent, taxonomies=self.taxonomies)
        self.assertFalse(result["assessments"][0]["eligible_for_explicit_acceptance"])
        with self.assertRaises(ValueError):
            accept_taxonomy_mapping({**self.finding, "taxonomy_mapping_review": result},
                                    concept_id="cwsr.work.balance", value="balanced",
                                    reviewer="reviewer-1", taxonomies=self.taxonomies)

    def test_explicit_acceptance_records_concept_and_audit(self):
        def agent(packet):
            return {"assessments": [{
                "concept_id": "cwsr.work.balance",
                "semantic": {"status": "supported", "domain_match": True, "scope_match": True},
                "evidence": {"status": "supports", "source_refs": ["src:1"]},
                "audit": passing_audit(),
            }]}
        review = assess_taxonomy_candidates(self.finding, agent, taxonomies=self.taxonomies)
        finding = {**self.finding, "taxonomy_mapping_review": review}
        accepted = accept_taxonomy_mapping(finding, concept_id="cwsr.work.balance",
                                           value="balanced", reviewer="reviewer-1",
                                           taxonomies=self.taxonomies)
        self.assertEqual(accepted["taxonomy_annotation"]["concept_id"], "cwsr.work.balance")
        self.assertEqual(accepted["taxonomy_mapping_review"]["acceptance_status"], "explicitly_accepted")

    def test_performance_requires_typed_expression(self):
        finding = {"finding_id": "f2", "domain": "PERFORMANCE", "scope": "character",
                   "claim": "Brush gesture", "source_refs": ["src:2"],
                   "source_assessments": [{
                       "source_id": "src:2", "category": "recognized_expert",
                       "trust_level": "high", "authority_scope": "calligraphy performance brush gesture",
                       "rationale": "Expert source addresses brush gesture.",
                       "verification_basis": "Verified author identity and expertise.",
                       "independence_group": "expert-a", "verified_identity": True,
                       "registry_status": "verified",
                   }]}
        def agent(packet):
            return {"assessments": [{
                "concept_id": "cwsr.performance.character.performance.brush_gesture",
                "semantic": {"status": "supported", "domain_match": True, "scope_match": True},
                "evidence": {"status": "supports", "source_refs": ["src:2"]},
                "audit": passing_audit(),
            }]}
        finding["taxonomy_mapping_review"] = assess_taxonomy_candidates(finding, agent, taxonomies=self.taxonomies)
        with self.assertRaises(ValueError):
            accept_taxonomy_mapping(finding, concept_id="cwsr.performance.character.performance.brush_gesture",
                                    reviewer="reviewer-1", taxonomies=self.taxonomies)
        accepted = accept_taxonomy_mapping(finding, concept_id="cwsr.performance.character.performance.brush_gesture",
                                           expression={"gesture": "documented"}, reviewer="reviewer-1",
                                           taxonomies=self.taxonomies)
        self.assertEqual(accepted["taxonomy_annotation"]["expression"]["gesture"], "documented")

    def test_missing_audit_stage_blocks_acceptance(self):
        def agent(packet):
            return {"assessments": [{
                "concept_id": "cwsr.work.balance",
                "semantic": {"status": "supported", "domain_match": True, "scope_match": True},
                "evidence": {"status": "supports", "source_refs": ["src:1"]},
                # The supplied stage is validly passed; the other four are absent.
                # Missing stages should therefore be incomplete, not a failed audit.
                "audit": {
                    "source_identity": {
                        "status": "passed",
                        "rationale": "Fixture identity was checked.",
                    },
                },
            }]}
        result = assess_taxonomy_candidates(self.finding, agent, taxonomies=self.taxonomies)
        item = result["assessments"][0]
        self.assertEqual("incomplete", item["audit"]["status"])
        self.assertFalse(item["eligible_for_explicit_acceptance"])

    def test_source_ranking_is_claim_specific_and_keeps_unassessed_sources(self):
        ranked = rank_source_evidence(["src:low", "src:high", "src:unknown"], [
            {"source_id": "src:low", "trust_level": "low", "authority_scope": "general calligraphy",
             "verified_identity": False, "registry_status": "provisional"},
            {"source_id": "src:high", "trust_level": "high", "authority_scope": "calligraphy stroke sequence",
             "verified_identity": True, "registry_status": "verified",
             "independence_group": "national-standard"},
        ])
        self.assertEqual(["src:high", "src:low", "src:unknown"],
                         [item["source_id"] for item in ranked])
        self.assertEqual("unassessed", ranked[-1]["assessment_status"])

    def test_ranked_selection_keeps_equal_rank_conflicts_unresolved(self):
        findings = []
        for identifier in ("f1", "f2"):
            findings.append({
                "finding_id": identifier, "node_id": "line-1", "domain": "WORK",
                "review_status": "verified",
                "taxonomy_annotation": {"concept_id": "cwsr.work.balance", "value": "balanced"},
                "source_refs": [identifier],
                "source_assessments": [{
                    "source_id": identifier, "trust_level": "high",
                    "authority_scope": "calligraphy work structure",
                    "verified_identity": True, "registry_status": "verified",
                }],
            })
        result = select_ranked_applicable_findings(findings)
        self.assertEqual([], result["selected_findings"])
        self.assertEqual("equal_source_rank_requires_conflict_review",
                         result["unresolved_groups"][0]["reason"])

    def test_out_of_scope_high_trust_source_does_not_beat_applicable_source(self):
        findings = [
            {
                "finding_id": "irrelevant-high", "node_id": "line-1", "domain": "WORK",
                "scope": "line", "review_status": "verified",
                "taxonomy_annotation": {"concept_id": "cwsr.work.balance", "value": "x"},
                "source_refs": ["src:medical"],
                "source_assessments": [{
                    "source_id": "src:medical", "trust_level": "high",
                    "authority_scope": "medical device calibration",
                    "verified_identity": True, "registry_status": "verified",
                }],
            },
            {
                "finding_id": "applicable-low", "node_id": "line-1", "domain": "WORK",
                "scope": "line", "review_status": "verified",
                "taxonomy_annotation": {"concept_id": "cwsr.work.balance", "value": "y"},
                "source_refs": ["src:calligraphy"],
                "source_assessments": [{
                    "source_id": "src:calligraphy", "trust_level": "low",
                    "authority_scope": "calligraphy work composition and line structure",
                    "verified_identity": False, "registry_status": "provisional",
                }],
            },
        ]
        result = select_ranked_applicable_findings(findings)
        self.assertEqual(["applicable-low"],
                         [item["finding_id"] for item in result["selected_findings"]])


if __name__ == "__main__":
    unittest.main()
