"""Tests for the fail-closed GF 2001—2001 stroke-type importer."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.knowledge.importers.import_gf2001_2001_stroke_types import (
    ID_PREFIX,
    VISUALLY_VERIFIED_STATUS,
    build_catalogue,
    main,
    validate_source,
    validate_kaishu_catalogue,
)


def sample_source() -> dict:
    entries = []
    for number in range(1, 26):
        entries.append({
            "source_entry_number": f"5.{number}",
            "full_name_zh": f"测试笔形{number}",
            "short_name_zh": None,
            "glyph": None,
            "concept_suffix": f"test_stroke_{number}",
            "concept_suffix_status": "PROPOSED_SEMANTIC_ID",
            "transcription_status": VISUALLY_VERIFIED_STATUS,
            "glyph_verification": {"status": "VISUALLY_CHECKED_NOT_DIGITIZED"},
            "source_locator": {"printed_page": 6 if number <= 11 else 7, "row": f"5.{number}"},
        })
    return {
        "source_id": "gf2001_2001",
        "standard": "GF 2001—2001",
        "official_pdf_path": "sources/standard.pdf",
        "official_source_url": "https://example.invalid/standard.pdf",
        "source_document_rights_status": "redistribution_permission_not_verified",
        "derived_data_distribution_policy": {
            "project_policy_status": "approved_for_project_layer2_distribution_with_attribution",
            "attribution_required": True,
            "source_document_content_reproduced": False,
            "legal_review_status": "not_assessed",
        },
        "entries": entries,
    }


def sample_kaishu_catalogue() -> dict:
    return {
        "concepts": [
            {"id": "cwsr.work.stroke.type.kaishu.heng_zhe", "name": {"zh": "横折"}},
            {"id": "cwsr.work.stroke.type.kaishu.heng_pie", "name": {"zh": "横撇"}},
            {"id": "cwsr.work.stroke.type.kaishu.wan_gou", "name": {"zh": "弯钩"}},
        ]
    }


class GF2001ImporterTests(unittest.TestCase):
    def test_visually_verified_rows_are_included_in_dry_run_catalogue(self):
        source = sample_source()
        self.assertEqual(validate_source(source), [])
        catalogue, skipped = build_catalogue(source)
        self.assertEqual(catalogue["concept_count"], 25)
        self.assertEqual(skipped, [])
        self.assertEqual(catalogue["concepts"][0]["id"], ID_PREFIX + "test_stroke_1")
        self.assertIsNone(catalogue["concepts"][0]["symbol"]["glyph"])
        self.assertEqual(
            catalogue["concepts"][0]["symbol"]["status"],
            "SOURCE_VISUALLY_VERIFIED_NOT_DIGITIZED",
        )

    def test_non_verified_rows_are_skipped(self):
        source = sample_source()
        source["entries"][0]["transcription_status"] = "NAME_VERIFIED_GLYPH_PENDING"
        self.assertEqual(validate_source(source), [])
        catalogue, skipped = build_catalogue(source)
        self.assertEqual(catalogue["concept_count"], 24)
        self.assertEqual(skipped, ["5.1"])

    def test_exact_kaishu_name_match_is_candidate_only_and_keeps_distinct_ids(self):
        source = sample_source()
        source["entries"][0]["short_name_zh"] = "横折"
        source["entries"][1]["short_name_zh"] = "横撇"
        source["entries"][2]["short_name_zh"] = "弯钩（俗称）"
        catalogue, _ = build_catalogue(source, sample_kaishu_catalogue())
        relations = catalogue["concepts"][0]["relations"]
        self.assertEqual(len(relations), 1)
        self.assertEqual(relations[0]["type"], "candidate_match")
        self.assertEqual(relations[0]["target_id"], "cwsr.work.stroke.type.kaishu.heng_zhe")
        self.assertEqual(relations[0]["status"], "PENDING_SEMANTIC_REVIEW")
        self.assertNotEqual(catalogue["concepts"][0]["id"], relations[0]["target_id"])
        self.assertEqual(catalogue["kaishu_candidate_match_count"], 3)
        self.assertEqual(len(catalogue["kaishu_unmatched_source_entries"]), 22)

    def test_matching_is_exact_not_fuzzy_or_substring_based(self):
        source = sample_source()
        source["entries"][0]["short_name_zh"] = "横折"
        source["entries"][1]["short_name_zh"] = "横折钩"
        kaishu = {"concepts": [
            {"id": "cwsr.work.stroke.type.kaishu.heng_zhe", "name": {"zh": "横折"}}
        ]}
        catalogue, _ = build_catalogue(source, kaishu)
        self.assertEqual(len(catalogue["concepts"][0]["relations"]), 1)
        self.assertEqual(catalogue["concepts"][1]["relations"], [])

    def test_visual_verification_requires_source_locator_and_no_fake_glyph(self):
        source = sample_source()
        source["entries"][0]["source_locator"]["printed_page"] = None
        source["entries"][1]["glyph"] = "㇇"
        errors = validate_source(source)
        self.assertTrue(any("printed-page/row locator" in error for error in errors))
        self.assertTrue(any("approximate glyph substitution" in error for error in errors))

    def test_suffixes_must_be_unique(self):
        source = sample_source()
        source["entries"][1]["concept_suffix"] = source["entries"][0]["concept_suffix"]
        self.assertTrue(any("duplicate concept_suffix" in e for e in validate_source(source)))

    def test_source_rights_are_separate_and_derived_data_write_is_policy_gated(self):
        source = sample_source()
        catalogue, _ = build_catalogue(source)
        self.assertEqual(catalogue["source_document_rights_status"], "redistribution_permission_not_verified")
        self.assertEqual(catalogue["derived_data_distribution_policy"]["project_policy_status"], "approved_for_project_layer2_distribution_with_attribution")
        with tempfile.TemporaryDirectory() as temp:
            source_path = Path(temp) / "source.json"
            output_path = Path(temp) / "catalogue.json"
            source_path.write_text(json.dumps(source, ensure_ascii=False), encoding="utf-8")
            result = main(["--source", str(source_path), "--output", str(output_path), "--write"])
            self.assertEqual(result, 0)
            self.assertTrue(output_path.exists())
            written = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(written["source_document_rights_status"], "redistribution_permission_not_verified")
            self.assertEqual(written["concept_count"], 25)

    def test_existing_output_is_not_overwritten_without_flag(self):
        source = sample_source()
        with tempfile.TemporaryDirectory() as temp:
            source_path = Path(temp) / "source.json"
            output_path = Path(temp) / "catalogue.json"
            source_path.write_text(json.dumps(source, ensure_ascii=False), encoding="utf-8")
            output_path.write_text("KEEP", encoding="utf-8")
            result = main(["--source", str(source_path), "--output", str(output_path), "--write"])
            self.assertEqual(result, 2)
            self.assertEqual(output_path.read_text(encoding="utf-8"), "KEEP")

    def test_missing_derived_data_policy_blocks_write(self):
        source = sample_source()
        source["derived_data_distribution_policy"]["project_policy_status"] = "review_required"
        with tempfile.TemporaryDirectory() as temp:
            source_path = Path(temp) / "source.json"
            output_path = Path(temp) / "catalogue.json"
            source_path.write_text(json.dumps(source, ensure_ascii=False), encoding="utf-8")
            result = main(["--source", str(source_path), "--output", str(output_path), "--write"])
            self.assertEqual(result, 2)
            self.assertFalse(output_path.exists())

    def test_overwrite_requires_write(self):
        with tempfile.TemporaryDirectory() as temp:
            result = main(["--source", str(Path(temp) / "missing.json"), "--overwrite"])
            self.assertEqual(result, 2)


if __name__ == "__main__":
    unittest.main()
