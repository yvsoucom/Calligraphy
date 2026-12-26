# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Integrity and open-world registration tests for Kaishu Layer 2 taxonomies."""
import copy
import unittest

from layer2_notation.notation_system.validation.kaishu_taxonomy import (
    COMPONENT_PATH,
    SCHEMA_PATH,
    STROKE_PATH,
    load_json,
    validate_all,
    validate_character_record,
    validate_component_registry,
    validate_stroke_registry,
)


class KaishuTaxonomyValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.strokes = load_json(STROKE_PATH)
        cls.components = load_json(COMPONENT_PATH)
        cls.schema = load_json(SCHEMA_PATH)
        cls.stroke_ids = {item["id"] for item in cls.strokes["concepts"]}
        cls.component_ids = {item["id"] for item in cls.components["components"]}

    def test_current_catalogues_and_poem_references_are_consistent(self):
        report = validate_all()
        self.assertTrue(report["ok"], report["errors"])
        self.assertEqual(report["stroke_count"], 32)
        self.assertEqual(report["component_count"], len(self.components["components"]))
        self.assertIsNone(report["character_count"])
        self.assertEqual(report["legacy_dataset_status"], "not_present")

    def test_duplicate_stroke_ids_are_rejected(self):
        registry = copy.deepcopy(self.strokes)
        registry["concepts"].append(copy.deepcopy(registry["stroke_types"][0]))
        self.assertTrue(any("duplicate" in error for error in validate_stroke_registry(registry)))

    def test_duplicate_component_ids_are_rejected(self):
        registry = copy.deepcopy(self.components)
        registry["components"].append(copy.deepcopy(registry["components"][0]))
        self.assertTrue(any("duplicate" in error for error in validate_component_registry(registry)))

    def test_unresolved_component_reference_is_rejected(self):
        registry = copy.deepcopy(self.components)
        registry["components"][0]["aliases"] = ["test"]
        registry["components"][0]["id"] = "KAI.COMP.TEST"
        # A unique ID is structurally valid; a character using a missing ID is not.
        record = self.new_character("测")
        record["elements"] = [{
            "element_type": "component", "ref_id": "KAI.COMP.DOES_NOT_EXIST",
            "sequence_index": 1, "evidence_status": "provisional",
        }]
        errors = validate_character_record(
            record, self.schema, self.component_ids, self.stroke_ids
        )
        self.assertTrue(any("unresolved component" in error for error in errors))

    def new_character(self, glyph):
        return {
            "record_id": "TEST.NEW_GLYPH",
            "glyph": glyph,
            "script": "kaishu",
            "analysis_type": "unknown",
            "decomposition_status": "new_registration",
            "elements": [{
                "element_type": "unresolved_element", "ref_id": None,
                "sequence_index": 1, "evidence_status": "unknown",
                "context_note": "Registered for later source-based analysis.",
            }],
            "stroke_order": [],
            "stroke_order_status": "unknown",
            "evidence": [{"kind": "unknown", "source": "unreviewed new-character registration"}],
        }

    def test_unseen_characters_can_be_registered_without_inventing_order(self):
        # 龘 is not required to exist in the current 67-component candidate inventory.
        for glyph in ("龘", "𠮷"):
            record = self.new_character(glyph)
            record["record_id"] = "TEST.NEW." + str(ord(glyph))
            self.assertEqual(
                validate_character_record(record, self.schema, self.component_ids, self.stroke_ids),
                [],
            )
            self.assertEqual(record["stroke_order"], [])
            self.assertEqual(record["stroke_order_status"], "unknown")

    def test_verified_order_requires_verified_stroke_events(self):
        record = self.new_character("测")
        record["stroke_order_status"] = "verified"
        record["stroke_order"] = [{
            "sequence_index": 1,
            "stroke_type_ref": "cwsr.work.stroke.type.kaishu.dian",
            "evidence_status": "unknown",
        }]
        errors = validate_character_record(
            record, self.schema, self.component_ids, self.stroke_ids
        )
        self.assertTrue(any("fully verified" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
