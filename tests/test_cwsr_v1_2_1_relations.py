"""CWSR v1.2.1 explicit spatial and temporal relation validation tests."""
from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from layer2_notation.notation_system.validation.score_semantic_validator import validate_score
from layer1_intelligence.notation_authoring.general_cwsr_composer import AuthoringRequest, compose_score

ROOT = Path(__file__).resolve().parents[1]

def synthetic_stroke_plans(text: str) -> dict[str, dict]:
    from layer2_notation.notation_system.validation.taxonomy_loader import load_all_domain_taxonomies
    concepts = load_all_domain_taxonomies()["WORK"]["concepts"]
    stroke_type = next(item["id"] for item in concepts if "stroke" in item.get("scope", []))
    return {
        glyph: {
            "plan_status": "complete",
            "authoring": {"origin": "human_authored", "author": "synthetic relation test"},
            "strokes": [{
                "stroke_id": "template-stroke", "stroke_index": 1,
                "stroke_type_concept_id": stroke_type, "rhythm": {}, "performance": {},
            }],
        }
        for glyph in dict.fromkeys(ch for ch in text if not ch.isspace())
    }

SCHEMA = ROOT / "layer2_notation" / "notation_system" / "schemas" / "cwsr-score-v1.2.1.schema.json"
FIXTURE = (
    ROOT / "layer2_notation" / "notation_instance" / "instances"
    / "libai_jingyesi_v1.2.1_scenarios" / "01_quiet_studio.json"
)


class TestCWSRRelationsV121(unittest.TestCase):
    def setUp(self):
        self.score = json.loads(FIXTURE.read_text(encoding="utf-8"))
        self.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_v121_fixture_matches_schema_and_semantics(self):
        Draft202012Validator(self.schema).validate(self.score)
        self.assertEqual(validate_score(self.score, allow_proposed=True), [])

    def test_explicit_character_spacing_relation_is_valid(self):
        score = copy.deepcopy(self.score)
        line = score["work"]["pages"][0]["lines"][0]
        chars = line["characters"]
        line["work_relations"] = [{
            "relation_id": "spacing-char-1-2",
            "from_id": chars[0]["character_id"],
            "to_id": chars[1]["character_id"],
            "concept_id": "cwsr.work.line.relation.spacing",
            "value": {
                "classification": "expanded",
                "measurement": None,
                "unit": None,
                "reference_frame": "line-local"
            },
            "epistemic_status": "observed"
        }]
        Draft202012Validator(self.schema).validate(score)
        self.assertEqual(validate_score(score, allow_proposed=True), [])

    def test_explicit_temporal_pause_relation_is_valid(self):
        score = copy.deepcopy(self.score)
        line = score["work"]["pages"][0]["lines"][0]
        chars = line["characters"]
        line.setdefault("rhythm", {})["relations"] = [{
            "relation_id": "pause-char-1-2",
            "from_id": chars[0]["character_id"],
            "to_id": chars[1]["character_id"],
            "concept_id": "cwsr.rhythm.line.rhythm.pause_grouping",
            "value": "short_pause",
            "temporal_role": "intended"
        }]
        Draft202012Validator(self.schema).validate(score)
        self.assertEqual(validate_score(score, allow_proposed=True), [])

    def test_relation_endpoints_must_be_siblings_and_ordered(self):
        score = copy.deepcopy(self.score)
        line = score["work"]["pages"][0]["lines"][0]
        chars = line["characters"]
        line["work_relations"] = [{
            "relation_id": "bad-spacing",
            "from_id": chars[1]["character_id"],
            "to_id": chars[0]["character_id"],
            "concept_id": "cwsr.work.line.relation.spacing",
            "value": {"classification": "expanded"},
            "epistemic_status": "observed"
        }]
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("must precede" in error for error in errors))

    def test_numeric_spatial_measurement_requires_unit_and_frame(self):
        score = copy.deepcopy(self.score)
        line = score["work"]["pages"][0]["lines"][0]
        chars = line["characters"]
        line["work_relations"] = [{
            "relation_id": "measured-spacing",
            "from_id": chars[0]["character_id"],
            "to_id": chars[1]["character_id"],
            "concept_id": "cwsr.work.line.relation.spacing",
            "value": {"classification": "measured", "measurement": 12},
            "epistemic_status": "observed"
        }]
        errors = validate_score(score, allow_proposed=True)
        self.assertTrue(any("requires unit and reference_frame" in error for error in errors))

    def test_composer_accepts_only_explicit_relation_input(self):
        relation = {
            "relation_id": "authored-spacing",
            "from_id": "line-1-char-1",
            "to_id": "line-1-char-2",
            "concept_id": "cwsr.work.line.relation.spacing",
            "value": {"classification": "expanded"},
            "epistemic_status": "authored"
        }
        score, _coverage = compose_score(
            AuthoringRequest(text="甲乙", script_profile="kaishu", scenario="quiet_studio", line_work_relations={1: [relation]}, stroke_plans=synthetic_stroke_plans("甲乙")),
            allow_proposed=True,
            knowledge_root=Path("/__cwsr_test_no_knowledge_scan__"),
        )
        self.assertEqual([relation], score["work"]["pages"][0]["lines"][0]["work_relations"])
        self.assertEqual(validate_score(score, allow_proposed=True), [])

