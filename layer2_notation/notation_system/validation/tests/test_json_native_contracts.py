"""Conformance checks for the JSON-native Layer-2 character/component contracts."""
from __future__ import annotations
import json
from pathlib import Path
import unittest
from jsonschema import Draft202012Validator, validate
from referencing import Registry, Resource
from layer2_notation.notation_system.validation.taxonomy_loader import (
    build_portable_concept_reference, load_all_domain_taxonomies, load_domain_taxonomy,
)

ROOT = Path(__file__).resolve().parents[4]
SCHEMA_DIR = ROOT / "layer2_notation" / "notation_system" / "schemas"

class JsonNativeContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = {
            path.name: json.loads(path.read_text(encoding="utf-8"))
            for path in SCHEMA_DIR.rglob("cwsr-*.schema.json")
            if path.name not in {"cwsr-score-v1.2.1.schema.json", "cwsr-domain-taxonomy.schema.json", "cwsr-character-notation-record.schema.json"}
        }
        cls.registry = Registry().with_resources([
            (schema["$id"], Resource.from_contents(schema))
            for schema in cls.schemas.values() if isinstance(schema.get("$id"), str)
        ])

    def test_new_schemas_are_valid_draft_2020_12_schemas(self):
        self.assertGreaterEqual(len(self.schemas), 4)
        for name, schema in self.schemas.items():
            with self.subTest(schema=name):
                Draft202012Validator.check_schema(schema)

    def test_character_record_contains_form_classification_and_optional_decomposition(self):
        instance = {
            "schema_id": "cwsr.character", "schema_version": "1.2.0", "record_id": "char:example-001",
            "identity": {"glyph": "𠮷", "unicode_codepoints": ["20BB7"], "identity_kind": "encoded_character"},
            "entity_semantics": {
                "entity_id": "char:example-001", "entity_type": "CJK_GRAPHEMIC_CHARACTER",
                "identity_definition": {"en": "The encoded character identity designated by its Unicode code point; readings and glyph forms are separate.", "zh": "由 Unicode 码位标识的编码字符身份；读音和具体字形分别建模。"},
                "ontology": {
                    "kind": "individual", "subject_area": {"en": "CJK graphemic character entity"},
                    "scope": ["character"], "attributes": [], "constraints": [], "relations": []
                },
                "names": [{"value": "𠮷", "representation_kind": "glyph_form", "language": "und"}],
                "status": "SOURCE_SUPPORTED",
                "evidence": [{"source_ref": "unihan:U+20BB7", "evidence_role": "unicode_encoded_character_identity"}]
            }, 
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
        Draft202012Validator(self.schemas["cwsr-character.schema.json"], registry=self.registry).validate(instance)

    def test_independent_form_can_be_classified_without_decomposition(self):
        instance = {"schema_id": "cwsr.character", "schema_version": "1.2.0", "record_id": "char:water",
            "identity": {"glyph": "水"}, "entity_semantics": {
                "entity_id": "char:water", "entity_type": "CJK_GRAPHEMIC_CHARACTER",
                "identity_definition": {"en": "The encoded character identity designated by its Unicode code point; readings and glyph forms are separate.", "zh": "由 Unicode 码位标识的编码字符身份；读音和具体字形分别建模。"},
                "ontology": {
                    "kind": "individual", "subject_area": {"en": "CJK graphemic character entity"},
                    "scope": ["character"], "attributes": [], "constraints": [], "relations": []
                },
                "names": [{"value": "水", "representation_kind": "glyph_form", "language": "und"}],
                "status": "SOURCE_SUPPORTED",
                "evidence": [{"source_ref": "unihan:U+6C34", "evidence_role": "unicode_encoded_character_identity"}]
            }, "forms": [{
                "form_id": "form:water:regular", "glyph": "水", "form_kind": "standard_form", "status": "reviewed",
                "structure_classification": {"value": "independent", "basis": "declared_glyph_structure", "status": "reviewed"}}],
            "epistemic_status": "reviewed"}
        Draft202012Validator(self.schemas["cwsr-character.schema.json"], registry=self.registry).validate(instance)

    def test_component_entity_contains_its_own_forms(self):
        entity = {"schema_id": "cwsr.component_entity", "schema_version": "1.1.0",
            "component_entity_id": "source-a:component-001", "canonical_label": "木", "component_type": "component",
            "identity_status": "candidate",
            "entity_semantics": {
                "entity_id": "source-a:component-001", "entity_type": "CJK_COMPONENT_ENTITY",
                "identity_definition": {"en": "A source-scoped component entity represented by this fixture; component identity is distinct from a glyph occurrence.", "zh": "此测试夹具表示的来源范围部件实体；部件身份与字形出现实例不同。"},
                "names": [{"value": "木", "representation_kind": "glyph_form", "language": "und"}],
                "ontology": {"kind": "individual", "subject_area": {"en": "CJK component entity"}, "scope": ["component"], "attributes": [], "constraints": [], "relations": []},
                "status": "PROVISIONAL",
                "evidence": [{"source_ref": "fixture:component", "evidence_role": "synthetic_test_fixture"}]
            },
            "forms": [{"form_id": "source-a:form-001", "glyph": "木",
                "script_profile": "CJK", "form_kind": "registry_form", "form_status": "candidate"}]}
        Draft202012Validator(self.schemas["cwsr-component-entity.schema.json"], registry=self.registry).validate(entity)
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
            "entity_semantics": {
                "entity_id": "char:test", "entity_type": "CJK_GRAPHEMIC_CHARACTER",
                "identity_definition": {"en": "A test fixture character identity; glyph forms and readings are modeled separately.", "zh": "测试夹具中的字符身份；字形形式与读音分别建模。"},
                "ontology": {
                    "kind": "individual", "subject_area": {"en": "CJK graphemic character entity"},
                    "scope": ["character"], "attributes": [], "constraints": [], "relations": []
                },
                "names": [{"value": "測", "representation_kind": "glyph_form", "language": "und"}],
                "status": "PROVISIONAL",
                "evidence": [{"source_ref": "fixture:character-test", "evidence_role": "synthetic_test_fixture"}]
            },
            "forms": [{"form_id": "form:test", "glyph": "測", "form_kind": "standard_form", "status": "candidate",
                       "decompositions": [valid]}],
            "epistemic_status": "candidate"
        }
        Draft202012Validator(schema, registry=self.registry).validate(instance)
        invalid = json.loads(json.dumps(instance))
        invalid["forms"][0]["decompositions"][0]["tree"]["children"].pop()
        with self.assertRaises(Exception):
            Draft202012Validator(schema, registry=self.registry).validate(invalid)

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

    def test_shared_scope_contract_is_complete_and_portable(self):
        core = self.schemas["cwsr-semantic-core.schema.json"]
        scope_schema = self.schemas["cwsr-shared-structural-scopes.schema.json"]
        scope_data = json.loads((ROOT / "layer2_notation" / "notation_system" / "taxonomy" / "shared" / "scopes.json").read_text(encoding="utf-8"))
        registry = Registry().with_resources([
            (core["$id"], Resource.from_contents(core)),
            (scope_schema["$id"], Resource.from_contents(scope_schema)),
        ])
        validator = Draft202012Validator(scope_schema, registry=registry)
        self.assertEqual(list(validator.iter_errors(scope_data)), [])
        scopes = {item["id"]: item for item in scope_data["scope_axis"]}
        self.assertEqual(set(scopes), {"stroke", "character", "line", "page", "whole_work"})
        self.assertEqual(scopes["stroke"]["parent_scope"], "character")
        self.assertEqual(scopes["character"]["parent_scope"], "line")
        self.assertEqual(scopes["line"]["parent_scope"], "page")
        self.assertEqual(scopes["page"]["parent_scope"], "whole_work")
        self.assertNotIn("parent_scope", scopes["whole_work"])

    def test_all_248_taxonomy_concepts_have_explicit_semantic_contract(self):
        domains = load_all_domain_taxonomies()
        self.assertEqual({name: len(data["concepts"]) for name, data in domains.items()},
                         {"WORK": 179, "RHYTHM": 37, "PERFORMANCE": 32})
        for domain, data in domains.items():
            for concept in data["concepts"]:
                with self.subTest(concept=concept["id"]):
                    self.assertTrue(concept["semantic_definition"])
                    self.assertIn(concept["ontology"]["kind"], {
                        "class", "relation", "attribute", "process", "event", "role",
                        "artifact", "method", "model", "other", "unresolved"})
                    self.assertEqual(set(concept["ontology"]["scope"]), set(concept["scope"]))
                    self.assertTrue(concept["semantic_review"]["review_required"])

    def test_domain_taxonomy_schema_resolves_shared_semantic_refs(self):
        schema = json.loads((SCHEMA_DIR / "taxonomy" / "shared" / "cwsr-domain-taxonomy.schema.json").read_text(encoding="utf-8"))
        resources = []
        for path in SCHEMA_DIR.rglob("*.schema.json"):
            document = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(document.get("$id"), str):
                resources.append((document["$id"], Resource.from_contents(document)))
        registry = Registry().with_resources(resources)
        validator = Draft202012Validator(schema, registry=registry)
        for domain in ("WORK", "RHYTHM", "PERFORMANCE"):
            with self.subTest(domain=domain):
                payload = load_domain_taxonomy(domain)
                errors = list(validator.iter_errors(payload))
                self.assertEqual(errors, [], "\\n".join(
                    f"{list(error.absolute_path)}: {error.message}" for error in errors[:20]
                ))

    def test_portable_concept_reference_contains_definition_and_ontology(self):
        domains = load_all_domain_taxonomies()
        concept = domains["WORK"]["concepts"][0]
        ref = build_portable_concept_reference("WORK", concept, domains["WORK"]["taxonomy_version"])
        self.assertEqual(ref["concept_id"], concept["id"])
        self.assertEqual(ref["semantic_definition"], concept["semantic_definition"])
        self.assertEqual(ref["ontology"], concept["ontology"])
        core = self.schemas["cwsr-semantic-core.schema.json"]
        schema = {"$ref": core["$id"] + "#/$defs/conceptReference"}
        registry = Registry().with_resource(core["$id"], Resource.from_contents(core))
        self.assertEqual(list(Draft202012Validator(schema, registry=registry).iter_errors(ref)), [])

if __name__ == "__main__":
    unittest.main()
