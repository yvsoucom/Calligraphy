"""Schema and semantic conformance tests for Li Bai CWSR v1.2.1 scenarios."""
import json
import unittest
from pathlib import Path

import jsonschema

from layer1_intelligence.notation_authoring.libai_jingyesi_v1_2_1_scenarios import (
    POEM_LINES,
    POEM_TEXT,
    build_three_scenarios,
)
from layer2_notation.notation_system.validation.score_semantic_validator import validate_score

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = (
    ROOT / "layer2_notation" / "notation_system" / "schemas"
    / "cwsr-score-v1.2.1.schema.json"
)


class TestLiBaiCWSRv12Scenarios(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(cls.schema)
        cls.validator = jsonschema.Draft202012Validator(cls.schema)
        cls.scenarios = build_three_scenarios()

    def test_exactly_three_named_scenarios(self):
        self.assertEqual(
            {"01_quiet_studio.json", "02_rhythm_authored.json", "03_full_performance.json"},
            set(self.scenarios),
        )

    def test_each_scenario_passes_json_schema(self):
        for filename, score in self.scenarios.items():
            with self.subTest(scenario=filename):
                self.assertEqual([], list(self.validator.iter_errors(score)))

    def test_each_scenario_passes_semantic_validation_in_draft_mode(self):
        for filename, score in self.scenarios.items():
            with self.subTest(scenario=filename):
                self.assertEqual([], validate_score(score, allow_proposed=True))

    def test_all_twenty_character_occurrences_are_preserved(self):
        expected = "".join(POEM_LINES)
        self.assertEqual(20, len(expected))
        for filename, score in self.scenarios.items():
            with self.subTest(scenario=filename):
                lines = score["work"]["pages"][0]["lines"]
                actual_lines = [
                    "".join(character["glyph"] for character in line["characters"])
                    for line in lines
                ]
                self.assertEqual(list(POEM_LINES), actual_lines)
                self.assertEqual(expected, "".join(actual_lines))
                self.assertEqual(POEM_TEXT, score["work"]["text"])

    def test_three_scenarios_have_distinct_annotation_profiles(self):
        quiet, rhythm, full = (
            self.scenarios["01_quiet_studio.json"],
            self.scenarios["02_rhythm_authored.json"],
            self.scenarios["03_full_performance.json"],
        )
        self.assertLess(
            len(quiet["work"]["rhythm"]["annotations"]),
            len(rhythm["work"]["rhythm"]["annotations"]),
        )
        self.assertGreater(
            sum(len(line.get("rhythm", {}).get("annotations", []))
                for line in rhythm["work"]["pages"][0]["lines"]),
            0,
        )
        self.assertNotIn("performance", rhythm["work"]["pages"][0]["lines"][0])
        self.assertGreater(len(full["work"]["performance"]["events"]), 0)
        self.assertIn("performance", full["work"]["pages"][0]["lines"][0])
        self.assertIn(
            "performance",
            full["work"]["pages"][0]["lines"][0]["characters"][0],
        )

    def test_rhythm_authored_scenario_does_not_require_clock_time(self):
        score = self.scenarios["02_rhythm_authored.json"]
        self.assertNotIn("clock_reference", json.dumps(score))
        self.assertTrue(
            all(
                "time" not in event
                for event in score.get("performance", {}).get("events", [])
            )
        )

    def test_full_performance_keeps_audience_presentation_optional(self):
        score = self.scenarios["03_full_performance.json"]
        presentation = next(
            event for event in score["work"]["performance"]["events"]
            if event["event_id"] == "performance-presentation"
        )
        self.assertEqual("optional", presentation["normative_status"])

    def test_no_stroke_geometry_or_trajectory_is_fabricated(self):
        for filename, score in self.scenarios.items():
            with self.subTest(scenario=filename):
                for page in score["work"]["pages"]:
                    for line in page["lines"]:
                        for character in line["characters"]:
                            self.assertNotIn("stroke_plan", character)
                serialized = json.dumps(score, ensure_ascii=False).lower()
                self.assertNotIn("trajectory_points", serialized)
                self.assertNotIn("stroke_geometry", serialized)


if __name__ == "__main__":
    unittest.main()
