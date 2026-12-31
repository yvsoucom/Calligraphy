"""Tests for the GF0014 candidate component-registry importer."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.knowledge.importers.import_gf0014_component_registry import (
    build_registry,
    load_package,
    main,
    validate_package,
)


def sample_package() -> dict:
    entries = []
    duplicate_map = {70: 6, 199: 80, 295: 89, 441: 226}
    for sequence in range(1, 515):
        group = sequence if sequence <= 441 else sequence - 441
        form_type = "unicode" if sequence <= 484 else "ids"
        glyph = f"部件{sequence}" if form_type == "unicode" else f"⿱一丨{sequence}"
        if sequence in duplicate_map:
            glyph = f"部件{duplicate_map[sequence]}"
        entries.append({
            "component_id": f"GF0014.COMP.{sequence:04d}",
            "glyph": glyph,
            "script_profile": "gf0014_modern_common_component",
            "label": f"测试部件{sequence}",
            "role": "group_main_form" if sequence % 2 else "group_variant_form",
            "registry_status": "candidate",
            "source_id": "gf0014_2009",
            "document_key": "gf0014-component-inventory-514-rows",
            "registry_version": "GF0014-2009",
            "metadata": {
                "sequence": sequence,
                "group": group,
                "form_type": form_type,
                "normalized_component_name": f"测试部件{sequence}",
                "short_component_name": f"部件{sequence}",
                "group_main_form": "测试主形",
                "independently_character_forming": False,
                "locator": f"GF0014-2009 §9, sequence/row {sequence}, group {group}",
                "transcription_status": "candidate_unverified_in_repository",
                "review_required": True,
                "transcription_source": "test fixture",
            },
        })
    return {
        "schema_version": "1.0.0",
        "sources": [{
            "source_id": "gf0014_2009",
            "title": "GF 0014—2009 现代常用字部件及部件名称规范",
            "url": "https://example.invalid/gf0014.pdf",
            "rights_status": "unknown",
        }],
        "documents": [{
            "document_key": "gf0014-component-inventory-514-rows",
            "metadata": {
                "expected_rows": 514,
                "expected_groups": 441,
                "cross_reference": {
                    "source_transcriptions_license_status": "not stated; provenance retained"
                },
            },
        }],
        "derived_data_distribution_policy": {
            "project_policy_status": "approved_for_project_layer2_distribution_with_attribution",
            "attribution_required": True,
            "source_document_content_reproduced": False,
            "legal_review_status": "not_assessed",
            "decision_date": "2027-01-01",
        },
        "component_registry_entries": entries,
    }


class GF0014ComponentRegistryImporterTests(unittest.TestCase):
    def test_repository_package_and_committed_registry_match(self):
        root = Path(__file__).resolve().parents[1]
        source_path = root / "layer1_intelligence/knowledge/import_packages/gf0014_component_inventory_514_candidates_v1.json"
        registry_path = root / "layer2_notation/notation_system/taxonomy/character/work/script_catalogues/gf0014/gf0014_component_registry_v1.0.json"
        package = load_package(source_path)
        self.assertEqual(validate_package(package), [])
        generated = build_registry(package)
        committed = json.loads(registry_path.read_text(encoding="utf-8"))
        self.assertEqual(generated, committed)
        self.assertEqual(generated["inventory"]["distinct_glyph_string_count"], 510)

    def test_validates_and_builds_all_514_candidates(self):
        package = sample_package()
        self.assertEqual(validate_package(package), [])
        registry = build_registry(package)
        self.assertEqual(registry["inventory"]["component_count"], 514)
        self.assertEqual(registry["inventory"]["group_count"], 441)
        self.assertEqual(registry["inventory"]["form_counts"], {"unicode": 484, "ids": 30})
        self.assertEqual(registry["inventory"]["distinct_glyph_string_count"], 510)
        self.assertEqual(len(registry["components"]), 514)
        self.assertTrue(all(item["registry_status"] == "candidate" for item in registry["components"]))
        self.assertTrue(all(item["metadata"]["review_required"] for item in registry["components"]))

    def test_repeated_glyphs_remain_separate_records(self):
        registry = build_registry(sample_package())
        by_id = {item["component_id"]: item for item in registry["components"]}
        self.assertNotEqual(by_id["GF0014.COMP.0006"]["component_id"], by_id["GF0014.COMP.0070"]["component_id"])
        self.assertEqual(by_id["GF0014.COMP.0006"]["glyph"], by_id["GF0014.COMP.0070"]["glyph"])
        self.assertEqual(len(registry["inventory"]["duplicate_glyph_strings"]), 4)

    def test_missing_sequence_is_rejected(self):
        package = sample_package()
        package["component_registry_entries"].pop(10)
        self.assertTrue(any("exactly 514" in error for error in validate_package(package)))

    def test_duplicate_sequence_is_rejected(self):
        package = sample_package()
        package["component_registry_entries"][1]["metadata"]["sequence"] = 1
        self.assertTrue(any("duplicate sequence" in error for error in validate_package(package)))

    def test_records_cannot_be_promoted_or_marked_reviewed(self):
        package = sample_package()
        package["component_registry_entries"][0]["registry_status"] = "verified"
        self.assertTrue(any("must remain candidate" in error for error in validate_package(package)))
        package = sample_package()
        package["component_registry_entries"][0]["metadata"]["review_required"] = False
        self.assertTrue(any("must require review" in error for error in validate_package(package)))

    def test_distribution_policy_is_separate_from_source_document_rights(self):
        package = sample_package()
        package["sources"][0]["rights_status"] = "unknown"
        self.assertEqual(validate_package(package), [])
        package["derived_data_distribution_policy"]["project_policy_status"] = "review_required"
        self.assertTrue(any("approved derived_data_distribution_policy" in error for error in validate_package(package)))

    def test_write_requires_policy_and_overwrite_flag(self):
        package = sample_package()
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source.json"
            output = Path(temp) / "registry.json"
            source.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            self.assertEqual(main(["--source", str(source), "--output", str(output), "--write"]), 0)
            self.assertTrue(output.exists())
            self.assertEqual(main(["--source", str(source), "--output", str(output), "--write"]), 2)
            self.assertEqual(main(["--source", str(source), "--output", str(output), "--overwrite"]), 2)


if __name__ == "__main__":
    unittest.main()
