# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Tests for the provisional Xingshu/Lanting Xu taxonomy."""
import copy
import unittest
from layer2_notation.notation_system.validation.xingshu_taxonomy import validate, _load, STROKES, COMPONENTS, CHARACTERS

class XingshuTaxonomyTests(unittest.TestCase):
    def test_catalogues_are_structurally_valid(self):
        report = validate()
        self.assertTrue(report["ok"], report["errors"])
        self.assertEqual(report["stroke_realization_count"], len(_load(STROKES)["realizations"]))
        self.assertEqual(report["component_candidate_count"], len(_load(COMPONENTS)["components"]))
        self.assertEqual(report["character_study_count"], len(_load(CHARACTERS)["characters"]))
        self.assertEqual(report["character_study_count"], 12)

    def test_stroke_ids_are_unique(self):
        data = _load(STROKES)
        ids = [item["id"] for item in data["realizations"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_component_ids_are_unique(self):
        data = _load(COMPONENTS)
        ids = [item["id"] for item in data["components"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_catalogues_do_not_claim_verified_character_order(self):
        from pathlib import Path
        from layer2_notation.notation_system.validation.xingshu_taxonomy import CHARACTERS
        data = _load(CHARACTERS)
        self.assertTrue(all(item["stroke_order_status"] == "unknown" for item in data["characters"]))
        self.assertTrue(all(item["decomposition_status"] == "unresolved" for item in data["characters"]))

if __name__ == "__main__":
    unittest.main()
