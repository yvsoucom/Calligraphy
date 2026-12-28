"""Regression tests for recursive reviewed character decomposition.

Copyright (c) 2025-2026 Lican Huang
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for details.
"""
from __future__ import annotations
import unittest
from layer1_intelligence.notation_authoring.general_cwsr_composer import AuthoringRequest, compose_score


class ReviewedComponentDecompositionTests(unittest.TestCase):
    def compose(self, text, **kwargs):
        return compose_score(AuthoringRequest(text=text, script_profile="kaishu", **kwargs),
                             allow_proposed=True, use_web_research=False)

    def test_compound_recurses_and_keeps_unknown_child_unresolved(self):
        score, report = self.compose("明")
        tree = score["work"]["pages"][0]["lines"][0]["characters"][0]["component_tree"]
        self.assertEqual(tree["character_form_type"], "compound")
        root = tree["root"]
        self.assertEqual(root["relation_operator"], "⿰")
        self.assertEqual(root["operand_order"], [1, 2])
        self.assertEqual([x["position"] for x in root["children"]], ["left", "right"])
        self.assertEqual([x["glyph"] for x in root["children"]], ["日", "月"])
        self.assertEqual(root["children"][0]["decomposition_status"], "unresolved")
        self.assertEqual(root["children"][1]["decomposition_status"], "verified_exact_glyph")
        self.assertEqual(report["component_trees"]["reviewed_auto_decomposition"]["compound_characters"], 1)

    def test_independent_character_is_classified(self):
        score, _ = self.compose("月")
        tree = score["work"]["pages"][0]["lines"][0]["characters"][0]["component_tree"]
        self.assertEqual(tree["character_form_type"], "independent")
        self.assertNotIn("children", tree["root"])

    def test_candidate_without_supported_operator_stays_unverified(self):
        score, report = self.compose("床")
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        # Reviewed calligraphy decomposition cannot promote the legacy candidate,
        # but the separate multi-source IDS path may attach a sourced graphic tree.
        self.assertEqual(character["component_tree"]["root"]["decomposition_status"], "candidate")
        self.assertEqual(character["component_tree"]["source_profile"],
                         "multi-source IDS comparison; source trust used only for preferred representation")
        self.assertNotEqual(character["component_tree"]["root"]["decomposition_status"],
                            "verified_exact_glyph")
        unresolved = report["component_trees"]["reviewed_auto_decomposition"]["unresolved_or_candidate"]
        self.assertTrue(any(x["glyph"] == "床" and x["status"] == "compound_position_unresolved" for x in unresolved))

    def test_auto_decomposition_can_be_disabled(self):
        score, report = self.compose("明", auto_decompose_components=False)
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertNotIn("component_tree", character)
        self.assertFalse(report["component_trees"]["reviewed_auto_decomposition"]["enabled"])


if __name__ == "__main__":
    unittest.main()
