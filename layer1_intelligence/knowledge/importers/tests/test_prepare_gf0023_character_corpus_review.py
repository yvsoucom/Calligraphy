import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from layer1_intelligence.knowledge.importers import prepare_gf0023_character_corpus_review as review


class GF0023CorpusReviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.corpus = self.root / "corpus"
        (self.corpus / "indexes").mkdir(parents=True)
        (self.corpus / "shards").mkdir()
        self.output = self.root / "review"
        self.pdf_sha = "a" * 64
        self.rows = [
            {
                "glyph": "一", "unicode_codepoint": "U+4E00",
                "stroke_count": 1, "sequence_codes": [1],
                "extraction_method": "pdftotext", "visual_review_required": False,
                "pdf_page": 10, "standard_table_serial": "0001",
                "source_locator": "GF 0023—2020, PDF page 10, UCS 4E00, table serial 0001",
            },
            {
                "glyph": "人", "unicode_codepoint": "U+4EBA",
                "stroke_count": 2, "sequence_codes": [3, 4],
                "extraction_method": "tesseract_ocr", "visual_review_required": True,
                "pdf_page": 11, "standard_table_serial": "0002",
                "source_locator": "GF 0023—2020, PDF page 11, UCS 4EBA, table serial 0002",
            },
        ]
        records = []
        for row in self.rows:
            cp = row["unicode_codepoint"]
            records.append({
                "record_id": f"cwsr.character.{cp}",
                "identity": {"glyph": row["glyph"], "unicode_codepoints": [cp[2:]]},
                "forms": [{
                    "form_id": f"form-{cp}-unicode",
                    "glyph": row["glyph"],
                    "stroke_order_claims": [],
                }],
                "entity_semantics": {"entity_id": f"cwsr.character.{cp}"},
            })
        self.shard_path = self.corpus / "shards" / "characters_0001.json"
        self.shard_path.write_text(
            json.dumps({"records": records}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (self.corpus / "indexes" / "index.json").write_text(
            json.dumps({"entries": [
                {"unicode": row["unicode_codepoint"], "file": "shards/characters_0001.json"}
                for row in self.rows
            ]}),
            encoding="utf-8",
        )
        self.extraction = self.root / "extraction.json"
        self.extraction.write_text(json.dumps({
            "source": {"source_id": review.SOURCE_ID, "pdf_sha256": self.pdf_sha},
            "extraction": {
                "validation_status": "structurally_validated_pending_source_visual_review"
            },
            "records": self.rows,
        }, ensure_ascii=False), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_preview(self):
        with patch.object(review, "EXPECTED", 2):
            return review.prepare_review(self.extraction, self.corpus, self.output)

    def test_builds_review_deltas_without_modifying_canonical_corpus(self):
        before = self.shard_path.read_bytes()
        summary = self.run_preview()
        self.assertEqual(summary["status"], "ready_for_human_review")
        self.assertFalse(summary["canonical_corpus_modified"])
        self.assertEqual(summary["canonical_characters_matched"], 2)
        self.assertEqual(summary["proposed_claims_to_add"], 2)
        self.assertEqual(summary["ocr_records_requiring_visual_review"], 1)
        self.assertEqual(self.shard_path.read_bytes(), before)
        delta_path = self.output / "shard_deltas" / "characters_0001.gf0023-review.json"
        delta = json.loads(delta_path.read_text(encoding="utf-8"))
        self.assertEqual(len(delta["patches"]), 2)
        self.assertEqual(delta["patches"][0]["operation"], "add")
        self.assertEqual(delta["patches"][0]["claim"]["predicate"], "WORK:character_form.stroke_order")
        self.assertTrue(delta["patches"][1]["claim"]["review"]["visual_review_required"])
        manifest = json.loads((self.output / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["apply_status"], "not_applied_review_required")

    def test_identical_existing_claim_is_reported_not_duplicated(self):
        shard = json.loads(self.shard_path.read_text(encoding="utf-8"))
        shard["records"][0]["forms"][0]["stroke_order_claims"].append(
            review.build_claim(self.rows[0], self.pdf_sha)
        )
        self.shard_path.write_text(json.dumps(shard, ensure_ascii=False), encoding="utf-8")
        summary = self.run_preview()
        self.assertEqual(summary["proposed_claims_to_add"], 1)
        self.assertEqual(summary["identical_claims_already_present"], 1)

    def test_glyph_ucs_mismatch_fails_closed(self):
        package = json.loads(self.extraction.read_text(encoding="utf-8"))
        package["records"][0]["glyph"] = "人"
        self.extraction.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
        with patch.object(review, "EXPECTED", 2):
            with self.assertRaisesRegex(ValueError, "Glyph/UCS mismatch"):
                review.prepare_review(self.extraction, self.corpus, self.output)

    def test_missing_canonical_character_fails_closed(self):
        index_path = self.corpus / "indexes" / "index.json"
        index_path.write_text(json.dumps({"entries": [
            {"unicode": "U+4E00", "file": "shards/characters_0001.json"}
        ]}), encoding="utf-8")
        with patch.object(review, "EXPECTED", 2):
            with self.assertRaisesRegex(ValueError, "absent from the canonical corpus index"):
                review.prepare_review(self.extraction, self.corpus, self.output)


if __name__ == "__main__":
    unittest.main()
