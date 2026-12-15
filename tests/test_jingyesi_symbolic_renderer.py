# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Tests for the Li Bai 《静夜思》 symbolic-score PDF renderer."""

import json
import tempfile
import unittest
from pathlib import Path

from tools.render_jingyesi_symbolic_score import build_render_model, render_pdf


ROOT = Path(__file__).resolve().parents[1]
SCORE_PATH = (
    ROOT / "layer2_notation/notation_instance/instances/"
    "libai_jingyesi_kaishu_symbolic_score_v0.5.json"
)


class JingyesiSymbolicRendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.score = json.loads(SCORE_PATH.read_text(encoding="utf-8"))

    def test_render_model_preserves_poem_text_and_column_order(self):
        model = build_render_model(self.score)
        self.assertEqual(len(model["columns"]), 4)
        self.assertEqual(
            "".join(column["text"] for column in model["columns"]),
            "床前明月光疑是地上霜举头望明月低头思故乡",
        )
        self.assertEqual(
            [column["text"] for column in model["columns"]],
            ["床前明月光", "疑是地上霜", "举头望明月", "低头思故乡"],
        )

    def test_render_model_retains_version_and_script(self):
        model = build_render_model(self.score)
        self.assertEqual(model["score_version"], "0.5.0")
        self.assertEqual(model["notation_version"], "0.5.0")
        self.assertEqual(model["script_name"], "楷书")

    def test_render_model_exposes_per_character_symbolic_tokens(self):
        model = build_render_model(self.score)
        first_event = model["columns"][0]["events"][0]
        self.assertEqual(
            first_event["symbolic_character"]["structure_token"],
            "STRUCTURE.COMPONENTS",
        )
        self.assertEqual(
            first_event["symbolic_character"]["rhythm_token"],
            "RHYTHM.ACCENT",
        )

    def test_render_model_rejects_character_text_mismatch(self):
        damaged = json.loads(json.dumps(self.score))
        damaged["systems"][0]["characters"][0]["glyph"] = "错"
        with self.assertRaisesRegex(ValueError, "do not match"):
            build_render_model(damaged)

    def test_render_model_rejects_poem_order_mismatch(self):
        damaged = json.loads(json.dumps(self.score))
        damaged["systems"][0]["text"] = "错前明月光"
        with self.assertRaisesRegex(ValueError, "do not match"):
            build_render_model(damaged)

    def test_pdf_is_generated_from_json_score(self):
        try:
            import reportlab  # noqa: F401
        except ImportError:
            self.skipTest("ReportLab is not installed.")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "jingyesi.pdf"
            render_pdf(SCORE_PATH, output)
            self.assertTrue(output.exists())
            self.assertGreater(output.stat().st_size, 1000)
            self.assertEqual(output.read_bytes()[:5], b"%PDF-")


if __name__ == "__main__":
    unittest.main()
