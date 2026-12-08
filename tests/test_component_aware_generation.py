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
        self.assertEqual(document["structure"]["structure_type"], "left_right")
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
        self.assertEqual(layout["layout_status"], "topology_constrained_component_layout")
        self.assertEqual(layout["layout_detail"], "component_topology_paths")
        self.assertEqual(
            [item["component_id"] for item in layout["placements"]],
            ["日"] * 4 + ["月"] * 4,
        )
        self.assertEqual(layout["topology_resolved_count"], 8)
        self.assertTrue(all("endpoint_connections" in item for item in layout["placements"]))
        self.assertFalse(layout["reference_geometry_used"])
        self.assertFalse(layout["author_coordinates_required"])

    def test_component_strokes_obey_enclosure_and_hook_relations(self):
        document = analyze_character("明", "kaishu")["semantic_document"]
        layout = compile_procedural_layout(document)
        paths = layout["placements"]
        sun_left, sun_turn, sun_middle, sun_bottom = [p["path_commands"] for p in paths[:4]]
        self.assertEqual(sun_left[0][1], sun_turn[0][1])
        self.assertEqual(sun_left[1][1], sun_bottom[0][1])
        self.assertEqual(sun_turn[2][1], sun_bottom[1][1])
        self.assertEqual(paths[0]["endpoint_connections"], (True, True))
        self.assertEqual(paths[2]["endpoint_connections"], (True, True))
        moon_left, moon_hook, moon_upper, moon_lower = [p["path_commands"] for p in paths[4:]]
        self.assertEqual(moon_left[0][1], moon_hook[0][1])
        self.assertAlmostEqual(moon_upper[0][1][0], 0.64405616, places=6)
        self.assertAlmostEqual(moon_lower[0][1][0], 0.61937554, places=6)
        self.assertAlmostEqual(moon_upper[1][1][0], 0.882, places=6)
        self.assertAlmostEqual(moon_lower[1][1][0], 0.882, places=6)
        self.assertEqual(moon_hook[-1][0], "Q")
        self.assertLess(moon_hook[-1][1][-2], moon_hook[-2][1][0])
        self.assertEqual(paths[4]["endpoint_connections"], (True, False))
        self.assertEqual(paths[5]["endpoint_connections"], (True, False))

    def test_renderer_uses_variable_width_brush_footprints(self):
        document = analyze_character("明", "kaishu")["semantic_document"]
        result = render_brush_svg(document, seed=13)
        self.assertEqual(result["stroke_mark_count"], 8)
        self.assertEqual(result["layout_method"], "topology_constrained_component_layout")
        self.assertEqual(result["brush_model"], "qualitative_pressure_modulated_brush_with_ink_wash")
        self.assertEqual(result["pressure_model"], "entry_body_turn_exit_width_modulation_with_curvature_response")
        self.assertEqual(result["ink_model"], "path_aligned_wash_with_local_turn_pooling")
        self.assertIn("<linearGradient", result["svg"])
        self.assertIn("<radialGradient", result["svg"])
        self.assertIn("<ellipse", result["svg"])
        self.assertIn('fill="#17130f"', result["svg"])
        self.assertNotIn('stroke-linecap="round"', result["svg"])
        self.assertEqual(result["svg"].count("<circle"), 10)
        self.assertFalse(result["reference_geometry_used"])
        self.assertEqual(result["visual_status"], "topology_constrained_exploratory_rendering")

    def test_end_to_end_generation_uses_component_aware_semantics(self):
        result = generate_character("明", "kaishu", seed=23, render=True)
        self.assertEqual(result["generation_status"], "knowledge_driven_execution_simulated")
        self.assertEqual(len(result["semantic_document"]["strokes"]), 8)
        self.assertEqual(result["structure_plan"]["structural_relation"], "left_right")
        self.assertEqual(result["visual_rendering"]["layout_plan"]["layout_detail"], "component_topology_paths")
        self.assertFalse(result["generation_policy"]["reference_geometry_used"])

    def test_other_scripts_are_not_filled_from_kaishu(self):
        with self.assertRaises(ValueError):
            analyze_character("明", "xingshu")


if __name__ == "__main__":
    unittest.main()
