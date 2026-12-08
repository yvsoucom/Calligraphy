import unittest

from real_calligraphy.semantic import (
    compile_execution_plan,
    make_semantic_document,
    validate_semantic_document,
)


class SemanticNotationTests(unittest.TestCase):
    def test_document_needs_no_grid_or_trajectory(self):
        document = make_semantic_document(
            "十",
            "kaishu",
            [
                {"stroke_type": "横", "role": "主笔",
                 "brushwork": {"entry": "藏锋", "travel": "中锋行笔", "exit": "回锋"}},
                {"stroke_type": "竖", "role": "supporting",
                 "brushwork": {"travel": "中锋行笔", "exit": "提笔出锋"}},
            ],
            tradition="唐楷",
            structure={"relationship": "横竖相交", "balance": "稳定而有变化"},
        )
        validate_semantic_document(document)
        self.assertNotIn("trajectory", document["strokes"][0])
        self.assertNotIn("coordinates", document["strokes"][0])

    def test_compilation_produces_guidance_not_fake_geometry(self):
        document = make_semantic_document(
            "十", "kaishu",
            [{"stroke_type": "横", "brushwork": {"entry": "藏锋"}}],
            tradition="唐楷",
        )
        plan = compile_execution_plan(document)
        self.assertFalse(plan["geometry_required_from_author"])
        self.assertEqual(plan["rendering_status"], "execution_plan_only")
        self.assertEqual(
            plan["operations"][0]["geometry_status"],
            "to_be_inferred_by_execution_backend",
        )
        self.assertTrue(plan["operations"][0]["expert_guidance"]["source_refs"])

    def test_rejects_coordinates_in_semantic_record(self):
        with self.assertRaisesRegex(ValueError, "must remain semantic"):
            make_semantic_document(
                "一", "kaishu",
                [{"stroke_type": "横", "trajectory": [[0, 0], [1, 1]]}],
            )

    def test_rejects_unknown_style(self):
        with self.assertRaises(ValueError):
            make_semantic_document("一", "unknown", [{"stroke_type": "横"}])


if __name__ == "__main__":
    unittest.main()
