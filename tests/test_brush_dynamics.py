import unittest

from real_calligraphy.execution import simulate_brush_dynamics
from real_calligraphy.semantic import make_semantic_document


class BrushDynamicsTests(unittest.TestCase):
    def test_simulates_action_states_without_author_geometry(self):
        document = make_semantic_document(
            "十", "kaishu",
            [
                {"stroke_type": "横", "role": "principal_horizontal"},
                {"stroke_type": "竖", "role": "principal_vertical"},
            ],
            tradition="唐楷",
        )
        result = simulate_brush_dynamics(document)
        self.assertFalse(result["geometry_required_from_author"])
        self.assertFalse(result["coordinates_generated"])
        self.assertFalse(result["image_rendered"])
        self.assertEqual(len(result["strokes"]), 2)
        first = result["strokes"][0]["events"]
        self.assertEqual(first[0]["phase"], "prepare")
        self.assertEqual(first[1]["phase"], "entry")
        self.assertTrue(first[1]["brush_contact"])
        self.assertEqual(result["calibration_status"],
                         "qualitative_knowledge_model_not_empirically_calibrated")

    def test_running_script_respects_connection_semantics(self):
        doc = make_semantic_document(
            "人", "xingshu",
            [{"stroke_type": "撇", "connection": "implied"}],
        )
        result = simulate_brush_dynamics(doc)
        travel = next(x for x in result["strokes"][0]["events"] if x["phase"] == "travel")
        self.assertEqual(travel["connection_intent"], "implied")
        self.assertEqual(result["script_dynamics"]["tempo"], "flowing")

    def test_explicit_brushwork_overrides_derived_pressure(self):
        doc = make_semantic_document(
            "十", "kaishu",
            [{"stroke_type": "横", "brushwork": {"travel": "中锋行笔"}}],
            tradition="唐楷",
        )
        result = simulate_brush_dynamics(doc)
        travel = next(x for x in result["strokes"][0]["events"] if x["phase"] == "travel")
        self.assertEqual(travel["pressure_state"], "中锋行笔")
        self.assertEqual(travel["source_of_intent"], "author_semantics")


if __name__ == "__main__":
    unittest.main()
