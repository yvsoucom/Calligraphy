import unittest

from real_calligraphy.character.stroke_classifier import classify_moe_stroke_geometry


def track(*points):
    return [{"x": x, "y": y} for x, y in points]


class MOEStrokeClassifierTests(unittest.TestCase):
    def test_classifies_basic_directions_from_track_geometry(self):
        geometry = {
            "character": "測",
            "strokes": [
                {"stroke_index": 1, "track": track((0, 0), (10, 1))},
                {"stroke_index": 2, "track": track((0, 0), (1, 10))},
                {"stroke_index": 3, "track": track((10, 0), (5, 10))},
                {"stroke_index": 4, "track": track((0, 0), (5, 10))},
            ],
        }
        result = classify_moe_stroke_geometry(geometry)
        self.assertEqual([s["stroke_type"] for s in result["strokes"]], ["横", "竖", "撇", "捺"])
        self.assertTrue(all(s["stroke_type_status"] == "provisional_geometry_hypothesis"
                            for s in result["strokes"]))
        self.assertFalse(result["simulation_ready"])

    def test_detects_turns_and_short_relative_dots(self):
        geometry = {
            "character": "測",
            "strokes": [
                {"stroke_index": 1, "track": track((0, 0), (10, 0), (10, 10))},
                {"stroke_index": 2, "track": track((0, 0), (20, 0))},
                {"stroke_index": 3, "track": track((0, 0), (1, 1))},
            ],
        }
        result = classify_moe_stroke_geometry(geometry)
        self.assertEqual(result["strokes"][0]["stroke_type"], "折")
        self.assertEqual(result["strokes"][2]["stroke_type"], "点")
        self.assertEqual(result["stroke_type_status"],
                         "provisional_geometry_hypotheses_require_expert_review")

    def test_uncertain_geometry_stays_unclassified(self):
        geometry = {
            "character": "測",
            "strokes": [{"stroke_index": 1, "track": track((0, 0), (5, 5), (0, 8), (4, 4))}],
        }
        result = classify_moe_stroke_geometry(geometry)
        self.assertIsNone(result["strokes"][0]["stroke_type"])
        self.assertEqual(result["strokes"][0]["stroke_type_confidence"], 0.0)

    def test_does_not_mutate_source_geometry(self):
        geometry = {
            "character": "一",
            "strokes": [{"stroke_index": 1, "track": track((0, 0), (10, 0))}],
        }
        result = classify_moe_stroke_geometry(geometry)
        self.assertNotIn("stroke_type", geometry["strokes"][0])
        self.assertEqual(result["strokes"][0]["stroke_type"], "横")

    def test_rejects_empty_geometry(self):
        with self.assertRaisesRegex(ValueError, "non-empty strokes"):
            classify_moe_stroke_geometry({"character": "一", "strokes": []})


if __name__ == "__main__":
    unittest.main()
