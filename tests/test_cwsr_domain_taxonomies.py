"""Structural checks for manifest-driven, level/domain-partitioned CWSR taxonomies."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import json
import unittest
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from pathlib import Path

from layer2_notation.notation_system.validation.taxonomy_loader import (
    TAXONOMY_ROOT,
    load_all_domain_taxonomies,
    load_taxonomy_manifest,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "layer2_notation" / "notation_system" / "schemas"
LEVEL_DIRS = {
    "stroke": "stroke",
    "character": "character",
    "line": "line",
    "page": "page",
    "whole_work": "whole",
}


class TestCWSRDomainTaxonomies(unittest.TestCase):
    def test_manifest_declares_exactly_three_domains(self):
        manifest = load_taxonomy_manifest()
        self.assertEqual(set(manifest["domains"]), {"WORK", "RHYTHM", "PERFORMANCE"})
        for path in manifest["domains"].values():
            self.assertTrue((TAXONOMY_ROOT / path).is_file())

    def test_all_domain_concepts_load_once_with_canonical_ids(self):
        expected = {"WORK": 179, "RHYTHM": 37, "PERFORMANCE": 32}
        for domain, data in load_all_domain_taxonomies().items():
            with self.subTest(domain=domain):
                ids = [concept["id"] for concept in data["concepts"]]
                self.assertEqual(len(ids), expected[domain])
                self.assertEqual(len(ids), len(set(ids)))
                self.assertTrue(all(cid.startswith(f"cwsr.{domain.lower()}.") for cid in ids))
                self.assertTrue(all(concept["domain"] == domain for concept in data["concepts"]))
                self.assertEqual(data["status"], "PROPOSED")
                self.assertEqual(len(data["scope_axis"]), 5)

    def test_concepts_own_optional_symbols(self):
        for data in load_all_domain_taxonomies().values():
            for concept in data["concepts"]:
                self.assertNotIn("aliases", concept)
                if "symbol" in concept:
                    self.assertTrue(concept["symbol"].get("glyph"))

    def test_five_scripts_are_work_profiles(self):
        manifest = json.loads((TAXONOMY_ROOT / "work" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(
            set(manifest["script_profiles"]["profile_files"]),
            {"kaishu", "xingshu", "caoshu", "lishu", "zhuanshu"},
        )
        for profile in manifest["script_profiles"]["profile_files"].values():
            self.assertTrue((TAXONOMY_ROOT / "work" / profile).is_file())

    def test_all_partitions_follow_five_level_three_domain_layout(self):
        domain_dirs = {"WORK": "work", "RHYTHM": "rhythm", "PERFORMANCE": "performance"}
        for domain, data in load_all_domain_taxonomies().items():
            manifest_path = TAXONOMY_ROOT / load_taxonomy_manifest()["domains"][domain]
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["concept_file_path_base"], "taxonomy_root")
            by_id = {concept["id"]: concept for concept in data["concepts"]}
            seen = set()
            for item in manifest["concept_files"]:
                partition_path = TAXONOMY_ROOT / item["path"]
                self.assertTrue(partition_path.is_file(), partition_path)
                partition = json.loads(partition_path.read_text(encoding="utf-8"))
                for concept in partition["concepts"]:
                    self.assertNotIn(concept["id"], seen)
                    seen.add(concept["id"])
                    if len(concept["scope"]) > 1:
                        expected_prefix = f"shared/{domain_dirs[domain]}/"
                    else:
                        level_dir = LEVEL_DIRS[concept["scope"][0]]
                        expected_prefix = f"{level_dir}/{domain_dirs[domain]}/"
                    self.assertTrue(item["path"].startswith(expected_prefix), (concept["id"], item["path"]))
            self.assertEqual(seen, set(by_id))

    def test_schema_and_forward_only_score_contract(self):
        schema = json.loads(
            (SCHEMA_DIR / "taxonomy" / "shared" / "cwsr-domain-taxonomy.schema.json").read_text(encoding="utf-8")
        )
        governance = schema["properties"]["governance"]["properties"]
        self.assertIs(governance["concept_owns_optional_symbol"]["const"], True)
        self.assertIs(governance["standalone_symbol_registry"]["const"], False)
        self.assertIs(governance["legacy_aliases"]["const"], False)
        self.assertIs(governance["runtime_legacy_id_resolution"]["const"], False)
        score = json.loads((SCHEMA_DIR / "legacy" / "cwsr-score-v1.0.0.schema.json").read_text(encoding="utf-8"))
        self.assertIn("conceptIds", score["$defs"])
        self.assertNotIn("symbolIds", score["$defs"])
        self.assertNotIn("stroke_events", score["$defs"]["character"].get("properties", {}))
        self.assertEqual(score["$defs"]["character"]["not"], {"required": ["stroke_events"]})

    def test_taxonomy_schema_matrix_validates_every_applicable_scope(self):
        domains = load_all_domain_taxonomies()
        taxonomy_schema_dir = SCHEMA_DIR / "taxonomy"
        shared_dir = taxonomy_schema_dir / "shared"
        domain_schema = json.loads(
            (shared_dir / "cwsr-domain-taxonomy.schema.json").read_text(encoding="utf-8")
        )
        concept_schema = json.loads(
            (shared_dir / "cwsr-taxonomy-concept.schema.json").read_text(encoding="utf-8")
        )
        semantic_core = json.loads(
            (SCHEMA_DIR / "shared" / "semantics" / "cwsr-semantic-core.schema.json").read_text(encoding="utf-8")
        )
        registry = Registry().with_resources([
            (domain_schema["$id"], Resource.from_contents(domain_schema)),
            (concept_schema["$id"], Resource.from_contents(concept_schema)),
            (semantic_core["$id"], Resource.from_contents(semantic_core)),
        ])
        domain_validator = Draft202012Validator(domain_schema, registry=registry)
        for domain_data in domains.values():
            domain_validator.validate(domain_data)

        levels = {
            "stroke": "stroke",
            "character": "character",
            "line": "line",
            "page": "page",
            "whole": "whole_work",
        }
        domain_dirs = {"WORK": "work", "RHYTHM": "rhythm", "PERFORMANCE": "performance"}
        for level_dir, scope_value in levels.items():
            for domain_name, domain_data in domains.items():
                with self.subTest(level=level_dir, domain=domain_name):
                    domain_dir = domain_dirs[domain_name]
                    filename = f"cwsr-{level_dir}-{domain_dir}-taxonomy-concept.schema.json"
                    schema_path = taxonomy_schema_dir / level_dir / domain_dir / filename
                    self.assertTrue(schema_path.is_file(), schema_path)
                    schema = json.loads(schema_path.read_text(encoding="utf-8"))
                    Draft202012Validator.check_schema(schema)
                    validator = Draft202012Validator(schema, registry=registry)
                    applicable = [
                        concept for concept in domain_data["concepts"]
                        if scope_value in concept.get("scope", [])
                    ]
                    self.assertGreater(len(applicable), 0)
                    for concept in applicable:
                        validator.validate(concept)
                    inapplicable = [
                        concept for concept in domain_data["concepts"]
                        if scope_value not in concept.get("scope", [])
                    ]
                    if inapplicable:
                        self.assertFalse(validator.is_valid(inapplicable[0]))


if __name__ == "__main__":
    unittest.main()


class DomainTaxonomyLayoutExtensionTests(unittest.TestCase):
    def test_typed_layout_concepts_are_registered(self):
        work = load_all_domain_taxonomies()["WORK"]
        ids = {item["id"] for item in work["concepts"]}
        self.assertIn("cwsr.work.whole_work.feature.writing_mode", ids)
        self.assertIn("cwsr.work.page.feature.page_format", ids)
        self.assertIn("cwsr.work.character.size_mode", ids)
        self.assertIn("cwsr.work.character.component.evidence_status", ids)
