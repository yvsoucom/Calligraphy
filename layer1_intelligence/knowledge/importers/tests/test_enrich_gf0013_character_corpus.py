import unittest

from layer1_intelligence.knowledge.importers.enrich_gf0013_character_corpus import (
    build_layer2_claim,
    enrich_shard,
)


class GF0013CharacterCorpusEnrichmentTests(unittest.TestCase):
    def setUp(self):
        self.glyph = "凹"
        self.character = {
            "glyph": self.glyph,
            "script_profile": "standardized_simplified",
            "language": "zh-Hans",
        }
        self.claim = {
            "record_id": "gf0013-independent-U+51F9",
            "subject_type": "character",
            "subject_id": self.glyph,
            "predicate": "WORK:character_form.independent",
            "claim_text": "凹 is listed as 独体字 in GF 0013—2009.",
            "evidence": [{
                "document_key": "gf0013-official-pdf",
                "relation": "supports",
                "evidence_text": "The official positive list includes 凹.",
                "locator": "GF 0013—2009 section 6 / Appendix A, pinyin initial A; exact glyph 凹",
            }],
        }
        self.source = {
            "source_id": "gf0013_2009",
            "title": "GF 0013—2009 现代常用独体字规范",
            "publisher": "中华人民共和国教育部 / 国家语言文字工作委员会",
            "url": "https://www.moe.gov.cn/example.pdf",
        }
        self.record = {
            "record_id": "cwsr.character.U+51F9",
            "identity": {
                "glyph": self.glyph,
                "unicode_codepoints": ["51F9"],
                "identity_kind": "encoded_character",
            },
            "entity_semantics": {
                "entity_id": "cwsr.character.U+51F9",
                "evidence": [{"evidence_role": "unicode_encoded_character_identity"}],
            },
            "source_refs": [{"source_id": "unihan"}],
        }

    def test_build_claim_preserves_source_evidence_and_scope(self):
        result = build_layer2_claim(
            self.glyph, self.character, self.claim, self.source
        )
        self.assertEqual(result["classification"], "独体字")
        self.assertEqual(result["script_profile"], "standardized_simplified")
        self.assertEqual(result["language"], "zh-Hans")
        self.assertEqual(result["subject"]["unicode_codepoint"], "U+51F9")
        self.assertEqual(result["standard"]["standard_number"], "GF 0013—2009")
        self.assertEqual(result["evidence"], self.claim["evidence"])
        self.assertTrue(result["scope"]["absence_is_not_negative_classification"])

    def test_enrich_shard_adds_claim_without_replacing_existing_identity(self):
        shard = {"schema_version": "1.2.0", "records": [self.record]}
        matched, changed = enrich_shard(
            shard, {self.glyph: self.character}, {self.glyph: self.claim}, self.source
        )
        self.assertEqual((matched, changed), (1, 1))
        record = shard["records"][0]
        self.assertEqual(record["identity"]["glyph"], self.glyph)
        self.assertEqual(record["identity"]["unicode_codepoints"], ["51F9"])
        self.assertEqual(record["source_refs"], [{"source_id": "unihan"}])
        self.assertEqual(
            record["entity_semantics"]["classification_claims"][0]["classification"],
            "独体字",
        )

    def test_enrichment_is_idempotent(self):
        shard = {"records": [self.record]}
        args = (shard, {self.glyph: self.character}, {self.glyph: self.claim}, self.source)
        self.assertEqual(enrich_shard(*args), (1, 1))
        self.assertEqual(enrich_shard(*args), (1, 0))

    def test_mismatched_unicode_identity_fails_closed(self):
        bad_record = {
            **self.record,
            "identity": {
                **self.record["identity"],
                "unicode_codepoints": ["0000"],
            },
        }
        shard = {"records": [bad_record]}
        with self.assertRaisesRegex(ValueError, "Unicode identity mismatch"):
            enrich_shard(
                shard, {self.glyph: self.character}, {self.glyph: self.claim}, self.source
            )


if __name__ == "__main__":
    unittest.main()
