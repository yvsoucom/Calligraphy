"""Regression tests for the canonical Li Bai poem instance authored by the generic composer."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    compose_score, load_request,
)
from layer2_notation.notation_system.validation.score_semantic_validator import validate_score

ROOT = Path(__file__).resolve().parents[1]
REQUEST = ROOT / "layer1_intelligence" / "notation_authoring" / "examples" / "requests" / "libai_jingyesi_kaishu_v1_2_1.json"
SCHEMA = ROOT / "layer2_notation" / "notation_system" / "schemas" / "cwsr-score-v1.2.1.schema.json"
OUTPUT = ROOT / "layer2_notation" / "notation_instance" / "instances" / "libai_jingyesi_kaishu_v1.2.1.json"
EXPECTED_LINES = ["床前明月光，", "疑是地上霜。", "举头望明月，", "低头思故乡。"]


class TestLibaiJingyesiGenericComposer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.request = load_request(REQUEST)
        cls.score, cls.report = compose_score(
            cls.request,
            allow_proposed=False,
            use_web_research=False,
        )

    def test_uses_canonical_cwsr_schema_and_generic_composer(self):
        self.assertEqual("cwsr.calligraphy_score", self.score["schema_id"])
        self.assertEqual("1.2.1", self.score["schema_version"])
        self.assertEqual("cwsr-libai-jingyesi-kaishu-v1-2-1", self.score["score_id"])
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual([], list(Draft202012Validator(schema).iter_errors(self.score)))
        self.assertEqual([], validate_score(self.score, allow_proposed=False))

    def test_preserves_the_four_poem_lines_and_all_character_occurrences(self):
        pages = self.score["work"]["pages"]
        lines = [line for page in pages for line in page["lines"]]
        self.assertEqual(EXPECTED_LINES, [line["text"] for line in lines])
        self.assertEqual(24, sum(len(line["characters"]) for line in lines))
        self.assertEqual(20, sum(
            character["glyph"] not in "，。！？；：、,.!?;:"
            for line in lines for character in line["characters"]
        ))
        for line, expected in zip(lines, EXPECTED_LINES):
            self.assertEqual(
                [glyph for glyph in expected if glyph not in "，。！？；：、,.!?;:"],
                [item["glyph"] for item in line["characters"]],
            )

    def test_character_stroke_plans_are_source_grounded_and_complete(self):
        characters = [
            character
            for page in self.score["work"]["pages"]
            for line in page["lines"]
            for character in line["characters"]
            if character["glyph"] not in "，。！？；：、,.!?;:"
        ]
        self.assertTrue(characters)
        for character in characters:
            with self.subTest(glyph=character["glyph"], character_id=character["character_id"]):
                plan = character.get("stroke_plan")
                self.assertIsInstance(plan, dict)
                self.assertEqual("complete", plan.get("plan_status"))
                self.assertTrue(plan.get("strokes"))
                self.assertTrue(plan.get("source_refs") or plan.get("authoring", {}).get("source_refs"))
                for index, stroke in enumerate(plan["strokes"], start=1):
                    self.assertEqual(index, stroke["stroke_index"])
                    self.assertTrue(stroke.get("stroke_type_concept_id"))
                    self.assertIsInstance(stroke.get("rhythm"), dict)
                    self.assertIsInstance(stroke.get("performance"), dict)

    def test_does_not_inject_scenario_rhythm_or_performance(self):
        work = self.score["work"]
        self.assertEqual("source_transcription", work["information"]["attributes"]["authoring_scenario"])
        self.assertNotIn("rhythm", work)
        self.assertNotIn("performance", work)
        self.assertEqual([], self.score.get("rhythm", {}).get("annotations", []))
        self.assertEqual([], self.score.get("performance", {}).get("events", []))

    def test_analysis_report_records_hierarchy_and_knowledge_resolution(self):
        self.assertEqual(
            ["whole_work", "page", "line", "character", "stroke"],
            self.report["recursive_composition"]["canonical_hierarchy"],
        )
        self.assertEqual("kaishu", self.report["script_profile"])
        self.assertEqual(17, len(self.report["character_knowledge"]["occurrences"]))
        self.assertGreater(self.report["stroke_plans_composed"], 0)


if __name__ == "__main__":
    unittest.main()
