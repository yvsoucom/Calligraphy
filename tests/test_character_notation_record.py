# Copyright (c) 2025-2026 Lican Huang.
# Licensed under the MIT License.

import json
import unittest
from pathlib import Path

import jsonschema

from layer2_notation.notation_system.validation.character_record import (
    validate_character_record,
    validate_score_character,
)


def make_record():
    return {
        "schema_id": "cwsr.character_notation_record",
        "schema_version": "1.1.0",
        "record_id": "TEST_INTERLEAVED",
        "identity": {"glyph": "測", "script": "kaishu"},
        "structure": {
            "analysis_type": "structural_analysis",
            "decomposition_status": "provisional",
            "components": [
                {
                    "component_id": "A",
                    "parent_component_id": None,
                    "symbol": "左部",
                    "relation": "left",
                    "stroke_event_ids": ["s1", "s3"],
                    "internal_order": ["s1", "s3"],
                    "evidence_status": "provisional",
                    "source_refs": [],
                },
                {
                    "component_id": "B",
                    "parent_component_id": None,
                    "symbol": "右部",
                    "relation": "right",
                    "stroke_event_ids": ["s2"],
                    "internal_order": ["s2"],
                    "evidence_status": "provisional",
                    "source_refs": [],
                },
            ],
            "unassigned_stroke_event_ids": [],
        },
        "stroke_sequence": {
            "authority": "whole_character_global_sequence",
            "status": "provisional",
            "events": [
                {"event_id": "s1", "sequence_index": 1, "stroke_family": "heng", "evidence_status": "provisional"},
                {"event_id": "s2", "sequence_index": 2, "stroke_family": "shu", "evidence_status": "provisional"},
                {"event_id": "s3", "sequence_index": 3, "stroke_family": "pie", "evidence_status": "provisional"},
            ],
        },
        "evidence": [],
    }


class CharacterRecordValidationTests(unittest.TestCase):
    def test_accepts_interleaved_component_events(self):
        self.assertEqual(validate_character_record(make_record()), [])


    def test_existing_jingyesi_score_character_sequences(self):
        score_path = (
            Path(__file__).parents[1]
            / "layer2_notation/notation_instance/instances/"
              "libai_jingyesi_kaishu_symbolic_score_v0.8.0_candidate.json"
        )
        score = json.loads(score_path.read_text(encoding="utf-8"))
        characters = [
            character
            for system in score["systems"]
            for character in system["characters"]
        ]
        self.assertEqual(len(characters), 20)
        for character in characters:
            with self.subTest(glyph=character["glyph"], index=character.get("global_character_index")):
                self.assertEqual(validate_score_character(character), [])

        decomposed = [
            character for character in characters
            if (character.get("structure") or {}).get("component_event_membership")
        ]
        self.assertEqual({character["glyph"] for character in decomposed}, {"疑", "霜", "望"})
        self.assertEqual(len(decomposed), 3)

    def test_record_matches_json_schema(self):
        schema_path = (
            Path(__file__).parents[1]
            / "layer2_notation/notation_system/schemas/cwsr-character-notation-record.schema.json"
        )
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        jsonschema.validate(make_record(), schema)

    def test_rejects_component_order_conflicting_with_global_order(self):
        record = make_record()
        record["structure"]["components"][0]["internal_order"] = ["s3", "s1"]
        errors = validate_character_record(record)
        self.assertTrue(any("conflicts with the global" in error for error in errors))

    def test_rejects_unassigned_global_event(self):
        record = make_record()
        record["structure"]["components"][0]["stroke_event_ids"].remove("s3")
        record["structure"]["components"][0]["internal_order"].remove("s3")
        errors = validate_character_record(record)
        self.assertTrue(any("must be assigned" in error for error in errors))

    def test_rejects_duplicate_component_assignment(self):
        record = make_record()
        record["structure"]["components"][1]["stroke_event_ids"].append("s1")
        record["structure"]["components"][1]["internal_order"].append("s1")
        errors = validate_character_record(record)
        self.assertTrue(any("duplicate assignments" in error for error in errors))

    def test_rejects_nonconsecutive_global_indexes(self):
        record = make_record()
        record["stroke_sequence"]["events"][1]["sequence_index"] = 4
        errors = validate_character_record(record)
        self.assertTrue(any("consecutive" in error for error in errors))

    def test_rejects_missing_parent_and_hierarchy_cycle(self):
        record = make_record()
        record["structure"]["components"][0]["parent_component_id"] = "MISSING"
        errors = validate_character_record(record)
        self.assertTrue(any("missing parent" in error for error in errors))

        record = make_record()
        record["structure"]["components"][0]["parent_component_id"] = "B"
        record["structure"]["components"][1]["parent_component_id"] = "A"
        errors = validate_character_record(record)
        self.assertTrue(any("cycle" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
