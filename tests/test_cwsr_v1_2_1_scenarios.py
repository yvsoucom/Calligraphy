"""Regression tests for text-file-driven, one-request/one-score CWSR authoring."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import jsonschema

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    load_text_request,
)
from layer1_intelligence.notation_authoring.libai_jingyesi_v1_2_1_scenarios import (
    REQUEST_DIR,
    SCENARIO_REQUESTS,
    compose_text_file,
    write_three_scenarios,
)
from layer2_notation.notation_system.validation.score_semantic_validator import validate_score

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = (
    ROOT / "layer2_notation" / "notation_system" / "schemas"
    / "cwsr-score-v1.2.1.schema.json"
)
EMPTY_KNOWLEDGE = Path("/__cwsr_scenario_request_test_no_knowledge__")
REQUESTS = {
    scenario: filename
    for scenario, filename, _output_filename in SCENARIO_REQUESTS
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
        # The driver loads one .txt request and invokes the general composer once
        # for that request. No score construction occurs in the driver itself.
        for scenario, filename in REQUESTS.items():
            score, report = compose_text_file(
                REQUEST_DIR / filename,
                expected_scenario=scenario,
            )
            request = load_text_request(REQUEST_DIR / filename)
            cls.requests[scenario] = request
            cls.scores[scenario] = score
            cls.reports[scenario] = report

    def test_driver_is_configured_with_exactly_three_text_requests(self):
        self.assertEqual(3, len(SCENARIO_REQUESTS))
        self.assertEqual(set(REQUESTS), {
            "quiet_studio", "rhythm_authored", "full_performance"
        })
        self.assertTrue(all(filename.endswith(".txt") for filename in REQUESTS.values()))

    def test_driver_rejects_non_text_request_files(self):
        with self.assertRaisesRegex(ValueError, r"Only .*\.txt"):
            compose_text_file(
                REQUEST_DIR / "not-a-text-request.json",
                expected_scenario="quiet_studio",
            )

    def test_writer_loops_over_three_text_files_and_writes_one_score_each(self):
        # Avoid repeating the composer work here; setUpClass has already exercised
        # the real one-file/one-composer path for all three requests.
        scores_by_scenario = self.scores.copy()

        def fake_compose_text_file(request_path, *, expected_scenario):
            self.assertEqual(".txt", request_path.suffix)
            return scores_by_scenario[expected_scenario], {}

        with tempfile.TemporaryDirectory() as temporary_directory:
            output_dir = Path(temporary_directory)
            with patch(
                "layer1_intelligence.notation_authoring.libai_jingyesi_v1_2_1_scenarios.compose_text_file",
                side_effect=fake_compose_text_file,
            ) as mocked:
                written = write_three_scenarios(
                    output_dir=output_dir,
                    request_dir=REQUEST_DIR,
                )

            self.assertEqual(3, mocked.call_count)
            self.assertEqual(3, len(written))
            self.assertEqual(3, len(list(output_dir.glob("*.json"))))
            for path in written:
                self.assertTrue(path.is_file())
                score = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual("1.2.1", score["schema_version"])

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
                            self.assertNotIn("stroke_plan", character)


if __name__ == "__main__":
    unittest.main()
