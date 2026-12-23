"""Regression tests for archived CWSR 0.3.0-draft performance fixtures."""

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "layer2_notation/notation_system/schemas/legacy/cwsr-performance-example-0.3.0.schema.json"
EXAMPLES_DIR = ROOT / "layer2_notation/notation_instance/legacy/performance_scenarios_v0.3.0_draft"
EXAMPLE_PATHS = (
    EXAMPLES_DIR / "01_quiet_studio.json",
    EXAMPLES_DIR / "02_large_format_live.json",
    EXAMPLES_DIR / "03_contextual_presentation.json",
)


def load_json(path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def assert_unique_ids(testcase, values, label):
    ids = [value for value in values if value is not None]
    testcase.assertEqual(len(ids), len(set(ids)), f"{label} IDs must be unique")


def temporal_basis_errors(performance):
    basis = performance["time_model"]["basis"]
    errors = []
    for event in performance["events"]:
        temporal = event["temporal"]
        if basis == "sequence_only" and any(key in temporal for key in (
            "duration", "elapsed_start", "elapsed_end",
            "absolute_start", "absolute_end", "media_start", "media_end"
        )):
            errors.append(f"{event['event_id']}: clock/duration value in sequence_only model")
        elif basis == "elapsed":
            if "duration" in temporal and temporal["duration"]["unit"] != performance["time_model"]["unit"]:
                errors.append(f"{event['event_id']}: duration unit differs from elapsed time_model")
            if any(key in temporal for key in ("absolute_start", "absolute_end", "media_start", "media_end")):
                errors.append(f"{event['event_id']}: mixed clock domains in elapsed model")
        elif basis == "absolute" and any(key in temporal for key in (
            "elapsed_start", "elapsed_end", "media_start", "media_end"
        )):
            errors.append(f"{event['event_id']}: mixed clock domains in absolute model")
        elif basis == "media_synchronized" and any(key in temporal for key in (
            "elapsed_start", "elapsed_end", "absolute_start", "absolute_end"
        )):
            errors.append(f"{event['event_id']}: mixed clock domains in media model")
    return errors


class CWSRPerformanceScenarioSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = load_json(SCHEMA_PATH)
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def test_all_three_examples_conform_to_json_schema(self):
        for path in EXAMPLE_PATHS:
            with self.subTest(example=path.name):
                instance = load_json(path)
                errors = sorted(
                    self.validator.iter_errors(instance),
                    key=lambda error: list(error.absolute_path),
                )
                self.assertEqual(
                    errors,
                    [],
                    msg="; ".join(
                        f"{list(error.absolute_path)}: {error.message}"
                        for error in errors
                    ),
                )

    def test_entity_ids_are_unique_within_each_typed_collection(self):
        for path in EXAMPLE_PATHS:
            with self.subTest(example=path.name):
                domains = load_json(path)["notation_domains"]
                work = domains["work"]
                pages = work["structure"]["pages"]
                lines = [line for page in pages for line in page["lines"]]
                characters = [character for line in lines for character in line["characters"]]
                performance = domains["performance"]
                rhythm = domains["rhythm"]
                assert_unique_ids(self, [work["work_id"]], "work")
                assert_unique_ids(self, [page["page_id"] for page in pages], "page")
                assert_unique_ids(self, [line["line_id"] for line in lines], "line")
                assert_unique_ids(self, [character["character_id"] for character in characters], "character")
                assert_unique_ids(self, [actor["actor_id"] for actor in performance["participants"]], "actor")
                assert_unique_ids(self, [event["event_id"] for event in performance["events"]], "event")
                assert_unique_ids(
                    self,
                    [item["rhythm_id"] for key in ("work_rhythm", "performance_rhythm") for item in rhythm[key]],
                    "rhythm",
                )
                assert_unique_ids(self, [phase["phase_id"] for phase in performance.get("phases", [])], "phase")

    def test_event_and_relation_references_resolve_by_target_type(self):
        for path in EXAMPLE_PATHS:
            with self.subTest(example=path.name):
                domains = load_json(path)["notation_domains"]
                performance = domains["performance"]
                events = performance["events"]
                event_ids = {event["event_id"] for event in events}
                actor_ids = {participant["actor_id"] for participant in performance["participants"]}
                rhythm_ids = {
                    record["rhythm_id"]
                    for key in ("work_rhythm", "performance_rhythm")
                    for record in domains["rhythm"][key]
                }
                phase_ids = {phase["phase_id"] for phase in performance.get("phases", [])}
                work_ids = {domains["work"]["work_id"]}
                context_ids = set()
                practice_context = performance.get("context", {}).get("practice_context")
                if practice_context:
                    context_ids.add(practice_context["context_id"])
                page_ids, line_ids, character_ids = set(), set(), set()
                for page in domains["work"]["structure"]["pages"]:
                    page_ids.add(page["page_id"])
                    for line in page["lines"]:
                        line_ids.add(line["line_id"])
                        character_ids.update(character["character_id"] for character in line["characters"])

                for event in events:
                    if "actor_ref" in event:
                        self.assertIn(event["actor_ref"], actor_ids)
                    if "context_ref" in event:
                        self.assertIn(event["context_ref"], context_ids)
                    for rhythm_ref in event.get("rhythm_refs", []):
                        self.assertIn(rhythm_ref, rhythm_ids)
                    for phase_ref in event.get("phase_refs", []):
                        self.assertIn(phase_ref, phase_ids)
                    for association in event.get("score_associations", []):
                        allowed = {
                            "work": work_ids,
                            "page": page_ids,
                            "line": line_ids,
                            "character_occurrence": character_ids,
                            "inter_element": character_ids | line_ids,
                            "stroke": set(),
                        }[association["association_type"]]
                        for ref in association["refs"]:
                            self.assertIn(ref, allowed)

                for relation in performance["relations"]:
                    self.assertIn(relation["from_event"], event_ids)
                    self.assertIn(relation["to_event"], event_ids)
                    self.assertNotEqual(relation["from_event"], relation["to_event"])

                for rhythm_record in domains["rhythm"]["work_rhythm"] + domains["rhythm"]["performance_rhythm"]:
                    for event_ref in rhythm_record.get("between_events", []):
                        self.assertIn(event_ref, event_ids)
                    for score_ref in rhythm_record.get("applies_to", []):
                        self.assertIn(score_ref, work_ids | page_ids | line_ids | character_ids)

    def test_temporal_values_match_declared_time_basis(self):
        for path in EXAMPLE_PATHS:
            with self.subTest(example=path.name):
                performance = load_json(path)["notation_domains"]["performance"]
                self.assertEqual(temporal_basis_errors(performance), [])

    def test_schema_supports_all_four_declared_time_bases(self):
        base = load_json(EXAMPLE_PATHS[0])
        performance = base["notation_domains"]["performance"]
        event = performance["events"][0]
        cases = (
            ({"basis": "sequence_only"}, {}),
            ({"basis": "elapsed", "unit": "second", "origin": "session-start"}, {"elapsed_start": 0.0}),
            ({"basis": "absolute", "timestamp_standard": "RFC3339", "timezone_policy": "explicit_offset"},
             {"absolute_start": "2026-01-01T10:00:00+08:00"}),
            ({"basis": "media_synchronized", "media_ref": "recording-1", "timeline_unit": "millisecond"},
             {"media_start": 0.0}),
        )
        for model, clock_values in cases:
            candidate = copy.deepcopy(base)
            candidate_performance = candidate["notation_domains"]["performance"]
            candidate_performance["time_model"] = model
            candidate_performance["events"][0]["temporal"].update(clock_values)
            with self.subTest(basis=model["basis"]):
                self.assertEqual(list(self.validator.iter_errors(candidate)), [])

    def test_synthetic_examples_do_not_claim_observed_history(self):
        for path in EXAMPLE_PATHS:
            with self.subTest(example=path.name):
                instance = load_json(path)
                self.assertEqual(instance["record_status"], "synthetic_design_example")
                records = (
                    instance["notation_domains"]["performance"]["events"]
                    + instance["notation_domains"]["rhythm"]["work_rhythm"]
                    + instance["notation_domains"]["rhythm"]["performance_rhythm"]
                    + instance["notation_domains"]["performance"].get("phases", [])
                )
                for record in records:
                    self.assertEqual(record["epistemic_status"], "synthetic_fixture")
                    self.assertTrue(all(
                        item["source_type"] == "synthetic_fixture"
                        for item in record["provenance"]
                    ))

    def test_live_scenario_preserves_concurrency_and_overlapping_phases(self):
        performance = load_json(EXAMPLE_PATHS[1])["notation_domains"]["performance"]
        event_by_id = {event["event_id"]: event for event in performance["events"]}
        self.assertEqual(event_by_id["e5"]["concurrency_group"], "cg-1")
        self.assertEqual(event_by_id["e6"]["concurrency_group"], "cg-1")
        self.assertTrue(any(
            relation["relation_type"] == "overlaps"
            and {relation["from_event"], relation["to_event"]} == {"e5", "e6"}
            for relation in performance["relations"]
        ))
        self.assertEqual(
            set(event_by_id["e5"]["phase_refs"]),
            {"phase-writing", "phase-audience"},
        )
        self.assertEqual(
            set(event_by_id["e6"]["phase_refs"]),
            {"phase-writing", "phase-audience"},
        )

    def test_sequence_only_rejects_elapsed_duration_semantically(self):
        performance = load_json(EXAMPLE_PATHS[0])["notation_domains"]["performance"]
        performance["events"][0]["temporal"]["duration"] = {
            "value": 2,
            "unit": "second",
        }
        self.assertTrue(temporal_basis_errors(performance))


if __name__ == "__main__":
    unittest.main()
