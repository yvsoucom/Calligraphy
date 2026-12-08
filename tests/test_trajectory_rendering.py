import unittest

from real_calligraphy.cwsr_simulator import simulate_stroke


class DirectTrajectoryTests(unittest.TestCase):
    def test_normalized_trajectory_does_not_require_grid_coordinates(self):
        samples = simulate_stroke(
            {"stroke_type": "横", "trajectory": [[0.1, 0.5], [0.9, 0.5]]},
            "kaishu",
            size=100,
            margin=10,
        )
        self.assertTrue(samples)
        self.assertAlmostEqual(samples[0]["x"], 18.0, places=5)
        self.assertAlmostEqual(samples[-1]["x"], 82.0, places=5)
        self.assertAlmostEqual(samples[0]["y"], 50.0, places=5)

    def test_canvas_trajectory_is_used_as_given(self):
        samples = simulate_stroke(
            {
                "stroke_type": "heng",
                "trajectory": [[12, 20], [72, 40]],
                "coordinate_space": "canvas",
            },
            "kaishu",
            size=100,
            margin=10,
        )
        self.assertAlmostEqual(samples[0]["x"], 12.0, places=5)
        self.assertAlmostEqual(samples[0]["y"], 20.0, places=5)
        self.assertAlmostEqual(samples[-1]["x"], 72.0, places=5)
        self.assertAlmostEqual(samples[-1]["y"], 40.0, places=5)

    def test_invalid_normalized_trajectory_is_rejected(self):
        with self.assertRaises(ValueError):
            simulate_stroke(
                {"trajectory": [[-0.1, 0.5], [0.9, 0.5]]},
                "kaishu",
                size=100,
                margin=10,
            )


if __name__ == "__main__":
    unittest.main()
