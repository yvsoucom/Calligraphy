# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

import unittest

from layer1_intelligence.notation_authoring.taxonomy_annotation_mapper import (
    apply_explicit_taxonomy_annotations,
)


class TaxonomyAnnotationMapperTests(unittest.TestCase):
    def setUp(self):
        self.score = {
            "work": {
                "work_id": "work-1",
                "pages": [{"page_id": "page-1", "lines": [{
                    "line_id": "line-1", "characters": [{
                        "character_id": "char-1", "glyph": "永"
                    }]
                }]}],
            }
        }
        def concept(concept_id, domain, scope, label):
            return {
                "id": concept_id, "domain": domain, "scope": [scope],
                "status": "SOURCE_SUPPORTED" if domain == "WORK" else "PROPOSED",
                "name": {"en": label},
                "semantic_definition": {"en": f"Test fixture definition for {label}."},
                "ontology": {
                    "kind": "unresolved", "subject_area": {"en": f"Test {domain} concept"},
                    "scope": [scope], "attributes": [], "constraints": [], "relations": [],
                },
                "semantic_review": {"status": "CANDIDATE", "review_required": True},
            }
        self.taxonomies = {
            "WORK": {"concepts": [concept("cwsr.work.character.structure", "WORK", "character", "Character structure")]},
            "RHYTHM": {"concepts": [concept("cwsr.rhythm.line.pulse", "RHYTHM", "line", "Line pulse")]},
            "PERFORMANCE": {"concepts": [concept("cwsr.performance.character.gesture", "PERFORMANCE", "character", "Character gesture")]},
        }

    def test_explicit_work_mapping_is_applied_at_exact_scope(self):
        result = apply_explicit_taxonomy_annotations(
            self.score,
            [{"finding_id": "f1", "node_id": "char-1", "scope": "character",
              "domain": "WORK", "claim": "Balanced structure", "source_refs": ["src:1"],
              "taxonomy_annotation": {"concept_id": "cwsr.work.character.structure", "value": "balanced"}}],
            taxonomies=self.taxonomies,
        )
        node = self.score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertEqual(result["applied_count"], 1)
        self.assertEqual(node["work_concept_annotations"][0]["concept_id"], "cwsr.work.character.structure")
        self.assertEqual(node["work_concept_annotations"][0]["source_refs"], ["src:1"])

    def test_wrong_scope_and_wrong_domain_are_not_applied(self):
        findings = [
            {"finding_id": "f2", "node_id": "line-1", "scope": "line", "domain": "WORK",
             "taxonomy_annotation": {"concept_id": "cwsr.work.character.structure", "value": "x"}},
            {"finding_id": "f3", "node_id": "line-1", "scope": "line", "domain": "PERFORMANCE",
             "taxonomy_annotation": {"concept_id": "cwsr.rhythm.line.pulse", "expression": {}}},
        ]
        result = apply_explicit_taxonomy_annotations(self.score, findings, taxonomies=self.taxonomies)
        self.assertEqual(result["applied_count"], 0)
        self.assertEqual({x["reason"] for x in result["skipped"]},
                         {"concept_not_valid_at_scope", "wrong_taxonomy_domain"})

    def test_rhythm_and_performance_use_schema_specific_carriers(self):
        findings = [
            {"finding_id": "f4", "node_id": "line-1", "scope": "line", "domain": "RHYTHM",
             "claim": "Pulse pattern", "source_refs": ["src:2"],
             "taxonomy_annotation": {"concept_id": "cwsr.rhythm.line.pulse", "value": "steady"}},
            {"finding_id": "f5", "node_id": "char-1", "scope": "character", "domain": "PERFORMANCE",
             "claim": "Gesture description", "source_refs": ["src:3"],
             "taxonomy_annotation": {"concept_id": "cwsr.performance.character.gesture", "expression": {"gesture": "described"}}},
        ]
        result = apply_explicit_taxonomy_annotations(self.score, findings, taxonomies=self.taxonomies)
        line = self.score["work"]["pages"][0]["lines"][0]
        char = line["characters"][0]
        self.assertEqual(result["applied_count"], 2)
        self.assertEqual(line["rhythm"]["annotations"][0]["concept_id"], "cwsr.rhythm.line.pulse")
        self.assertEqual(char["performance"]["events"][0]["concept_id"], "cwsr.performance.character.gesture")


if __name__ == "__main__":
    unittest.main()
