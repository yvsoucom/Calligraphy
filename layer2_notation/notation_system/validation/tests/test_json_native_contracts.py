"""Conformance checks for the JSON-native Layer-2 character/component contracts."""
from __future__ import annotations
import json
from pathlib import Path
import unittest
from jsonschema import Draft202012Validator, validate
from layer2_notation.notation_system.validation.taxonomy_loader import load_all_domain_taxonomies

ROOT = Path(__file__).resolve().parents[4]
SCHEMA_DIR = ROOT / "layer2_notation" / "notation_system" / "schemas"

class JsonNativeContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = {
            path.name: json.loads(path.read_text(encoding="utf-8"))
            for path in SCHEMA_DIR.glob("cwsr-*.schema.json")
            if path.name not in {"cwsr-score-v1.2.1.schema.json", "cwsr-domain-taxonomy.schema.json", "cwsr-character-notation-record.schema.json"}
        }

    def test_new_schemas_are_valid_draft_2020_12_schemas(self):
        self.assertGreaterEqual(len(self.schemas), 4)
        for name, schema in self.schemas.items():
            with self.subTest(schema=name):
                Draft202012Validator.check_schema(schema)

    def test_character_record_contains_form_classification_and_optional_decomposition(self):
        instance = {
            "schema_id": "cwsr.character", "schema_version": "1.2.0", "record_id": "char:example-001",
            "identity": {"glyph": "𠮷", "unicode_codepoints": ["20BB7"], "identity_kind": "encoded_character"},
            "forms": [{
                "form_id": "form:example:kaishu", "glyph": "𠮷", "script_profile": "Japanese kanji",
                "form_kind": "standard_form", "status": "candidate",
                "structure_classification": {"value": "compound", "basis": "declared_glyph_structure", "status": "candidate"},
                "decompositions": [{
                    "analysis_model": "structural_analysis", "method": "source_transcription", "raw_expression": "⿰木吉",
                    "tree": {"node_id": "n1", "sequence": 1, "node_type": "operator", "operator_glyph": "⿰",
                        "children": [
                            {"node_id": "n2", "sequence": 1, "node_type": "component", "glyph": "木"},
                            {"node_id": "n3", "sequence": 2, "node_type": "component", "glyph": "吉"}]},
                    "status": "candidate"}]}],
            "language_profiles": [{"language_tag": "ja", "readings": [{"value": "よし", "reading_type": "kun"}]}],
            "component_refs": [{"component_entity_id": "component:wood", "role": "left"}],
            "notation_record_refs": [{"record_id": "notation:example:1"}], "epistemic_status": "candidate"}
        validate(instance, self.schemas["cwsr-character.schema.json"])

    def test_independent_form_can_be_classified_without_decomposition(self):
        instance = {"schema_id": "cwsr.character", "schema_version": "1.2.0", "record_id": "char:water",
            "identity": {"glyph": "水"}, "forms": [{
                "form_id": "form:water:regular", "glyph": "水", "form_kind": "standard_form", "status": "reviewed",
                "structure_classification": {"value": "independent", "basis": "declared_glyph_structure", "status": "reviewed"}}],
            "epistemic_status": "reviewed"}
        validate(instance, self.schemas["cwsr-character.schema.json"])

    def test_component_entity_contains_its_own_forms(self):
        entity = {"schema_id": "cwsr.component_entity", "schema_version": "1.1.0",
            "component_entity_id": "source-a:component-001", "canonical_label": "木", "component_type": "component",
            "identity_status": "candidate", "forms": [{"form_id": "source-a:form-001", "glyph": "木",
                "script_profile": "CJK", "form_kind": "registry_form", "form_status": "candidate"}]}
        validate(entity, self.schemas["cwsr-component-entity.schema.json"])
        self.assertNotIn("cwsr-character-form.schema.json", self.schemas)
        self.assertNotIn("cwsr-component-form.schema.json", self.schemas)

    def test_decomposition_operator_arity_and_unknown_tokens(self):
        schema = self.schemas["cwsr-character.schema.json"]
        valid = {
            "analysis_model": "structural_analysis", "method": "source_transcription",
            "tree": {"node_id": "n1", "sequence": 1, "node_type": "operator", "operator_glyph": "⿲",
                "children": [
                    {"node_id": "n2", "sequence": 1, "node_type": "component", "glyph": "木"},
                    {"node_id": "n3", "sequence": 2, "node_type": "unknown", "raw_token": "?"},
                    {"node_id": "n4", "sequence": 3, "node_type": "component", "glyph": "目"}]},
            "status": "candidate"
        }
        instance = {
            "schema_id": "cwsr.character", "schema_version": "1.2.0", "record_id": "char:test",
            "identity": {"glyph": "測"},
            "forms": [{"form_id": "form:test", "glyph": "測", "form_kind": "standard_form", "status": "candidate",
                       "decompositions": [valid]}],
            "epistemic_status": "candidate"
        }
        validate(instance, schema)
        invalid = json.loads(json.dumps(instance))
        invalid["forms"][0]["decompositions"][0]["tree"]["children"].pop()
        with self.assertRaises(Exception):
            validate(invalid, schema)

    def test_taxonomy_loader_includes_work_partitions_without_duplicate_ids(self):
        domains = load_all_domain_taxonomies()
        self.assertEqual(set(domains), {"WORK", "RHYTHM", "PERFORMANCE"})
        work = domains["WORK"]["concepts"]; self.assertEqual(len(work), 179)
        ids = [concept["id"] for concept in work]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(any(x.endswith("analysis_model.structural_analysis") for x in ids))
        self.assertFalse(any("decomposition.node." in x for x in ids))

    def test_schema_refs_and_taxonomy_ids_keep_layer_boundaries(self):
        schema = self.schemas["cwsr-character.schema.json"]; decomposition = schema["$defs"]["decomposition"]
        self.assertIn("source_refs", schema["properties"]); self.assertIn("evidence_refs", decomposition["properties"])
        self.assertIn("treeNode", schema["$defs"])
        self.assertEqual(self.schemas["cwsr-component-entity.schema.json"]["properties"]["taxonomy_concept_id"]["pattern"], "^cwsr\\.work\\.")

if __name__ == "__main__":
    unittest.main()
