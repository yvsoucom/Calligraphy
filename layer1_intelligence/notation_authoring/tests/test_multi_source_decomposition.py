"""Parser tests for IDS syntax; no third-party cross-source data is bundled."""
import unittest
from pathlib import Path

from layer1_intelligence.notation_authoring.multi_source_decomposition import (
    SNAPSHOT_RELATIVE_PATH, parse_ids_expression, _target_region,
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

    def test_mixed_license_snapshot_is_not_bundled(self):
        repo_root = Path(__file__).resolve().parents[3]
        snapshot_path = repo_root / "layer1_intelligence" / "knowledge" / SNAPSHOT_RELATIVE_PATH
        self.assertFalse(snapshot_path.exists())


if __name__ == "__main__":
    unittest.main()
