# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

import json
import unittest
from pathlib import Path

from domains.calligraphy.tools.render_symbol_score import render_svg


ROOT = Path(__file__).resolve().parents[1]
SCORE_PATH = ROOT / "domains/calligraphy/scores/kuai_xue_shi_qing_xingshu_symbol_score.json"


class KuaiXueShiQingSymbolScoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.score = json.loads(SCORE_PATH.read_text(encoding="utf-8"))

    def test_main_text_has_24_ordered_characters(self):
        content = self.score["content"]
        self.assertEqual(content["character_count"], 24)
        self.assertEqual(len(content["characters_in_order"]), 24)
        self.assertEqual("".join(content["characters_in_order"]), "羲之頓首快雪時晴佳想安善未果為結力不次王羲之頓首")

    def test_inscription_is_separate(self):
        inscription = self.score["content"]["separate_inscription"]
        self.assertEqual(inscription["text"], "山陰張侯")
        self.assertTrue(inscription["not_part_of_main_text"])

    def test_character_strokes_are_not_fabricated(self):
        for item in self.score["score_notation"]["characters"]:
            self.assertEqual(item["stroke_sequence_status"], "not_transcribed")
            self.assertEqual(item["stroke_sequence"], [])

    def test_phrase_groups_are_explicitly_editorial(self):
        self.assertEqual(len(self.score["editorial_groups"]), 6)
        self.assertEqual(self.score["score_notation"]["line_and_page"]["lineation"], "unassigned_pending_source_image_transcription")

    def test_svg_export_contains_all_24_characters_and_disclaimer(self):
        svg = render_svg(self.score)
        for character in self.score["content"]["characters_in_order"]:
            self.assertIn(character, svg)
        self.assertIn("NOT the historical four-line layout", svg)
        self.assertIn("provisional interpretation cues", svg)


if __name__ == "__main__":
    unittest.main()
