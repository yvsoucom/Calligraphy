import unittest

from layer1_intelligence.notation_authoring.taxonomy_mapping_agent import (
    accept_taxonomy_mapping, assess_taxonomy_candidates, build_taxonomy_candidate_packet,
)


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
                   "claim": "Brush gesture", "source_refs": ["src:2"]}
        def agent(packet):
            return {"assessments": [{
                "concept_id": "cwsr.performance.character.performance.brush_gesture",
                "semantic": {"status": "supported", "domain_match": True, "scope_match": True},
                "evidence": {"status": "supports", "source_refs": ["src:2"]},
            }]}
        finding["taxonomy_mapping_review"] = assess_taxonomy_candidates(finding, agent, taxonomies=self.taxonomies)
        with self.assertRaises(ValueError):
            accept_taxonomy_mapping(finding, concept_id="cwsr.performance.character.performance.brush_gesture",
                                    reviewer="reviewer-1", taxonomies=self.taxonomies)
        accepted = accept_taxonomy_mapping(finding, concept_id="cwsr.performance.character.performance.brush_gesture",
                                           expression={"gesture": "documented"}, reviewer="reviewer-1",
                                           taxonomies=self.taxonomies)
        self.assertEqual(accepted["taxonomy_annotation"]["expression"]["gesture"], "documented")


if __name__ == "__main__":
    unittest.main()
