# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

import unittest
from layer3_implementation.instance import compile_instance, NotationValidationError

class MachineNotationTests(unittest.TestCase):
    def setUp(self):
        self.description = {"character":"十","script":"kaishu","strokes":[
            {"order":1,"type":"heng","path":[[0.2,0.4],[0.8,0.4]]},
            {"order":2,"type":"shu","path":[[0.5,0.2],[0.5,0.8]]}]}

    def test_compiles_detailed_machine_instance(self):
        result = compile_instance(self.description, canvas_px=512)
        self.assertEqual(result["target"]["character"], "十")
        self.assertEqual(result["execution"]["stroke_count"], 2)
        self.assertEqual(result["stroke_instructions"][0]["path"][0]["pixel"], [102.2,204.4])
        self.assertEqual(result["stroke_instructions"][1]["sequence"], 2)
        self.assertEqual(result["provenance"]["validation"], "unreviewed")

    def test_rejects_nonconsecutive_order(self):
        self.description["strokes"][1]["order"] = 3
        with self.assertRaises(NotationValidationError):
            compile_instance(self.description)

    def test_rejects_out_of_range_geometry(self):
        self.description["strokes"][0]["path"][0] = [1.2, 0.4]
        with self.assertRaises(NotationValidationError):
            compile_instance(self.description)

if __name__ == "__main__":
    unittest.main()
