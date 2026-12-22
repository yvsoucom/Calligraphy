"""CWSR v1.2.1 explicit spatial and temporal relation validation tests."""
from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from layer2_notation.notation_system.validation.score_semantic_validator import validate_score

ROOT = Path(__file__).resolve().parents[1]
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
