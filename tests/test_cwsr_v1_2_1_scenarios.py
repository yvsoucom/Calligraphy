"""Regression tests for human-authored, one-request/one-scenario CWSR authoring."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

import jsonschema

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    compose_score,
    load_text_request,
)
from layer2_notation.notation_system.validation.score_semantic_validator import validate_score

def synthetic_stroke_plans(text: str) -> dict[str, dict]:
    from layer2_notation.notation_system.validation.taxonomy_loader import load_all_domain_taxonomies
    concepts = load_all_domain_taxonomies()["WORK"]["concepts"]
    stroke_type = next(item["id"] for item in concepts if "stroke" in item.get("scope", []))
    return {
        glyph: {
            "plan_status": "complete",
            "authoring": {
                "origin": "human_authored",
                "author": "synthetic scenario test",
                "rationale": "Synthetic test-only stroke row, not a calligraphy transcription.",
            },
            "strokes": [{
                "stroke_id": "template-stroke", "stroke_index": 1,
                "stroke_type_concept_id": stroke_type, "rhythm": {}, "performance": {},
            }],
        }
        for glyph in dict.fromkeys(ch for ch in text if not ch.isspace())
    }


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = (
    ROOT / "layer2_notation" / "notation_system" / "schemas"
    / "cwsr-score-v1.2.1.schema.json"
)
REQUEST_DIR = (
    ROOT / "layer1_intelligence" / "notation_authoring"
    / "examples" / "requests"
)
EMPTY_KNOWLEDGE = Path("/__cwsr_scenario_request_test_no_knowledge__")
REQUESTS = {
    "quiet_studio": "libai_jingyesi_quiet_studio.txt",
    "rhythm_authored": "libai_jingyesi_rhythm_authored.txt",
    "full_performance": "libai_jingyesi_full_performance.txt",
}


class TestCWSRTextRequestScenarios(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(cls.schema)
        cls.validator = jsonschema.Draft202012Validator(cls.schema)
        cls.requests = {}
        cls.scores = {}
        cls.reports = {}
        # The test, not the composer, orchestrates three independent invocations.
        for scenario, filename in REQUESTS.items():
            request = load_text_request(REQUEST_DIR / filename)
            if request.scenario != scenario:
                raise AssertionError(
                    f"{filename} declares {request.scenario!r}, expected {scenario!r}"
                )
            request.stroke_plans = synthetic_stroke_plans(request.text)
            score, report = compose_score(
                request,
                allow_proposed=True,
                knowledge_root=EMPTY_KNOWLEDGE,
            )
            cls.requests[scenario] = request
            cls.scores[scenario] = score
            cls.reports[scenario] = report

    def test_three_request_files_select_three_explicit_scenarios(self):
        self.assertEqual(set(REQUESTS), set(self.requests))
        for scenario, request in self.requests.items():
            with self.subTest(scenario=scenario):
                self.assertEqual(request.scenario, scenario)
                self.assertEqual(
                    self.scores[scenario]["work"]["information"]["attributes"][
                        "authoring_scenario"
                    ],
                    scenario,
                )
                self.assertEqual(self.reports[scenario]["scenario"], scenario)

    def test_each_score_passes_json_schema_and_semantic_validation(self):
        for scenario, score in self.scores.items():
            with self.subTest(scenario=scenario):
                self.assertEqual([], list(self.validator.iter_errors(score)))
                self.assertEqual([], validate_score(score, allow_proposed=True))

    def test_each_scenario_has_a_distinct_score_identifier(self):
        identifiers = {score["score_id"] for score in self.scores.values()}
        self.assertEqual(3, len(identifiers))

    def test_source_text_and_line_structure_are_preserved(self):
        for scenario, request in self.requests.items():
            with self.subTest(scenario=scenario):
                score = self.scores[scenario]
                self.assertEqual(score["work"]["text"], request.text)
                expected_lines = request.text.split("\n")
                actual_lines = [
                    "".join(character["glyph"] for character in line["characters"])
                    for line in score["work"]["pages"][0]["lines"]
                ]
                self.assertEqual(expected_lines, actual_lines)

    def test_scenarios_have_distinct_annotations_at_correct_scopes(self):
        quiet = self.scores["quiet_studio"]["work"]
        rhythm = self.scores["rhythm_authored"]["work"]
        full = self.scores["full_performance"]["work"]

        self.assertGreater(len(quiet["rhythm"]["annotations"]), 0)
        self.assertGreater(len(quiet["performance"]["events"]), 0)

        self.assertGreater(len(rhythm["rhythm"]["annotations"]), 0)
        self.assertTrue(
            all("rhythm" in line for line in rhythm["pages"][0]["lines"])
        )
        self.assertNotIn("performance", rhythm)

        self.assertGreater(len(full["performance"]["events"]), 0)
        self.assertTrue(
            all("performance" in line for line in full["pages"][0]["lines"])
        )
        self.assertIn(
            "performance",
            full["pages"][0]["lines"][0]["characters"][0],
        )

    def test_relative_rhythm_does_not_claim_clock_time_or_bpm(self):
        score = self.scores["rhythm_authored"]
        serialized = json.dumps(score, ensure_ascii=False).lower()
        self.assertNotIn("clock_reference", serialized)
        self.assertNotIn('"bpm"', serialized)
        for event in score.get("performance", {}).get("events", []):
            self.assertNotIn("time", event)

    def test_full_performance_presentation_is_optional(self):
        events = self.scores["full_performance"]["work"]["performance"]["events"]
        presentation = next(
            event for event in events if event["event_id"] == "scenario-presentation"
        )
        self.assertEqual("optional", presentation["normative_status"])

    def test_no_stroke_geometry_pressure_or_trajectory_is_fabricated(self):
        for scenario, score in self.scores.items():
            with self.subTest(scenario=scenario):
                serialized = json.dumps(score, ensure_ascii=False).lower()
                self.assertNotIn("stroke_geometry", serialized)
                self.assertNotIn("trajectory_points", serialized)
                self.assertNotIn("pressure_curve", serialized)
                for page in score["work"]["pages"]:
                    for line in page["lines"]:
                        for character in line["characters"]:
                            self.assertIn("stroke_plan", character)
                            self.assertEqual("complete", character["stroke_plan"]["plan_status"])
                            self.assertIn("synthetic test", character["stroke_plan"]["authoring"]["rationale"].lower())


if __name__ == "__main__":
    unittest.main()
