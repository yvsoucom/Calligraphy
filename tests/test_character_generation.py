# Copyright (c) 2024-2026 Lican Huang and Rui Huang
# SPDX-License-Identifier: MIT

import json
import tempfile
import unittest
from pathlib import Path

from agents.generate_character import STYLES, generate_character


ROOT = Path(__file__).resolve().parents[1]


class FakeLLM:
    def complete_json(self, system_prompt, user_prompt):
        return {
            "composition": {"type": "independent"},
            "strokes": [
                {"id": 1, "type": "heng", "start": [4, 2], "end": [4, 8]},
                {"id": 2, "type": "shu", "start": [2, 5], "end": [8, 5]}
            ],
            "Structure": {},
            "hint": {},
            "style_notes": ["Synthetic test response only."]
        }


class CharacterGenerationTests(unittest.TestCase):
    def test_existing_character_generates_notation_and_image_from_kaishu_template(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = generate_character(ROOT, "永", Path(tmp) / "永", styles=("kaishu",))
            self.assertEqual([x["style"] for x in report["styles"]], ["kaishu"])
            for item in report["styles"]:
                notation = Path(tmp) / "永" / item["notation"]
                svg = Path(tmp) / "永" / item["svg"]
                self.assertTrue(notation.exists())
                self.assertTrue(svg.exists())
                doc = json.loads(notation.read_text(encoding="utf-8"))
                self.assertEqual(doc["character"], "永")
                self.assertEqual(doc["validation"]["status"], "not_validated")
                self.assertGreater(len(doc["payload"]["strokes"]), 0)

    def test_unknown_character_requires_llm_or_source_template(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "No style-specific template"):
                generate_character(ROOT, "龘", Path(tmp) / "龘", styles=("kaishu",))

    def test_non_kaishu_does_not_silently_reuse_kaishu_template(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "will not reuse Kaishu topology"):
                generate_character(ROOT, "永", Path(tmp) / "永", styles=("xingshu",))

    def test_unknown_character_can_be_generated_from_llm_candidate(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = generate_character(
                ROOT, "龘", Path(tmp) / "龘", styles=("kaishu",), llm=FakeLLM()
            )
            self.assertEqual(report["styles"][0]["generation_method"], "llm_generated_candidate")
            self.assertTrue((Path(tmp) / "龘" / "龘_kaishu.svg").exists())

    def test_llm_candidate_can_generate_all_five_style_documents(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = generate_character(ROOT, "永", Path(tmp) / "永", styles=STYLES, llm=FakeLLM())
            self.assertEqual([x["style"] for x in report["styles"]], list(STYLES))
            for style in STYLES:
                doc = json.loads((Path(tmp) / "永" / f"永_{style}.cwsr.json").read_text(encoding="utf-8"))
                self.assertEqual(doc["rendering"]["engine"], "cwsr_style_aware_brush_simulator_v2")
                self.assertTrue((Path(tmp) / "永" / f"永_{style}.svg").exists())

    def test_rejects_multi_character_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "one CJK Chinese character"):
                generate_character(ROOT, "你好", Path(tmp) / "你好")


if __name__ == "__main__":
    unittest.main()
