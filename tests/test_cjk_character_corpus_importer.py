# Copyright (c) 2025-2026 Lican Huang.
# SPDX-License-Identifier: MIT

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from layer1_intelligence.knowledge.importers.import_cjk_character_corpus import (
    build_records, parse_ids_lines, parse_ids_tree, validate_corpus_files, validate_records, write_corpus,
)


class CJKCharacterCorpusImporterTests(unittest.TestCase):
    def test_parses_chise_unicode_and_ids_expression(self):
        data = "U+660E\t明\t⿰日月\t@apparent=⿱日月\n".encode()
        parsed = parse_ids_lines(data, "chise_ids")
        self.assertEqual(parsed[0x660E][0]["expression"], "⿰日月")
        self.assertEqual(parsed[0x660E][0]["apparent"], "⿱日月")

    def test_preserves_cjkvi_alternative_and_chise_file_locator(self):
        cjkvi = parse_ids_lines(
            "U+4E00\t一\t⿱一丨\t⿰丨一[J]\n".encode(), "cjkvi_ids"
        )
        self.assertEqual(cjkvi[0x4E00][0]["alternatives"], ["⿰丨一[J]"])
        chise = parse_ids_lines(
            ";; FILE IDS-UCS-Basic.txt\nU+4E00\t一\t⿱一丨\n".encode(),
            "chise_ids",
        )
        self.assertEqual(chise[0x4E00][0]["locator"], "IDS-UCS-Basic.txt:line:1")

    def test_recursive_ids_tree_has_operator_and_component_nodes(self):
        tree = parse_ids_tree("⿰日⿱月明", "test")
        self.assertEqual(tree["node_type"], "operator")
        self.assertEqual(tree["operator_glyph"], "⿰")
        self.assertEqual(tree["children"][1]["operator_glyph"], "⿱")
        self.assertEqual(tree["children"][1]["children"][0]["glyph"], "月")

    def test_keeps_cjkvi_and_chise_analyses_separate(self):
        records = build_records(
            {0x660E: {"kMandarin": "míng", "kJapaneseOn": "メイ"}},
            {0x660E: [{"glyph":"明","expression":"⿰日月","apparent":"","source_id":"cjkvi_ids","locator":"line:1"}]},
            {0x660E: [{"glyph":"明","expression":"⿱日月","apparent":"","source_id":"chise_ids","locator":"line:9"}]},
            {"unihan":"a"*64,"cjkvi_ids":"b"*64,"chise_ids":"c"*64},
        )
        self.assertEqual(len(records), 1)
        validate_records(records)
        self.assertEqual(records[0]["source_properties"]["kMandarin"], "míng")
        decompositions = records[0]["forms"][0]["decompositions"]
        self.assertEqual([d["raw_expression"] for d in decompositions], ["⿰日月","⿱日月"])
        self.assertEqual([d["source_refs"][0]["source_id"] for d in decompositions],
                         ["cjkvi_ids","chise_ids"])
        self.assertIn("Multiple distinct source decompositions", records[0]["forms"][0]["limitations"][0])
        self.assertNotIn("stroke_sequence", records[0])
        self.assertNotIn("stroke_type", records[0])
        manifest = {
            "sources": [
                {"source_id":"unihan","sha256":"a"*64,"license":"Unicode License v3"},
                {"source_id":"cjkvi_ids","sha256":"b"*64,"license":"GPL-2.0-or-later"},
                {"source_id":"chise_ids","sha256":"c"*64,"license":"GPL-2.0-or-later"},
            ],
            "data_license_policy":"source-specific terms retained",
            "excluded_inputs":["Li Bai / 17-character sample"],
        }
        with tempfile.TemporaryDirectory() as tmp:
            write_corpus(records, Path(tmp), manifest)
            validate_corpus_files(Path(tmp))

    def test_imports_source_attested_jis_glyph_form_without_promoting_it(self):
        records = build_records(
            {0x4E00: {}}, {}, {
                0x4E00: [{
                    "glyph":"一", "expression":"一", "apparent":"",
                    "source_id":"chise_ids", "locator":"IDS-JIS-X0208-1990.txt:line:1",
                }]
            },
            {"unihan":"a"*64,"cjkvi_ids":"b"*64,"chise_ids":"c"*64},
        )
        validate_records(records)
        self.assertEqual(len(records[0]["forms"]), 2)
        jis_form = records[0]["forms"][1]
        self.assertEqual(jis_form["form_kind"], "regional_variant")
        self.assertEqual(jis_form["script_profile"], "ja-JP")
        self.assertEqual(jis_form["witness"]["work_or_standard"], "IDS-JIS-X0208-1990.txt")
        self.assertEqual(jis_form["status"], "candidate")

    def test_writes_two_field_unicode_to_shard_index_and_1000_record_shards(self):
        records = []
        for cp in range(0x4E00, 0x4E00 + 1001):
            records.append({
                "identity":{"unicode_codepoints":[f"{cp:04X}"],"glyph":chr(cp)}
            })
        manifest = {"sources":[{}, {}, {}], "data_license_policy":"separate",
                    "excluded_inputs":["Li Bai / 17-character sample"]}
        with tempfile.TemporaryDirectory() as tmp:
            result = write_corpus(records, Path(tmp), manifest)
            self.assertEqual(result["characters"], 1001)
            self.assertEqual(result["shards"], 2)
            index = json.loads((Path(tmp)/"index.json").read_text(encoding="utf-8"))
            self.assertEqual(set(index["entries"][0]), {"unicode","file"})
            self.assertEqual(index["entries"][0]["file"], "characters_0001.json")
            shard1 = json.loads((Path(tmp)/"characters_0001.json").read_text(encoding="utf-8"))
            shard2 = json.loads((Path(tmp)/"characters_0002.json").read_text(encoding="utf-8"))
            self.assertEqual(len(shard1["records"]), 1000)
            self.assertEqual(len(shard2["records"]), 1)

    def test_importer_does_not_reference_legacy_sample_as_input(self):
        source = Path(__file__).resolve().parents[1] / "layer1_intelligence" / "knowledge" / "importers" / "import_cjk_character_corpus.py"
        text = source.read_text(encoding="utf-8")
        self.assertIn("Li Bai / 17-character sample", text)
        self.assertNotIn("character_decomposition_cjk_decomp_mit_2026.json", text)


if __name__ == "__main__":
    unittest.main()
