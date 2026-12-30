"""Tests for the fail-closed GF 2001—2001 stroke-type importer."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.knowledge.importers.import_gf2001_2001_stroke_types import (
    ID_PREFIX,
    build_catalogue,
    main,
    validate_source,
)


def sample_source() -> dict:
    entries = []
    for number in range(1, 26):
        entries.append({
            "source_entry_number": f"5.{number}",
            "full_name_zh": f"测试笔形{number}",
            "short_name_zh": None,
            "glyph": None,
            "concept_suffix": None,
            "transcription_status": "NAME_VERIFIED_GLYPH_PENDING",
            "source_locator": {"printed_page": 6, "row": f"5.{number}"},
        })
    return {
        "source_id": "gf2001_2001",
        "standard": "GF 2001—2001",
        "rights_status": "redistribution_permission_not_verified",
        "entries": entries,
    }


class GF2001ImporterTests(unittest.TestCase):
    def test_unverified_and_name_only_rows_are_skipped(self):
        source = sample_source()
        errors = validate_source(source)
        catalogue, skipped = build_catalogue(source)
        self.assertEqual(errors, [])
        self.assertEqual(catalogue["concept_count"], 0)
        self.assertEqual(len(skipped), 25)

    def test_verified_row_requires_glyph_and_semantic_suffix(self):
        source = sample_source()
        row = source["entries"][0]
        row.update(transcription_status="VERIFIED_AGAINST_OFFICIAL_PDF")
        self.assertTrue(any("exact glyph" in error for error in validate_source(source)))
        row["glyph"] = "㇇"
        row["concept_suffix"] = "heng_zhe_pie"
        self.assertTrue(any("redistribution permission" in error for error in validate_source(source)))

    def test_verified_row_is_blocked_until_rights_cleared(self):
        source = sample_source()
        source["entries"][0].update(
            glyph="㇇",
            concept_suffix="heng_zhe_pie",
            transcription_status="VERIFIED_AGAINST_OFFICIAL_PDF",
        )
        errors = validate_source(source)
        self.assertTrue(any("redistribution permission" in error for error in errors))

    def test_canonical_id_uses_semantic_suffix(self):
        source = sample_source()
        source["rights_status"] = "redistribution_permission_cleared"
        source["entries"][0].update(
            glyph="㇇",
            concept_suffix="heng_zhe_pie",
            transcription_status="VERIFIED_AGAINST_OFFICIAL_PDF",
        )
        catalogue, _ = build_catalogue(source)
        self.assertEqual(catalogue["concepts"][0]["id"], ID_PREFIX + "heng_zhe_pie")
        self.assertEqual(catalogue["concepts"][0]["source_entry_number"], "5.1")

    def test_existing_output_is_not_overwritten_without_flag(self):
        source = sample_source()
        source["rights_status"] = "redistribution_permission_cleared"
        source["entries"][0].update(
            glyph="㇇",
            concept_suffix="heng_zhe_pie",
            transcription_status="VERIFIED_AGAINST_OFFICIAL_PDF",
        )
        with tempfile.TemporaryDirectory() as temp:
            source_path = Path(temp) / "source.json"
            output_path = Path(temp) / "catalogue.json"
            source_path.write_text(json.dumps(source, ensure_ascii=False), encoding="utf-8")
            output_path.write_text("KEEP", encoding="utf-8")
            result = main(["--source", str(source_path), "--output", str(output_path), "--write"])
            self.assertEqual(result, 2)
            self.assertEqual(output_path.read_text(encoding="utf-8"), "KEEP")

    def test_overwrite_requires_write(self):
        with tempfile.TemporaryDirectory() as temp:
            result = main(["--source", str(Path(temp) / "missing.json"), "--overwrite"])
            self.assertEqual(result, 2)


if __name__ == "__main__":
    unittest.main()
