# Copyright (c) 2025-2026 Lican Huang.
# SPDX-License-Identifier: MIT

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from layer1_intelligence.knowledge.importers.import_cjk_character_corpus import (
    build_records, parse_yibai_ids, parse_yibai_ids_tree, validate_license_texts,
    validate_corpus_files, validate_records, write_corpus,
)


class CJKCharacterCorpusImporterTests(unittest.TestCase):
    def test_validates_pinned_upstream_license_texts(self):
        validate_license_texts(
            "UNICODE LICENSE V3\\nCopyright © 1991-2026 Unicode, Inc.\\nPermission is hereby granted".encode("utf-8"),
            b"MIT License\\nCopyright (c) 2021 Yi Bai",
        )
        with self.assertRaises(ValueError):
            validate_license_texts(b"not the Unicode license", b"not the MIT license")

    def test_parses_yibai_primary_and_alternative_sequences_with_locators(self):
        data = "明\t⿰日月;⿱日月\t⿻日月\n".encode()
        parsed = parse_yibai_ids(data)
        self.assertEqual([x["expression"] for x in parsed[0x660E]], ["⿰日月", "⿱日月", "⿻日月"])
        self.assertEqual([x["column"] for x in parsed[0x660E]], ["primary", "primary", "alternative"])
        self.assertEqual(parsed[0x660E][0]["locator"], "ids_lv0.txt:line:1:column:primary:sequence:1")
        self.assertEqual(parsed[0x660E][2]["locator"], "ids_lv0.txt:line:1:column:alternative:sequence:1")

    def test_plain_idc_expression_parses_dot_separators(self):
        tree = parse_yibai_ids_tree("⿰日.月", "test")
        self.assertEqual(tree["node_type"], "operator")
        self.assertEqual(tree["operator_glyph"], "⿰")
        self.assertEqual([x["glyph"] for x in tree["children"]], ["日", "月"])

    def test_extended_yibai_annotations_are_preserved_as_unresolved(self):
        expression = "#(H)(.);{一}#(T)(t)"
        tree = parse_yibai_ids_tree(expression, "test")
        self.assertEqual(tree["node_type"], "unknown")
        self.assertEqual(tree["raw_token"], expression)
        self.assertEqual(tree["metadata"]["parse_status"], "unsupported_extended_or_non_idc_syntax")

    def test_malformed_idc_is_preserved_as_unresolved(self):
        expression = "⿰日"
        tree = parse_yibai_ids_tree(expression, "test")
        self.assertEqual(tree["node_type"], "unknown")
        self.assertEqual(tree["raw_token"], expression)

    def test_builds_source_scoped_candidate_analyses_and_validates_schema(self):
        yi_bai = {
            0x660E: [
                {"glyph": "明", "expression": "⿰日月", "raw_cell": "⿰日月;⿱日月",
                 "column": "primary", "sequence_index": "1", "source_id": "yi_bai_ids",
                 "locator": "ids_lv0.txt:line:12:column:primary:sequence:1"},
                {"glyph": "明", "expression": "⿱日月", "raw_cell": "⿰日月;⿱日月",
                 "column": "primary", "sequence_index": "2", "source_id": "yi_bai_ids",
                 "locator": "ids_lv0.txt:line:12:column:primary:sequence:2"},
            ]
        }
        records = build_records(
            {0x660E: {"kMandarin": "míng", "kJapaneseOn": "メイ"}},
            yi_bai,
            {"unihan": "a" * 64, "yi_bai_ids": "b" * 64},
        )
        validate_records(records)
        self.assertEqual(records[0]["source_properties"]["kMandarin"], "míng")
        entity = records[0]["entity_semantics"]
        self.assertEqual(entity["entity_id"], records[0]["record_id"])
        self.assertEqual(entity["entity_type"], "CJK_GRAPHEMIC_CHARACTER")
        self.assertEqual(entity["status"], "SOURCE_SUPPORTED")
        self.assertEqual(entity["ontology"]["kind"], "individual")
        self.assertEqual(entity["ontology"]["scope"], ["character"])
        self.assertEqual(entity["evidence"][0]["evidence_role"], "unicode_encoded_character_identity")
        self.assertEqual(entity["names"][0]["value"], "明")
        decompositions = records[0]["forms"][0]["decompositions"]
        self.assertEqual([d["raw_expression"] for d in decompositions], ["⿰日月", "⿱日月"])
        self.assertTrue(all(d["status"] == "candidate" for d in decompositions))
        self.assertTrue(all(d["source_refs"][0]["source_id"] == "yi_bai_ids" for d in decompositions))
        self.assertTrue(all("lineage" in " ".join(d["limitations"]) for d in decompositions))
        self.assertNotIn("stroke_sequence", records[0])
        self.assertNotIn("stroke_type", records[0])

    def test_unihan_only_character_has_no_invented_decomposition(self):
        records = build_records(
            {0x4E00: {}}, {},
            {"unihan": "a" * 64, "yi_bai_ids": "b" * 64},
        )
        self.assertEqual(records[0]["forms"][0]["decompositions"], [])

    def test_writes_two_field_index_and_1000_record_shards(self):
        records = []
        for cp in range(0x4E00, 0x4E00 + 1001):
            records.append({"identity": {"unicode_codepoints": [f"{cp:04X}"], "glyph": chr(cp)}})
        manifest = {"sources": [{}, {}], "data_license_policy": "source-specific"}
        with tempfile.TemporaryDirectory() as tmp:
            result = write_corpus(records, Path(tmp), manifest)
            self.assertEqual(result["characters"], 1001)
            self.assertEqual(result["shards"], 2)
            index = json.loads((Path(tmp) / "indexes" / "index.json").read_text(encoding="utf-8"))
            self.assertEqual(set(index["entries"][0]), {"unicode", "file"})
            self.assertEqual(index["entries"][0]["file"], "shards/characters_0001.json")
            shard1 = json.loads((Path(tmp) / "shards" / "characters_0001.json").read_text(encoding="utf-8"))
            shard2 = json.loads((Path(tmp) / "shards" / "characters_0002.json").read_text(encoding="utf-8"))
            self.assertEqual(len(shard1["records"]), 1000)
            self.assertEqual(len(shard2["records"]), 1)
            self.assertNotIn("source_manifest", shard1)
            self.assertTrue((Path(tmp) / "manifests" / "corpus_manifest.json").is_file())
            self.assertTrue((Path(tmp) / "entities").is_dir())
            self.assertTrue((Path(tmp) / "components").is_dir())

    def test_corpus_index_and_shards_validate_cross_references(self):
        records = build_records(
            {0x660E: {"kMandarin": "míng"}},
            {0x660E: [{
                "glyph": "明", "expression": "⿰日月", "raw_cell": "⿰日月",
                "column": "primary", "sequence_index": "1", "source_id": "yi_bai_ids",
                "locator": "ids_lv0.txt:line:12:column:primary:sequence:1",
            }]},
            {"unihan": "a" * 64, "yi_bai_ids": "b" * 64},
        )
        manifest = {
            "importer_version": "2.1.0",
            "generated_at": "2026-12-30T00:00:00+00:00",
            "sources": [
                {"source_id": "unihan", "license": "Unicode-3.0", "sha256": "a" * 64},
                {"source_id": "yi_bai_ids", "license": "MIT", "sha256": "b" * 64},
            ],
            "data_license_policy": "source-specific",
            "excluded_inputs": [],
            "parser_policy": "Conservative IDS parsing; unsupported syntax remains unresolved.",
        }
        with tempfile.TemporaryDirectory() as tmp:
            write_corpus(records, Path(tmp), manifest)
            validate_corpus_files(Path(tmp))

    def test_overwrite_preserves_curated_entity_and_component_records(self):
        record = {"identity": {"unicode_codepoints": ["4E00"], "glyph": "一"}}
        manifest = {"sources": [{"source_id": "unihan", "license": "Unicode-3.0", "sha256": "a" * 64}], "data_license_policy": "source-specific"}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_corpus([record], root, manifest)
            entity, component = root / "entities" / "curated.json", root / "components" / "curated.json"
            entity.write_text("curated entity", encoding="utf-8")
            component.write_text("curated component", encoding="utf-8")
            stale = root / "shards" / "characters_9999.json"
            stale.write_text("stale generated shard", encoding="utf-8")
            write_corpus([record], root, manifest, overwrite=True)
            self.assertFalse(stale.exists())
            self.assertEqual(entity.read_text(encoding="utf-8"), "curated entity")
            self.assertEqual(component.read_text(encoding="utf-8"), "curated component")

    def test_importer_excludes_gpl_sources_and_legacy_sample(self):
        source = Path(__file__).resolve().parents[1] / "layer1_intelligence" / "knowledge" / "importers" / "import_cjk_character_corpus.py"
        content = source.read_text(encoding="utf-8")
        self.assertIn("yi_bai_ids", content)
        self.assertNotIn("CHISE_REV", content)
        self.assertNotIn("CJKVI_REV", content)
        self.assertIn("Li Bai / 17-character sample", content)


if __name__ == "__main__":
    unittest.main()
