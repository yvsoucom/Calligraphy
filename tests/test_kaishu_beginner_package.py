# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Regression checks for the first Kaishu teaching-score package."""
import json
import unittest
from pathlib import Path

from layer1_intelligence.notation_system_develop.knowledge.validate_kaishu_package import (
    validate_package,
)


ROOT = Path(__file__).resolve().parents[1]


class KaishuBeginnerPackageTests(unittest.TestCase):
    def setUp(self):
        self.knowledge = json.loads(
            (ROOT / "layer1_intelligence/notation_system_develop/knowledge/"
             "kaishu_beginner_knowledge_v1.json").read_text(encoding="utf-8")
        )
        self.score = json.loads(
            (ROOT / "layer2_notation/notation_instance/instances/"
             "libai_jingyesi_kaishu_v0.1.json").read_text(encoding="utf-8")
        )

    def test_initial_package_is_structurally_consistent(self):
        self.assertEqual(validate_package(self.knowledge, self.score), [])

    def test_poem_has_twenty_characters_in_four_verses(self):
        self.assertEqual(self.score["text"]["character_count"], 20)
        self.assertEqual(len(self.score["hierarchy"]["line"]["lines"]), 4)
        self.assertTrue(all(
            len(line["text"]) == 5
            for line in self.score["hierarchy"]["line"]["lines"]
        ))

    def test_unverified_stroke_orders_are_not_claimed_as_verified(self):
        self.assertTrue(all(
            unit["stroke_order_status"] == "untranscribed"
            for unit in self.score["hierarchy"]["character"]["units"]
        ))

    def test_knowledge_covers_structure_rhythm_and_performance(self):
        self.assertTrue(self.knowledge["rhythm"]["semantic_controls"])
        self.assertTrue(self.knowledge["brush_performance"]["semantic_controls"])
        self.assertTrue(self.knowledge["character_structure"]["analysis_dimensions"])
        self.assertTrue(self.knowledge["page_composition"]["analysis_dimensions"])


if __name__ == "__main__":
    unittest.main()
