import unittest

from real_calligraphy.knowledge.reference_works import (
    EVALUATION_DIMENSIONS,
    REFERENCE_WORKS,
    get_reference_works,
)
from real_calligraphy.execution import compile_brush_actions
from real_calligraphy.semantic import make_semantic_document


class ReferenceWorksTests(unittest.TestCase):
    def test_reference_catalog_covers_five_scripts(self):
        self.assertEqual(
            {item["script"] for item in REFERENCE_WORKS.values()},
            {"kaishu", "xingshu", "caoshu", "lishu", "zhuanshu"},
        )

    def test_reference_metadata_has_caveats_and_evaluation_targets(self):
        for item in REFERENCE_WORKS.values():
            self.assertTrue(item["url"])
            self.assertTrue(item["study_targets"])
            self.assertTrue(item["caveat"])
        self.assertIn("historical_tradition_consistency", EVALUATION_DIMENSIONS)

    def test_filter_reference_works(self):
        self.assertTrue(all(x["script"] == "kaishu" for x in get_reference_works("kaishu")))

    def test_brush_engine_compiles_without_geometry(self):
        doc = make_semantic_document(
            "十", "kaishu",
            [{"stroke_type": "横", "brushwork": {
                "entry": "藏锋", "travel": "中锋行笔", "exit": "回锋"
            }}],
            tradition="唐楷",
        )
        plan = compile_brush_actions(doc)
        self.assertFalse(plan["coordinates_required"])
        self.assertFalse(plan["image_rendered"])
        self.assertEqual(plan["actions"][0]["phases"][1]["intent"], "藏锋")
        self.assertEqual(plan["actions"][0]["phases"][2]["intent"], "中锋行笔")
        self.assertEqual(plan["actions"][0]["phases"][4]["intent"], "回锋")


if __name__ == "__main__":
    unittest.main()
