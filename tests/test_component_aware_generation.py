import unittest

from real_calligraphy.character import analyze_character
from real_calligraphy.execution.renderer import render_brush_svg
from real_calligraphy.generation import generate_character
from real_calligraphy.relational_layout import compile_procedural_layout


class ComponentAwareGenerationTests(unittest.TestCase):
    def test_ming_has_source_backed_left_right_component_sequence(self):
        result = analyze_character("明", "kaishu")
        document = result["semantic_document"]
        self.assertEqual(result["stroke_count"], 8)
        self.assertEqual(
            document["structure"]["structure_type"],
            "left_right",
        )
        self.assertEqual(
            [component["label"] for component in document["structure"]["components"]],
            ["日", "月"],
        )
        self.assertEqual(
            [stroke["component_id"] for stroke in document["strokes"]],
            ["日"] * 4 + ["月"] * 4,
        )

    def test_layout_respects_component_order_and_topological_roles(self):
        document = analyze_character("明", "kaishu")["semantic_document"]
        layout = compile_procedural_layout(document)
        self.assertEqual(
            layout["layout_status"],
            "relational_layout_from_explicit_component_links",
        )
        self.assertEqual(layout["layout_detail"], "component_and_topological_role_layout")
        left_x = [
            item["x"] for item in layout["placements"]
            if item["component_id"] == "日"
        ]
        right_x = [
            item["x"] for item in layout["placements"]
            if item["component_id"] == "月"
        ]
        self.assertLess(max(left_x), min(right_x))
        self.assertFalse(layout["reference_geometry_used"])
        self.assertFalse(layout["author_coordinates_required"])

    def test_render_preserves_eight_semantic_strokes(self):
        document = analyze_character("明", "kaishu")["semantic_document"]
        result = render_brush_svg(document, seed=13)
        self.assertEqual(result["stroke_mark_count"], 8)
        self.assertEqual(
            result["layout_method"],
            "relational_layout_from_explicit_component_links",
        )
        self.assertFalse(result["reference_geometry_used"])
        self.assertEqual(
            result["visual_status"],
            "exploratory_brush_mark_study_not_character_faithful_reconstruction",
        )

    def test_end_to_end_generation_uses_component_aware_semantics(self):
        result = generate_character("明", "kaishu", seed=23, render=True)
        self.assertEqual(
            result["generation_status"],
            "knowledge_driven_execution_simulated",
        )
        self.assertEqual(len(result["semantic_document"]["strokes"]), 8)
        self.assertEqual(result["structure_plan"]["structural_relation"], "left_right")
        self.assertEqual(
            result["visual_rendering"]["layout_plan"]["layout_detail"],
            "component_and_topological_role_layout",
        )
        self.assertFalse(result["generation_policy"]["reference_geometry_used"])

    def test_other_scripts_are_not_filled_from_kaishu(self):
        with self.assertRaises(ValueError):
            analyze_character("明", "xingshu")


if __name__ == "__main__":
    unittest.main()
