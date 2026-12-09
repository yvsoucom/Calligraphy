import unittest
from PIL import Image, ImageDraw

from agents.optimize_master_profile import _score, _normalized_mask, PARAMETER_VALUES


class MasterProfileOptimizerTests(unittest.TestCase):
    def setUp(self):
        self.reference = Image.new("L", (80, 80), 0)
        draw = ImageDraw.Draw(self.reference)
        draw.rectangle((15, 10, 25, 70), fill=255)
        draw.rectangle((15, 10, 65, 20), fill=255)
        draw.rectangle((15, 35, 65, 45), fill=255)

    def test_identical_mask_scores_perfectly(self):
        result = _score(self.reference, self.reference.copy())
        self.assertAlmostEqual(result["score"], 1.0)
        self.assertAlmostEqual(result["silhouette_iou"], 1.0)

    def test_different_mask_scores_lower(self):
        other = Image.new("L", (80, 80), 0)
        ImageDraw.Draw(other).ellipse((20, 20, 60, 60), fill=255)
        self.assertLess(_score(self.reference, other)["score"], 1.0)

    def test_normalized_mask_preserves_aspect_measure(self):
        _, aspect = _normalized_mask(self.reference)
        self.assertAlmostEqual(aspect, 51 / 61)

    def test_search_parameters_are_bounded_discrete_values(self):
        self.assertEqual(set(PARAMETER_VALUES), {
            "width", "horizontal_width_multiplier", "rightward_shear",
            "ink", "pressure", "turn_gain",
        })
        self.assertEqual(len(PARAMETER_VALUES["width"]), 3)


if __name__ == "__main__":
    unittest.main()
