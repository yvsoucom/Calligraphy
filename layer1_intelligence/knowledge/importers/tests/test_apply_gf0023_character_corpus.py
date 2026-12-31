import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from layer1_intelligence.knowledge.importers import apply_gf0023_character_corpus as apply


class GF0023CorpusApplyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.corpus = self.root / "corpus"
        (self.corpus / "shards").mkdir(parents=True)
        (self.corpus / "manifests").mkdir()
        self.review = self.root / "review"
        (self.review / "shard_deltas").mkdir(parents=True)
        self.pdf_sha = "a" * 64
        self.claim = {
            "claim_id": "gf0023-2020-stroke-order-U+4E00",
            "predicate": "WORK:character_form.stroke_order",
            "subject": {"glyph": "一", "unicode_codepoint": "U+4E00"},
            "stroke_count": 1,
            "sequence": [{"index": 1, "primary_feature_code": 1, "feature_zh": "横", "feature_en": "heng"}],
            "extraction": {"method": "pdftotext", "pdf_page": 1, "standard_table_serial": "0001", "visual_review_required": False},
            "review": {"status": "pending_human_review", "review_required": True, "visual_review_required": False},
            "source_ref": {
                "source_id": apply.SOURCE_ID, "content_sha256": self.pdf_sha,
                "role": "standard", "source_url": "https://www.moe.gov.cn/jyb_sjzl/ziliao/A19/202103/W020210318300204215237.pdf"
            },
        }
        record = {
            "record_id": "cwsr.character.U+4E00",
            "identity": {"glyph": "一"},
            "forms": [{"form_id": "form-U+4E00-unicode", "glyph": "一", "stroke_order_claims": []}],
        }
        self.shard = self.corpus / "shards" / "characters_0001.json"
        self.shard.write_text(json.dumps({"schema_version": "1.1.0", "records": [record]}, ensure_ascii=False), encoding="utf-8")
        self.corpus_manifest = self.corpus / "manifests" / "corpus_manifest.json"
        self.corpus_manifest.write_text(json.dumps({
            "schema_version": "1.1.0", "importer_version": "2.1.0",
            "generated_at": "2026-12-30T07:13:42.853208+00:00", "sources": [],
            "data_license_policy": "source-specific", "excluded_inputs": [], "parser_policy": "conservative"
        }), encoding="utf-8")
        (self.review / "manifest.json").write_text(json.dumps({
            "artifact_schema": "gf0023_character_corpus_review_v1",
            "source_id": apply.SOURCE_ID, "pdf_sha256": self.pdf_sha,
            "canonical_corpus_modified": False, "apply_status": "not_applied_review_required"
        }), encoding="utf-8")
        (self.review / "review_summary.json").write_text(json.dumps({
            "source_id": apply.SOURCE_ID, "expected_characters": 1,
            "canonical_characters_matched": 1,
            "ocr_records_requiring_visual_review": 0
        }), encoding="utf-8")
        patch_data = {
            "source_id": apply.SOURCE_ID,
            "target_shard": "shards/characters_0001.json",
            "patches": [{
                "operation": "add", "record_id": "cwsr.character.U+4E00",
                "unicode": "U+4E00", "glyph": "一",
                "form_id": "form-U+4E00-unicode", "claim": self.claim
            }]
        }
        (self.review / "shard_deltas" / "characters_0001.gf0023-review.json").write_text(json.dumps(patch_data, ensure_ascii=False), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_applies_claim_and_updates_provenance_manifest_idempotently(self):
        with patch.object(apply, "EXPECTED", 1), patch.object(
            apply.import_cjk_character_corpus, "validate_records"
        ), patch.object(apply.import_cjk_character_corpus, "validate_corpus_files"):
            result = apply.apply_review(self.review, self.corpus)
        self.assertEqual(result["new_claims_added"], 1)
        self.assertTrue(result["all_claims_pending_human_review"])
        shard = json.loads(self.shard.read_text(encoding="utf-8"))
        claims = shard["records"][0]["forms"][0]["stroke_order_claims"]
        self.assertEqual(claims, [self.claim])
        manifest = json.loads(self.corpus_manifest.read_text(encoding="utf-8"))
        self.assertEqual(manifest["sources"][0]["license"], "not_asserted")
        self.assertEqual(manifest["derived_annotations"][0]["character_claim_count"], 1)

    def test_refuses_conflicting_existing_claim(self):
        shard = json.loads(self.shard.read_text(encoding="utf-8"))
        shard["records"][0]["forms"][0]["stroke_order_claims"] = [{**self.claim, "different": True}]
        self.shard.write_text(json.dumps(shard, ensure_ascii=False), encoding="utf-8")
        with patch.object(apply, "EXPECTED", 1), patch.object(
            apply.import_cjk_character_corpus, "validate_records"
        ), patch.object(apply.import_cjk_character_corpus, "validate_corpus_files"):
            with self.assertRaisesRegex(ValueError, "Conflicting GF0023 claim"):
                apply.apply_review(self.review, self.corpus)

    def test_schema_unicode_codepoint_pattern_accepts_u_plus_identity(self):
        schema_path = (
            Path(__file__).resolve().parents[4]
            / "layer2_notation/notation_system/schemas/character/entity/cwsr-character.schema.json"
        )
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        pattern = schema["$defs"]["strokeOrderClaim"]["properties"]["subject"]["properties"]["unicode_codepoint"]["pattern"]
        self.assertIsNotNone(re.fullmatch(pattern, "U+4E00"))
        self.assertIsNotNone(re.fullmatch(pattern, "U+20000"))
        self.assertIsNone(re.fullmatch(pattern, "U4E00"))


if __name__ == "__main__":
    unittest.main()
