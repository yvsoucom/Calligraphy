# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Checks the reusable beginner Kaishu knowledge package independently of retired score drafts."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class KaishuBeginnerKnowledgeTests(unittest.TestCase):
    def setUp(self):
        self.knowledge = json.loads(
            (ROOT / "layer1_intelligence/notation_system_develop/knowledge/"
             "kaishu_beginner_knowledge_v1.json").read_text(encoding="utf-8")
        )

    def test_knowledge_covers_structure_rhythm_and_performance(self):
        self.assertTrue(self.knowledge["rhythm"]["semantic_controls"])
        self.assertTrue(self.knowledge["brush_performance"]["semantic_controls"])
        self.assertTrue(self.knowledge["character_structure"]["analysis_dimensions"])
        self.assertTrue(self.knowledge["page_composition"]["analysis_dimensions"])


if __name__ == "__main__":
    unittest.main()
