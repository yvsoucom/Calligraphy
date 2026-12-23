"""Regression tests for the licensed source-ordered Hanzi Writer geometry fallback."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

from pathlib import Path
from types import SimpleNamespace
import unittest

from layer1_intelligence.notation_authoring.character_knowledge_resolver import (
    resolve_character_knowledge,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
KNOWLEDGE_ROOT = REPO_ROOT / "layer1_intelligence" / "knowledge"


class HanziWriterGeometryFallbackTests(unittest.TestCase):
    def _resolve(self, glyph):
        score = {
            "provenance": [],
            "work": {
                "pages": [{
                    "lines": [{
                        "characters": [{
                            "character_id": f"char-{ord(glyph):x}",
                            "glyph": glyph,
                        }]
                    }]
                }]
            },
        }
        report = resolve_character_knowledge(
            score,
            SimpleNamespace(script_profile="kaishu"),
            knowledge_root=KNOWLEDGE_ROOT,
            repo_root=REPO_ROOT,
        )
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        return score, report, character

    def test_missing_glyphs_have_source_ordered_nonempty_geometry_plans(self):
        expected_counts = {"疑": 14, "霜": 17, "望": 11}
        for glyph, expected_count in expected_counts.items():
            with self.subTest(glyph=glyph):
                score, report, character = self._resolve(glyph)
                plan = character["stroke_plan"]
                self.assertEqual(plan["plan_status"], "complete")
                self.assertEqual(plan["authoring"]["origin"], "source_derived")
                self.assertEqual(len(plan["strokes"]), expected_count)
                self.assertEqual(
                    [stroke["stroke_index"] for stroke in plan["strokes"]],
                    list(range(1, expected_count + 1)),
                )
                self.assertTrue(all(
                    stroke["stroke_type_concept_id"] == "cwsr.work.stroke.path_geometry"
                    and stroke["information"]["attributes"]["geometry_path"]
                    and stroke["information"]["attributes"]["median_points"]
                    for stroke in plan["strokes"]
                ))
                self.assertIn(
                    "prov-knowledge-hanzi-writer-data-arphic",
                    {item["provenance_id"] for item in score["provenance"]},
                )
                occurrence = next(
                    item for item in report["occurrences"] if item["glyph"] == glyph
                )
                self.assertEqual(
                    occurrence["knowledge_status"], "source_ordered_stroke_geometry"
                )

    def test_non_kaishu_does_not_use_font_geometry_fallback(self):
        score = {
            "provenance": [],
            "work": {
                "pages": [{
                    "lines": [{
                        "characters": [{"character_id": "char-x", "glyph": "疑"}]
                    }]
                }]
            },
        }
        report = resolve_character_knowledge(
            score,
            SimpleNamespace(script_profile="xingshu"),
            knowledge_root=KNOWLEDGE_ROOT,
            repo_root=REPO_ROOT,
        )
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertNotIn("stroke_plan", character)
        occurrence = next(
            item for item in report["occurrences"] if item["glyph"] == "疑"
        )
        self.assertEqual(occurrence["knowledge_status"], "no_exact_character_sequence")


if __name__ == "__main__":
    unittest.main()
