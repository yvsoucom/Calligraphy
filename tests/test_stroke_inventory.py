import unittest
from notation.core.stroke_inventory import (
    load_stroke_inventory, validate_stroke_inventory, all_strokes, strokes_for_style
)

class StrokeInventoryTests(unittest.TestCase):
    def test_inventory_schema_and_unique_ids(self):
        data = load_stroke_inventory()
        self.assertEqual(validate_stroke_inventory(data), [])
        ids = [item["id"] for item in all_strokes(data)]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(ids), 25)

    def test_all_five_styles_have_realization_dimensions(self):
        for style in ("kaishu", "xingshu", "caoshu", "lishu", "zhuanshu"):
            record = strokes_for_style(style)
            self.assertTrue(record["shared_stroke_identities"])
            self.assertTrue(record["variant_dimensions"])
            self.assertEqual(record["style"], style)
            self.assertEqual(len(record["style_stroke_catalog"]), len(record["shared_stroke_identities"]))
            self.assertTrue(all(x["realization_status"] == "requires_style_specific_reference"
                                for x in record["style_stroke_catalog"]))

if __name__ == "__main__":
    unittest.main()
