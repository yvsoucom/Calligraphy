# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
import json
import unittest
from layer2_notation.notation_system.validation.zhuanshu_taxonomy import FILES, validate

class ZhuanshuTaxonomyTests(unittest.TestCase):
    def test_catalogues_are_structurally_valid(self):
        result = validate()
        self.assertTrue(result["ok"], result["errors"])
        expected = {
            "strokes": len(json.loads(FILES["strokes"].read_text(encoding="utf-8"))["realizations"]),
            "components": len(json.loads(FILES["components"].read_text(encoding="utf-8"))["components"]),
            "characters": len(json.loads(FILES["characters"].read_text(encoding="utf-8"))["characters"]),
        }
        self.assertEqual(result["counts"], expected)
        self.assertEqual(result["counts"]["characters"], 12)

if __name__ == "__main__":
    unittest.main()
