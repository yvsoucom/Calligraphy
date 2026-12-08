import unittest

from real_calligraphy.execution import simulate_artistic_writing
from real_calligraphy.semantic import make_semantic_document


class ArtisticWritingTests(unittest.TestCase):
    def document(self, style="kaishu"):
        return make_semantic_document(
            "永", style,
            [
                {"stroke_type": "点", "role": "detail"},
                {"stroke_type": "横", "role": "principal_horizontal"},
                {"stroke_type": "竖钩", "role": "main_vertical"},
                {"stroke_type": "撇", "role": "detail"},
                {"stroke_type": "捺", "role": "principal_finish"},
            ],
        )

    def test_generation_is_geometry_independent(self):
        result = simulate_artistic_writing(self.document(), seed=7)
        self.assertFalse(result["artistic_variation"]["geometry_used"])
        self.assertFalse(result["artistic_variation"]["reference_geometry_used"])
        self.assertEqual(result["output_kind"], "artistic_brush_execution_simulation")
        self.assertEqual(len(result["strokes"]), 5)

    def test_same_seed_is_reproducible(self):
        a = simulate_artistic_writing(self.document("xingshu"), seed=123)
        b = simulate_artistic_writing(self.document("xingshu"), seed=123)
        self.assertEqual(a["strokes"], b["strokes"])
        self.assertEqual(a["relative_action_clock"], b["relative_action_clock"])

    def test_different_seeds_change_rhythm_not_stroke_order(self):
        a = simulate_artistic_writing(self.document("caoshu"), seed=1)
        b = simulate_artistic_writing(self.document("caoshu"), seed=2)
        self.assertEqual(
            [x["stroke_id"] for x in a["strokes"]],
            [x["stroke_id"] for x in b["strokes"]],
        )
        self.assertNotEqual(
            [x["rhythm"] for x in a["strokes"]],
            [x["rhythm"] for x in b["strokes"]],
        )

    def test_variation_bounds_are_checked(self):
        with self.assertRaises(ValueError):
            simulate_artistic_writing(self.document(), variation=3)


if __name__ == "__main__":
    unittest.main()
