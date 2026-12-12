# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
import unittest
from layer2_notation.notation_system.validation.zhuanshu_taxonomy import validate
class ZhuanshuTaxonomyTests(unittest.TestCase):
    def test_catalogues_are_structurally_valid(self):
        result=validate()
        self.assertTrue(result["ok"],result["errors"])
        self.assertEqual(result["counts"],{"strokes":12,"components":12,"characters":12})
if __name__=="__main__": unittest.main()
