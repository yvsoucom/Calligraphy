import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "layer2_notation/notation_system/schemas/cwsr-performance-example-0.2.0.schema.json"
EXAMPLES_DIR = ROOT / "layer2_notation/notation_instance/performance_scenarios"
EXAMPLE_PATHS = (
    EXAMPLES_DIR / "01_quiet_studio.json",
    EXAMPLES_DIR / "02_large_format_live.json",
    EXAMPLES_DIR / "03_contextual_presentation.json",
)


def load_json(path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


class CWSRPerformanceScenarioSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = load_json(SCHEMA_PATH)
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)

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

    def test_event_and_relation_references_resolve(self):
        for path in EXAMPLE_PATHS:
            with self.subTest(example=path.name):
                instance = load_json(path)
                domains = instance["notation_domains"]
                performance = domains["performance"]
                events = performance["events"]
                event_ids = {event["event_id"] for event in events}
                self.assertEqual(len(event_ids), len(events), "event IDs must be unique")

                actor_ids = {
                    participant["actor_id"]
                    for participant in performance["participants"]
                }
                rhythm_ids = {
                    record["rhythm_id"]
                    for key in ("work_rhythm", "performance_rhythm")
                    for record in domains["rhythm"][key]
                }
                work_ids = {domains["work"]["work_id"]}
                context_ids = set()
                practice_context = performance.get("context", {}).get("practice_context")
                if practice_context:
                    context_ids.add(practice_context["context_id"])
                page_ids = set()
                line_ids = set()
                character_ids = set()
                for page in domains["work"]["structure"]["pages"]:
                    page_ids.add(page["page_id"])
                    for line in page["lines"]:
                        line_ids.add(line["line_id"])
                        character_ids.update(
                            character["character_id"]
                            for character in line["characters"]
                        )

                for event in events:
                    if "actor_ref" in event:
                        self.assertIn(event["actor_ref"], actor_ids)
                    if "context_ref" in event:
                        self.assertIn(event["context_ref"], context_ids)
                    for rhythm_ref in event.get("rhythm_refs", []):
                        self.assertIn(rhythm_ref, rhythm_ids)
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

                for rhythm in domains["rhythm"]["work_rhythm"] + domains["rhythm"]["performance_rhythm"]:
                    for event_ref in rhythm.get("between_events", []):
                        self.assertIn(event_ref, event_ids)
                    for score_ref in rhythm.get("applies_to", []):
                        self.assertIn(score_ref, work_ids | page_ids | line_ids | character_ids)

    def test_synthetic_examples_do_not_claim_observed_history(self):
        for path in EXAMPLE_PATHS:
            with self.subTest(example=path.name):
                instance = load_json(path)
                self.assertEqual(instance["record_status"], "synthetic_design_example")
                records = (
                    instance["notation_domains"]["performance"]["events"]
                    + instance["notation_domains"]["rhythm"]["work_rhythm"]
                    + instance["notation_domains"]["rhythm"]["performance_rhythm"]
                )
                for record in records:
                    self.assertEqual(record["epistemic_status"], "synthetic_fixture")
                    self.assertTrue(
                        all(
                            item["source_type"] == "synthetic_fixture"
                            for item in record["provenance"]
                        )
                    )

    def test_live_scenario_preserves_concurrency_as_explicit_relation(self):
        instance = load_json(EXAMPLE_PATHS[1])
        performance = instance["notation_domains"]["performance"]
        event_by_id = {event["event_id"]: event for event in performance["events"]}
        self.assertEqual(event_by_id["e5"]["concurrency_group"], "cg-1")
        self.assertEqual(event_by_id["e6"]["concurrency_group"], "cg-1")
        self.assertTrue(
            any(
                relation["relation_type"] == "overlaps"
                and {relation["from_event"], relation["to_event"]} == {"e5", "e6"}
                for relation in performance["relations"]
            )
        )


if __name__ == "__main__":
    unittest.main()
