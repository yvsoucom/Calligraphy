"""Regression tests for explicit CWSR v1.2.2 component trees and measured geometry."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from layer2_notation.notation_system.validation.cwsr_schema_loader import build_score_validator

from layer1_intelligence.notation_authoring.general_cwsr_composer import AuthoringRequest, compose_score
from layer2_notation.notation_system.validation.score_semantic_validator import validate_score
from layer2_notation.notation_system.validation.taxonomy_loader import load_all_domain_taxonomies

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "layer2_notation" / "notation_system" / "schemas" / "cwsr-score-v1.2.2.schema.json"
EMPTY_KNOWLEDGE = Path("/__component_tree_empty_knowledge__")
CNS_LAND_RECORD = "https://www.cns11643.gov.tw/wordView.jsp?ID=83810&la=0"


def stroke_plans(text: str) -> dict[str, dict]:
    concepts = load_all_domain_taxonomies()["WORK"]["concepts"]
    stroke_type = next(item["id"] for item in concepts if "stroke" in item.get("scope", []))
    return {
        glyph: {
            "plan_status": "complete",
            "authoring": {"origin": "human_authored", "author": "component-tree test fixture"},
            "strokes": [{
                "stroke_id": f"{glyph}-stroke-1",
                "stroke_index": 1,
                "stroke_type_concept_id": stroke_type,
                "rhythm": {},
                "performance": {},
            }],
        }
        for glyph in dict.fromkeys(ch for ch in text if not ch.isspace())
    }


def exact_di_tree() -> dict:
    return {
        "notation": "unicode_ids",
        "analysis_kind": "external_graphic_structure",
        "glyph_form_ref": "CNS11643:U+5730:CNS-1-4762",
        "script_profile": "kaishu",
        "source_profile": "CNS11643 standardized glyph record",
        "source_refs": [CNS_LAND_RECORD],
        "root": {
            "node_id": "地-root",
            "glyph": "地",
            "relation_operator": "⿰",
            "operand_order": [1, 2],
            "decomposition_status": "verified_exact_glyph",
            "source_refs": [CNS_LAND_RECORD],
            "children": [
                {
                    "node_id": "土-left",
                    "glyph": "土",
                    "decomposition_status": "verified_exact_glyph",
                    "source_refs": [CNS_LAND_RECORD],
                    "geometry": {
                        "bounding_box": {
                            "x": 0.02, "y": 0.24, "width": 0.38, "height": 0.52,
                            "coordinate_space": "character_normalized",
                        },
                        "measurement_context": {
                            "glyph_exemplar_ref": "CNS11643:U+5730:CNS-1-4762",
                            "script_profile": "kaishu",
                            "coordinate_origin": "top_left",
                            "measurement_method": "manual_annotation",
                            "source_refs": [CNS_LAND_RECORD],
                        },
                    },
                },
                {
                    "node_id": "也-right",
                    "glyph": "也",
                    "decomposition_status": "verified_exact_glyph",
                    "source_refs": [CNS_LAND_RECORD],
                },
            ],
        },
    }


class TestComponentTreeV121(unittest.TestCase):
    def setUp(self):
        self.validator = build_score_validator("1.2.2")
        self.score, self.coverage = compose_score(
            AuthoringRequest(
                text="地",
                script_profile="kaishu",
                title="Component Tree Regression",
                component_trees={"地": exact_di_tree()},
                stroke_plans=stroke_plans("地"),
            ),
            allow_proposed=True,
            knowledge_root=EMPTY_KNOWLEDGE,
        )

    def test_composer_attaches_explicit_ids_tree_and_component_geometry(self):
        character = self.score["work"]["pages"][0]["lines"][0]["characters"][0]
        tree = character["component_tree"]
        self.assertEqual(tree["root"]["glyph"], "地")
        self.assertEqual(tree["root"]["relation_operator"], "⿰")
        self.assertEqual([x["glyph"] for x in tree["root"]["children"]], ["土", "也"])
        self.assertIn("地-root", tree["root"]["node_id"])
        self.assertIn("bounding_box", tree["root"]["children"][0]["geometry"])
        self.assertEqual(self.coverage["component_trees"]["attached_occurrences"], 1)
        self.validator.validate(self.score)
        self.assertEqual(validate_score(self.score, allow_proposed=True), [])

    def test_component_sequences_compose_only_with_sourced_unique_order(self):
        local = stroke_plans("土也")
        for glyph, plan in local.items():
            for stroke in plan["strokes"]:
                stroke["source_refs"] = ["https://example.org/component-sequence/" + glyph]
        score, coverage = compose_score(
            AuthoringRequest(
                text="地",
                script_profile="kaishu",
                component_trees={"地": exact_di_tree()},
                component_stroke_sequences={
                    glyph: plan["strokes"] for glyph, plan in local.items()
                },
                component_order_constraints={"地": [{
                    "before": {"component_glyph": "土", "stroke_index": 1},
                    "after": {"component_glyph": "也", "stroke_index": 1},
                    "source_refs": ["https://example.org/whole-character-order"],
                }]},
            ),
            allow_proposed=True,
            knowledge_root=EMPTY_KNOWLEDGE,
        )
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertEqual(character["stroke_plan"]["authoring"]["origin"], "source_derived")
        self.assertEqual(len(character["stroke_plan"]["strokes"]), 2)
        self.assertEqual(
            [item["information"]["attributes"]["component_sequence_source"]["component_glyph"]
             for item in character["stroke_plan"]["strokes"]],
            ["土", "也"],
        )
        self.assertEqual(coverage["component_stroke_sequence_inference"]["inferred"], 1)
        self.validator.validate(score)

    def test_glyph_template_node_ids_are_namespaced_per_occurrence(self):
        score, report = compose_score(
            AuthoringRequest(
                text="地地",
                script_profile="kaishu",
                component_trees={"地": exact_di_tree()},
                stroke_plans=stroke_plans("地地"),
            ),
            allow_proposed=True,
            knowledge_root=EMPTY_KNOWLEDGE,
        )
        chars = score["work"]["pages"][0]["lines"][0]["characters"]
        ids = []
        for char in chars:
            ids.extend(
                node["node_id"]
                for node in [char["component_tree"]["root"], *char["component_tree"]["root"]["children"]]
            )
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(report["component_trees"]["attached_occurrences"], 2)
        self.assertEqual(validate_score(score, allow_proposed=True), [])

    def test_root_glyph_must_match_character_occurrence(self):
        score = copy.deepcopy(self.score)
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        character["component_tree"]["root"]["glyph"] = "土"
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("root.glyph" in error for error in errors))

    def test_verified_node_requires_source_or_provenance(self):
        score = copy.deepcopy(self.score)
        root = score["work"]["pages"][0]["lines"][0]["characters"][0]["component_tree"]["root"]
        root.pop("source_refs")
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("verified exact-glyph node requires" in error for error in errors))

    def test_measured_box_must_stay_inside_normalized_character_cell(self):
        score = copy.deepcopy(self.score)
        geometry = score["work"]["pages"][0]["lines"][0]["characters"][0]["component_tree"]["root"]["children"][0]["geometry"]
        geometry["bounding_box"]["x"] = 0.8
        geometry["bounding_box"]["width"] = 0.4
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("within the normalized character cell" in error for error in errors))

    def test_measurement_context_script_must_match_tree_script(self):
        score = copy.deepcopy(self.score)
        context = score["work"]["pages"][0]["lines"][0]["characters"][0]["component_tree"]["root"]["children"][0]["geometry"]["measurement_context"]
        context["script_profile"] = "xingshu"
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("must match component tree script_profile" in error for error in errors))

    def test_operator_arity_and_operand_order_are_semantically_checked(self):
        score = copy.deepcopy(self.score)
        root = score["work"]["pages"][0]["lines"][0]["characters"][0]["component_tree"]["root"]
        root["operand_order"] = [2, 1]
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("contiguous one-based order" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
