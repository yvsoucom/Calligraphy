"""Unit tests for CWSR v1.2.1 semantic validation."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
import unittest

from layer2_notation.notation_system.validation.score_semantic_validator import validate_score
from layer2_notation.notation_system.validation.taxonomy_loader import load_all_domain_taxonomies, load_taxonomy_manifest


def candidate_score():
    manifest = load_taxonomy_manifest()
    taxonomy = load_all_domain_taxonomies()
    return {
        "schema_id": "cwsr.calligraphy_score",
        "schema_version": "1.2.1",
        "score_id": "score-test",
        "score_version": "0.1",
        "taxonomy_versions": {
            "taxonomy_manifest_version": manifest["taxonomy_manifest_version"],
            "domains": {d: taxonomy[d]["taxonomy_version"] for d in ("WORK", "RHYTHM", "PERFORMANCE")},
        },
        "work": {
            "work_id": "work-1",
            "pages": [{
                "page_id": "page-1", "page_index": 1,
                "lines": [{
                    "line_id": "line-1", "line_index": 1,
                    "characters": [{
                        "character_id": "char-1", "character_index": 1, "glyph": "永",
                        "components": [],
                        "stroke_plan": {"plan_status": "complete", "strokes": [{
                            "stroke_id": "char-1-stroke-1", "stroke_index": 1,
                            "character_sequence_index": 1,
                            "component_membership": {
                                "status": "UNRESOLVED", "component_id": None,
                                "component_sequence_index": None,
                                "character_sequence_index": 1,
                                "review_required": True,
                            },
                            "stroke_type_concept_id": concept_id("WORK", "stroke"),
                            "rhythm": {}, "performance": {},
                        }]},
                    }],
                }],
            }],
        },
    }


def concept_id(domain, required_scope):
    taxonomy = load_all_domain_taxonomies()[domain]
    return next(c["id"] for c in taxonomy["concepts"] if required_scope in c.get("scope", []))


class TestScoreSemanticValidator(unittest.TestCase):
    def test_determinate_stroke_candidate_passes_in_draft_mode(self):
        score = candidate_score()
        self.assertEqual([], validate_score(score, allow_proposed=True))


    def test_missing_component_membership_fails(self):
        score = candidate_score()
        stroke = score["work"]["pages"][0]["lines"][0]["characters"][0]["stroke_plan"]["strokes"][0]
        del stroke["component_membership"]
        errors = validate_score(score, allow_proposed=True, require_component_membership=True)
        self.assertTrue(any("explicit ASSIGNED or UNRESOLVED membership" in error for error in errors))

    def test_assigned_membership_requires_declared_component_and_local_order(self):
        score = candidate_score()
        stroke = score["work"]["pages"][0]["lines"][0]["characters"][0]["stroke_plan"]["strokes"][0]
        stroke["component_membership"] = {
            "status": "ASSIGNED", "component_id": "missing-component",
            "component_sequence_index": 1, "character_sequence_index": 1,
            "review_required": False,
        }
        errors = validate_score(score, allow_proposed=True, require_component_membership=True)
        self.assertTrue(any("must reference a declared character component" in error for error in errors))

    def test_missing_stroke_plan_fails(self):
        score = candidate_score()
        del score["work"]["pages"][0]["lines"][0]["characters"][0]["stroke_plan"]
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("determinate stroke plan is required" in error for error in errors))

    def test_empty_stroke_sequence_fails(self):
        score = candidate_score()
        score["work"]["pages"][0]["lines"][0]["characters"][0]["stroke_plan"]["strokes"] = []
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("non-empty determinate sequence" in error for error in errors))

    def test_stroke_requires_rhythm_performance_and_work_type(self):
        score = candidate_score()
        stroke = score["work"]["pages"][0]["lines"][0]["characters"][0]["stroke_plan"]["strokes"][0]
        del stroke["rhythm"]
        del stroke["performance"]
        del stroke["stroke_type_concept_id"]
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("explicit RHYTHM carrier" in error for error in errors))
        self.assertTrue(any("explicit PERFORMANCE carrier" in error for error in errors))
        self.assertTrue(any("determinate WORK stroke type" in error for error in errors))

    def test_non_contiguous_stroke_order_fails(self):
        score = candidate_score()
        stroke = score["work"]["pages"][0]["lines"][0]["characters"][0]["stroke_plan"]["strokes"][0]
        stroke["stroke_index"] = 2
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("expected 1" in error for error in errors))

    def test_unknown_concept_fails(self):
        score = candidate_score()
        score["work"]["work_concept_annotations"] = [{"concept_id": "cwsr.work.not_real"}]
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("unknown concept ID" in e for e in errors))

    def test_cross_domain_concept_fails(self):
        score = candidate_score()
        rhythm_concept = concept_id("RHYTHM", "whole_work")
        score["work"]["work_concept_annotations"] = [{"concept_id": rhythm_concept}]
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("expected WORK concept" in e for e in errors))

    def test_wrong_scope_fails(self):
        score = candidate_score()
        # Choose a WORK concept restricted to stroke, then attach it to the work.
        cid = next(c["id"] for c in load_all_domain_taxonomies()["WORK"]["concepts"] if c.get("scope") == ["stroke"])
        score["work"]["work_concept_annotations"] = [{"concept_id": cid}]
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("not declared for scope" in e for e in errors))

    def test_duplicate_structural_id_fails(self):
        score = candidate_score()
        score["work"]["pages"][0]["lines"][0]["characters"][0]["character_id"] = "work-1"
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("duplicate ID" in e for e in errors))

    def test_missing_or_wrong_taxonomy_pin_fails(self):
        score = candidate_score()
        score["taxonomy_versions"]["domains"]["RHYTHM"] = "9.9.9"
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("taxonomy_versions.domains.RHYTHM" in e for e in errors))

    def test_rejected_concept_always_fails(self):
        score = candidate_score()
        taxonomy = load_all_domain_taxonomies()
        rejected = dict(taxonomy)
        rejected["WORK"] = dict(taxonomy["WORK"])
        rejected["WORK"]["concepts"] = [dict(c, status="REJECTED") if c["id"] == concept_id("WORK", "whole_work") else c for c in taxonomy["WORK"]["concepts"]]
        score["work"]["work_concept_annotations"] = [{"concept_id": concept_id("WORK", "whole_work")}]
        errors = validate_score(score, allow_proposed=True, taxonomy=rejected)
        self.assertTrue(any("rejected concept" in e for e in errors))

    def test_performance_target_must_resolve(self):
        score = candidate_score()
        cid = concept_id("PERFORMANCE", "whole_work")
        score["performance"] = {"events": [{"event_id": "event-1", "concept_id": cid, "target_ids": ["missing-target"]}]}
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("unresolved structural target" in e for e in errors))

    def test_provenance_reference_must_resolve(self):
        score = candidate_score()
        cid = concept_id("RHYTHM", "whole_work")
        score["rhythm"] = {"annotations": [{"annotation_id": "rhythm-1", "concept_id": cid, "provenance_refs": ["prov-missing"]}]}
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("unresolved provenance ID" in e for e in errors))




class TypedLayoutSemanticTests(unittest.TestCase):
    def test_missing_layout_origin_is_rejected(self):
        score = candidate_score()
        score["work"]["layout"] = {"writing_mode":"vertical"}
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("layout.origin" in item for item in errors))

    def test_positive_character_scale_is_accepted(self):
        score = candidate_score()
        char = score["work"]["pages"][0]["lines"][0]["characters"][0]
        char["size"] = {"mode":"relative","relative_scale":1.2,"origin":"explicit"}
        errors = validate_score(score, allow_proposed=True)
        self.assertFalse(any("size.relative_scale" in item for item in errors))

if __name__ == "__main__":
    unittest.main()
