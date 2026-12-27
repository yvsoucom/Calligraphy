import unittest
from pathlib import Path

from layer1_intelligence.notation_authoring.multi_source_decomposition import (
    SNAPSHOT_RELATIVE_PATH, apply_multi_source_decomposition,
    parse_ids_expression, _target_region,
)


class MultiSourceDecompositionTests(unittest.TestCase):
    def test_parse_binary_and_nested_ids(self):
        tree = parse_ids_expression("⿱⿰亡月王")
        self.assertEqual(tree["operator"], "⿱")
        self.assertEqual(tree["children"][0]["operator"], "⿰")

    def test_parse_ternary_ids(self):
        tree = parse_ids_expression("⿲男女男")
        self.assertEqual(len(tree["children"]), 3)

    def test_atomic_entry_is_not_a_decomposition(self):
        self.assertIsNone(parse_ids_expression("乡"))

    def test_trailing_noise_is_rejected(self):
        self.assertIsNone(parse_ids_expression("⿰日月extra"))

    def test_language_region_mapping(self):
        self.assertEqual(_target_region("zh-Hans"), "G")
        self.assertEqual(_target_region("zh-TW"), "T")
        self.assertIsNone(_target_region("en"))

    def test_li_bai_snapshot_contains_all_17_distinct_glyphs(self):
        repo_root = Path(__file__).resolve().parents[3]
        snapshot_path = repo_root / "layer1_intelligence" / "knowledge" / SNAPSHOT_RELATIVE_PATH
        import json
        data = json.loads(snapshot_path.read_text(encoding="utf-8"))
        glyphs = {item["glyph"] for item in data["entries"]}
        self.assertEqual(len(glyphs), 17)
        self.assertTrue({"床", "前", "明", "月", "光", "疑", "是", "地", "上",
                         "霜", "举", "头", "望", "低", "思", "故", "乡"} <= glyphs)

    def test_highest_rated_applicable_source_wins_and_conflict_is_retained(self):
        repo_root = Path(__file__).resolve().parents[3]
        knowledge_root = repo_root / "layer1_intelligence" / "knowledge"
        score = {"work": {"pages": [{"lines": [{"characters": [
            {"character_id": "char-qian", "glyph": "前"}
        ]}]}]}}
        report = apply_multi_source_decomposition(
            score, knowledge_root, script_profile="kaishu", language="zh-Hans"
        )
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertEqual(report["trees_attached"], 1)
        self.assertEqual(character["component_tree"]["root"]["glyph"], "前")
        self.assertEqual(character["component_tree"]["root"]["relation_operator"], "⿱")
        self.assertEqual(len(report["conflict_occurrences"]), 1)
        conflict = report["conflict_occurrences"][0]
        self.assertEqual(conflict["selected_source"], "babelstone_ids")
        self.assertEqual(conflict["selected_rating"], 4.6)
        self.assertGreaterEqual(len(character["component_tree"]["source_records"]), 2)
        self.assertTrue(any(
            item["provenance_id"] == "prov-decomposition-babelstone_ids"
            for item in score["provenance"]
        ))
        self.assertTrue(any(
            item["evidence_status"] == "unparsed_source_expression"
            for item in conflict["alternatives"]
        ))

    def test_existing_reviewed_tree_is_not_overwritten_but_sources_are_checked(self):
        repo_root = Path(__file__).resolve().parents[3]
        knowledge_root = repo_root / "layer1_intelligence" / "knowledge"
        original_tree = {"character_form_type": "compound",
                         "root": {"glyph": "明", "decomposition_status": "verified_exact_glyph"}}
        score = {"work": {"pages": [{"lines": [{"characters": [
            {"character_id": "char-ming", "glyph": "明", "component_tree": original_tree}
        ]}]}]}}
        report = apply_multi_source_decomposition(
            score, knowledge_root, script_profile="kaishu", language="zh-Hans"
        )
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertEqual(report["matched_occurrences"], 1)
        self.assertEqual(report["preexisting_trees_not_overwritten"], 1)
        self.assertEqual(character["component_tree"], original_tree)

    def test_atomic_glyph_is_not_forced_into_component_tree(self):
        repo_root = Path(__file__).resolve().parents[3]
        knowledge_root = repo_root / "layer1_intelligence" / "knowledge"
        score = {"work": {"pages": [{"lines": [{"characters": [
            {"character_id": "char-xiang", "glyph": "乡"}
        ]}]}]}}
        report = apply_multi_source_decomposition(
            score, knowledge_root, script_profile="kaishu", language="zh-Hans"
        )
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertEqual(report["atomic_or_unexpanded"], 1)
        self.assertNotIn("component_tree", character)
        self.assertEqual(len(report["conflict_occurrences"]), 1)
        self.assertIsNone(report["conflict_occurrences"][0]["selected_source"])


if __name__ == "__main__":
    unittest.main()
