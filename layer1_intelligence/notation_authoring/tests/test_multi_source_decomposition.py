"""Tests for corpus-first, selective remote IDS candidate retrieval."""
import json
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.notation_authoring.multi_source_decomposition import (
    apply_multi_source_decomposition,
    parse_ids_expression,
    _target_region,
)


class MultiSourceDecompositionTests(unittest.TestCase):
    def _roots(self, *, canonical=(), canonical_instances=()):
        temp = tempfile.TemporaryDirectory()
        root = Path(temp.name)
        knowledge = root / "layer1_intelligence" / "knowledge"
        (knowledge / "sources/calligraphy/source_registry").mkdir(parents=True)
        registry = {
            "sources": [
                {"id": "chise_ids", "name": "CHISE-IDS", "trust_rating": 4.7},
                {"id": "cjkvi_ids", "name": "CJKVI-IDS", "trust_rating": 4.4},
            ]
        }
        (knowledge / "sources/calligraphy/source_registry/decomposition_datasets.json").write_text(
            json.dumps(registry), encoding="utf-8"
        )
        index_path = root / "layer2_notation/character_corpus/indexes/index.json"
        index_path.parent.mkdir(parents=True)
        entries = [{"unicode": f"U+{ord(glyph):04X}", "file": "shards/test.json"} for glyph in canonical]
        index_path.write_text(json.dumps({"entries": entries}), encoding="utf-8")
        character_dir = root / "layer2_notation/notation_instance/instances/characters"
        character_dir.mkdir(parents=True)
        for glyph in canonical_instances:
            record = {
                "schema_id": "cwsr.character",
                "schema_version": "1.2.0",
                "record_id": f"cwsr.character.{ord(glyph):04X}.zh-Hans.standard",
                "identity": {"glyph": glyph},
                "script_profiles": ["kaishu"],
                "epistemic_status": "candidate",
                "forms": [{
                    "glyph": glyph,
                    "script_profile": "kaishu",
                    "status": "candidate",
                    "decompositions": [{
                        "decomposition_id": f"candidate-{ord(glyph):04X}",
                        "status": "candidate",
                    }],
                }],
            }
            (character_dir / f"u{ord(glyph):04x}.json").write_text(
                json.dumps(record), encoding="utf-8"
            )
        return temp, root, knowledge

    def _score(self, glyph):
        return {
            "provenance": [],
            "work": {"pages": [{"lines": [{"characters": [
                {"character_id": "c1", "glyph": glyph, "information": {}}
            ]}]}]},
        }

    def test_parse_binary_and_nested_ids(self):
        tree = parse_ids_expression("⿱⿰亡月王")
        self.assertEqual(tree["operator"], "⿱")
        self.assertEqual(tree["children"][0]["operator"], "⿰")

    def test_parse_ternary_ids(self):
        tree = parse_ids_expression("⿲男女男")
        self.assertEqual(len(tree["children"]), 3)

    def test_atomic_and_extended_expression_are_not_promoted(self):
        self.assertIsNone(parse_ids_expression("乡"))
        self.assertIsNone(parse_ids_expression("&U-i001+2FF1;千北"))

    def test_trailing_noise_is_rejected(self):
        self.assertIsNone(parse_ids_expression("⿰日月extra"))

    def test_language_region_mapping(self):
        self.assertEqual(_target_region("zh-Hans"), "G")
        self.assertEqual(_target_region("zh-TW"), "T")
        self.assertIsNone(_target_region("en"))

    def test_canonical_layer2_record_prevents_external_lookup(self):
        temp, root, knowledge = self._roots(canonical=["明"])
        self.addCleanup(temp.cleanup)
        calls = []
        score = self._score("明")
        report = apply_multi_source_decomposition(
            score, knowledge, script_profile="kaishu", language="zh-Hans",
            source_fetcher=lambda url: calls.append(url) or "",
            repo_root=root,
        )
        self.assertEqual(report["canonical_corpus_hits"], 1)
        self.assertEqual(report["trees_attached"], 0)
        self.assertEqual(calls, [])
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertEqual(
            character["information"]["attributes"]["layer2_character_corpus"]["status"],
            "canonical_record_present",
        )

    def test_canonical_character_instance_prevents_external_ids_lookup(self):
        temp, root, knowledge = self._roots(canonical_instances=["明"])
        self.addCleanup(temp.cleanup)
        calls = []
        score = self._score("明")
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        character["information"]["attributes"] = {
            "canonical_layer2_character_instance": {
                "decomposition_candidates": [{"decomposition_id": "candidate-preserved"}]
            }
        }
        report = apply_multi_source_decomposition(
            score, knowledge, script_profile="kaishu", language="zh-Hans",
            source_fetcher=lambda url: calls.append(url) or "",
            repo_root=root,
        )
        self.assertEqual(report["canonical_corpus_misses"], 1)
        self.assertEqual(report["canonical_character_instance_hits"], 1)
        self.assertEqual(report["trees_attached"], 0)
        self.assertEqual(calls, [])
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        instance_ref = character["information"]["attributes"]["canonical_layer2_character_instance"]
        self.assertEqual("明", instance_ref["glyph"])
        self.assertEqual("candidate", instance_ref["epistemic_status"])
        self.assertEqual(
            "candidate-preserved",
            instance_ref["decomposition_candidates"][0]["decomposition_id"],
        )

    def test_absent_canonical_record_retrieves_both_sources_as_candidate_elements(self):
        temp, root, knowledge = self._roots()
        self.addCleanup(temp.cleanup)
        urls = []
        def fetcher(url):
            urls.append(url)
            return "U+9F8D" + "\t" + "龍" + "\t" + "⿰月龍" + "\n"
        score = self._score("龍")
        report = apply_multi_source_decomposition(
            score, knowledge, script_profile="kaishu", language="zh-Hant",
            source_fetcher=fetcher, repo_root=root,
        )
        self.assertEqual(report["canonical_corpus_misses"], 1)
        self.assertEqual(report["trees_attached"], 1)
        self.assertEqual(len(urls), 2)
        tree = score["work"]["pages"][0]["lines"][0]["characters"][0]["component_tree"]
        self.assertEqual(tree["root"]["decomposition_status"], "candidate")
        self.assertIn("chise_ids", tree["notes"])
        self.assertEqual(len(tree["source_records"]), 2)
        self.assertEqual(
            {item["source_profile"] for item in tree["source_records"]},
            {"chise_ids", "cjkvi_ids"},
        )
        self.assertNotIn("⿰月龍", json.dumps(tree))

    def test_retrieval_is_cached_but_each_occurrence_gets_its_own_tree(self):
        temp, root, knowledge = self._roots()
        self.addCleanup(temp.cleanup)
        calls = []
        score = self._score("龍")
        score["work"]["pages"][0]["lines"][0]["characters"].append(
            {"character_id": "c2", "glyph": "龍", "information": {}}
        )
        def fetcher(url):
            calls.append(url)
            return "U+9F8D\t龍\t⿰月龍\n"
        report = apply_multi_source_decomposition(
            score, knowledge, script_profile="kaishu",
            source_fetcher=fetcher, repo_root=root,
        )
        chars = score["work"]["pages"][0]["lines"][0]["characters"]
        self.assertEqual(report["trees_attached"], 2)
        self.assertTrue(all("component_tree" in item for item in chars))
        self.assertEqual(len(calls), 2)

    def test_verified_independent_character_is_not_decomposed(self):
        temp, root, knowledge = self._roots()
        self.addCleanup(temp.cleanup)
        score = self._score("一")
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        character["character_form_type"] = "independent"
        character["character_form_evidence"] = {"evidence_status": "verified"}
        calls = []
        report = apply_multi_source_decomposition(
            score, knowledge, script_profile="kaishu",
            source_fetcher=lambda url: calls.append(url) or "",
            repo_root=root,
        )
        self.assertEqual(report["verified_independent_characters_skipped"], 1)
        self.assertEqual(calls, [])
        self.assertNotIn("component_tree", character)

    def test_missing_canonical_index_fails_closed(self):
        temp, root, knowledge = self._roots()
        self.addCleanup(temp.cleanup)
        index_path = root / "layer2_notation/character_corpus/indexes/index.json"
        index_path.unlink()
        calls = []
        report = apply_multi_source_decomposition(
            self._score("龍"), knowledge, script_profile="kaishu",
            source_fetcher=lambda url: calls.append(url) or "",
            repo_root=root,
        )
        self.assertEqual(report["status"], "canonical_corpus_unavailable")
        self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main()
