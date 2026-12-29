"""Conformance checks for the JSON-native Layer-2 character/component contracts."""
from __future__ import annotations

import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator, validate

from layer2_notation.notation_system.validation.taxonomy_loader import load_all_domain_taxonomies


ROOT = Path(__file__).resolve().parents[4]
SCHEMA_DIR = ROOT / "layer2_notation" / "notation_system" / "schemas"
MAP_PATH = ROOT / "layer2_notation" / "notation_system" / "ontology" / "sqlite-v6-to-json-contract-map.json"


class JsonNativeContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = {
            path.name: json.loads(path.read_text(encoding="utf-8"))
            for path in SCHEMA_DIR.glob("cwsr-*.schema.json")
            if path.name not in {
                "cwsr-score-v1.2.1.schema.json",
                "cwsr-domain-taxonomy.schema.json",
                "cwsr-character-notation-record.schema.json",
            }
        }

    def test_new_schemas_are_valid_draft_2020_12_schemas(self):
        self.assertGreaterEqual(len(self.schemas), 6)
        for name, schema in self.schemas.items():
            with self.subTest(schema=name):
                Draft202012Validator.check_schema(schema)

    def test_character_record_is_the_entry_point_for_forms_and_related_knowledge(self):
        instance = {
            "schema_id": "cwsr.character_identity",
            "schema_version": "1.1.0",
            "record_id": "char:example-001",
            "identity": {
                "glyph": "𠮷",
                "unicode_codepoints": ["20BB7"],
                "identity_kind": "encoded_character",
            },
            "forms": [
                {
                    "form_id": "form:example:kaishu",
                    "glyph": "𠮷",
                    "script_profile": "Japanese kanji",
                    "form_kind": "standard_form",
                    "status": "candidate",
                }
            ],
            "language_profiles": [
                {"language_tag": "ja", "readings": [{"value": "よし", "reading_type": "kun"}]}
            ],
            "component_refs": [{"component_entity_id": "component:wood", "role": "left"}],
            "decomposition_refs": [{"record_id": "decomp:example:1"}],
            "structure_assessment_refs": [{"record_id": "assessment:example:1"}],
            "notation_record_refs": [{"record_id": "notation:example:1"}],
            "epistemic_status": "candidate",
        }
        validate(instance, self.schemas["cwsr-character-identity.schema.json"])

    def test_component_entity_contains_its_own_forms(self):
        entity = {
            "schema_id": "cwsr.component_entity",
            "schema_version": "1.1.0",
            "component_entity_id": "source-a:component-001",
            "canonical_label": "木",
            "component_type": "component",
            "identity_status": "candidate",
            "forms": [
                {
                    "form_id": "source-a:form-001",
                    "glyph": "木",
                    "script_profile": "CJK",
                    "form_kind": "registry_form",
                    "form_status": "candidate",
                }
            ],
        }
        validate(entity, self.schemas["cwsr-component-entity.schema.json"])
        self.assertNotIn("cwsr-character-form.schema.json", self.schemas)
        self.assertNotIn("cwsr-component-form.schema.json", self.schemas)

    def test_recursive_decomposition_keeps_unknown_and_operator_nodes(self):
        instance = {
            "schema_id": "cwsr.character_decomposition",
            "schema_version": "1.0.0",
            "decomposition_id": "source-a:doc-1:record-1",
            "character_ref": {"record_id": "char:相", "glyph": "相"},
            "script_scope": {"script_profile": "kaishu"},
            "analysis_model": "structural_analysis",
            "method": "source_transcription",
            "raw_expression": "⿰木?",
            "tree": [
                {
                    "node_id": "n1",
                    "sequence": 1,
                    "node_type": "operator",
                    "operator_glyph": "⿰",
                    "children": [
                        {"node_id": "n2", "sequence": 1, "node_type": "component", "glyph": "木"},
                        {"node_id": "n3", "sequence": 2, "node_type": "unknown", "raw_token": "?"},
                    ],
                }
            ],
            "status": "candidate",
        }
        validate(instance, self.schemas["cwsr-character-decomposition.schema.json"])

    def test_taxonomy_loader_includes_new_work_partitions_without_duplicate_ids(self):
        domains = load_all_domain_taxonomies()
        self.assertEqual(set(domains), {"WORK", "RHYTHM", "PERFORMANCE"})
        work = domains["WORK"]["concepts"]
        self.assertEqual(len(work), 182)
        ids = [concept["id"] for concept in work]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(any(x.endswith("analysis_model.structural_analysis") for x in ids))
        self.assertTrue(any(x.endswith("decomposition.node.unknown") for x in ids))

    def test_sqlite_v6_mapping_covers_all_tables_once(self):
        mapping = json.loads(MAP_PATH.read_text(encoding="utf-8"))
        tables = [entry["table"] for entry in mapping["tables"]]
        self.assertEqual(len(tables), 25)
        self.assertEqual(len(tables), len(set(tables)))
        self.assertIn("sources", tables)
        self.assertIn("character_decomposition_parts", tables)
        self.assertIn("trusted_import_decomposition_records", tables)
        self.assertIn("Taxonomies contain reusable semantic concepts, never one concept per character glyph.", mapping["invariants"])

    def test_schema_refs_and_taxonomy_ids_keep_layer_boundaries(self):
        identity = self.schemas["cwsr-character-identity.schema.json"]
        decomposition = self.schemas["cwsr-character-decomposition.schema.json"]
        self.assertIn("source_refs", identity["properties"])
        self.assertIn("evidence_refs", decomposition["properties"])
        self.assertEqual(
            self.schemas["cwsr-component-entity.schema.json"]["properties"]["taxonomy_concept_id"]["pattern"],
            "^cwsr\\.work\\.",
        )


if __name__ == "__main__":
    unittest.main()
