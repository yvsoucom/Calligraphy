"""Structural checks for the forward-only CWSR domain taxonomy draft.

These tests intentionally use only the Python standard library. They do not
load the temporary migration worksheet at runtime and do not provide legacy-ID
resolution.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TAXONOMY_DIR = ROOT / "layer2_notation" / "notation_system" / "taxonomy"
SCHEMA_DIR = ROOT / "layer2_notation" / "notation_system" / "schemas"

DOMAIN_FILES = {
    "WORK": TAXONOMY_DIR / "work_taxonomy.json",
    "RHYTHM": TAXONOMY_DIR / "rhythm_taxonomy.json",
    "PERFORMANCE": TAXONOMY_DIR / "performance_taxonomy.json",
}


class TestCWSRDomainTaxonomies(unittest.TestCase):
    def test_domain_files_have_unique_domain_qualified_concepts(self) -> None:
        for domain, path in DOMAIN_FILES.items():
            with self.subTest(domain=domain):
                data = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(data["taxonomy_system"], "CWSR")
                self.assertEqual(data["domain"], domain)
                self.assertEqual(data["status"], "PROPOSED")
                ids = [item["id"] for item in data["concepts"]]
                self.assertEqual(len(ids), len(set(ids)))
                prefix = f"cwsr.{domain.lower()}."
                self.assertTrue(all(item.startswith(prefix) for item in ids))
                self.assertTrue(all(item["domain"] == domain for item in data["concepts"]))

    def test_concepts_own_optional_symbols_without_aliases(self) -> None:
        for domain, path in DOMAIN_FILES.items():
            with self.subTest(domain=domain):
                data = json.loads(path.read_text(encoding="utf-8"))
                self.assertNotIn("aliases", data)
                for concept in data["concepts"]:
                    self.assertNotIn("aliases", concept)
                    if "symbol" in concept:
                        self.assertIsInstance(concept["symbol"].get("glyph"), str)
                        self.assertTrue(concept["symbol"]["glyph"])

    def test_domain_schema_declares_no_legacy_resolution(self) -> None:
        schema = json.loads(
            (SCHEMA_DIR / "cwsr-domain-taxonomy.schema.json").read_text(encoding="utf-8")
        )
        governance = schema["properties"]["governance"]["properties"]
        self.assertIs(governance["concept_owns_optional_symbol"]["const"], True)
        self.assertIs(governance["standalone_symbol_registry"]["const"], False)
        self.assertIs(governance["legacy_aliases"]["const"], False)
        self.assertIs(governance["runtime_legacy_id_resolution"]["const"], False)

    def test_forward_only_score_schema_rejects_old_id_shape_and_duplicate_events(self) -> None:
        schema = json.loads(
            (SCHEMA_DIR / "cwsr-score-v1.0.0.schema.json").read_text(encoding="utf-8")
        )
        self.assertEqual(schema["properties"]["schema_version"]["const"], "1.0.0")
        self.assertIn("conceptIds", schema["$defs"])
        self.assertNotIn("symbolIds", schema["$defs"])
        self.assertEqual(
            schema["$defs"]["conceptIds"]["items"]["pattern"],
            r"^cwsr\.(work|rhythm|performance)\.[a-z0-9]+(?:[._][a-z0-9]+)*$",
        )
        character = schema["$defs"]["character"]
        self.assertNotIn("stroke_events", character.get("properties", {}))
        self.assertEqual(character["not"], {"required": ["stroke_events"]})
        stroke = schema["$defs"]["stroke"]["properties"]
        self.assertIn("sequence_verification_status", stroke)
        self.assertIn("stroke_subtype_status", stroke)


    def test_stroke_verification_is_aspect_specific(self) -> None:
        schema = json.loads(
            (SCHEMA_DIR / "cwsr-score-v1.0.0.schema.json").read_text(encoding="utf-8")
        )
        stroke = schema["$defs"]["stroke"]["properties"]
        self.assertIn("primary_feature_transcribed", stroke["verification_status"]["enum"])
        self.assertIn("exemplar_realization_status", stroke)


if __name__ == "__main__":
    unittest.main()
