import unittest
import xml.etree.ElementTree as ET

from real_calligraphy.character.analyzer import analyze_character
from real_calligraphy.execution.renderer import render_brush_svg


class ProceduralBrushRendererTests(unittest.TestCase):
    def test_svg_is_well_formed_and_marks_match_semantic_strokes(self):
        document = analyze_character("龍", "kaishu", tradition="唐楷")["semantic_document"]
        result = render_brush_svg(document, seed=23)
        root = ET.fromstring(result["svg"])
        self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
        self.assertEqual(result["stroke_mark_count"], len(document["strokes"]))
        self.assertEqual(len(root.findall("{http://www.w3.org/2000/svg}path")),
                         len(document["strokes"]))
        self.assertFalse(result["reference_geometry_used"])
        self.assertEqual(result["renderer_version"], "procedural-brush-svg-0.6")
        self.assertEqual(result["pressure_model"], "entry_body_turn_exit_width_modulation_with_curvature_response")
        self.assertEqual(result["ink_model"], "path_aligned_wash_with_local_turn_pooling")
        self.assertEqual(result["visual_status"],
                         "exploratory_brush_mark_study_not_character_faithful_reconstruction")

    def test_topology_render_includes_ink_wash_and_pressure_profile(self):
        document = analyze_character("明", "kaishu")["semantic_document"]
        result = render_brush_svg(document, seed=31)
        self.assertIn("<linearGradient", result["svg"])
        self.assertIn('fill="url(#ink-wash-', result["svg"])
        self.assertIn('gradientUnits="userSpaceOnUse"', result["svg"])
        self.assertIn("<radialGradient", result["svg"])
        self.assertIn("<ellipse", result["svg"])
        self.assertEqual(result["pressure_model"], "entry_body_turn_exit_width_modulation_with_curvature_response")
        self.assertEqual(result["pressure_model"], "entry_body_turn_exit_width_modulation_with_curvature_response")
        self.assertEqual(result["turn_treatment"], "square_pause")

    def test_seed_reproducibility_and_variation(self):
        document = analyze_character("龍", "kaishu", tradition="唐楷")["semantic_document"]
        first = render_brush_svg(document, seed=1)["svg"]
        same = render_brush_svg(document, seed=1)["svg"]
        different = render_brush_svg(document, seed=2)["svg"]
        self.assertEqual(first, same)
        self.assertNotEqual(first, different)

    def test_five_scripts_have_distinct_profiles(self):
        document = analyze_character("龍", "kaishu", tradition="唐楷")["semantic_document"]
        kaishu = render_brush_svg(document, seed=3)["svg"]
        for style in ("xingshu", "caoshu", "lishu", "zhuanshu"):
            altered = dict(document, style=style)
            result = render_brush_svg(altered, seed=3)
            self.assertNotEqual(kaishu, result["svg"])
            self.assertTrue(result["turn_treatment"])


    def test_he_shaoji_master_profile_is_applied_only_to_lishu(self):
        document = analyze_character("明", "kaishu")["semantic_document"]
        document = dict(document, style="lishu")
        baseline = render_brush_svg(document, seed=23)
        master = render_brush_svg(
            document, seed=23, master_profile_id="he_shaoji_kong_zhou"
        )
        self.assertNotEqual(baseline["svg"], master["svg"])
        self.assertEqual(master["master_profile_benchmark_id"],
                         "lishu_he_shaoji_kong_zhou_stele_1860")
        self.assertEqual(master["renderer_version"], "procedural-brush-svg-0.7")
        self.assertFalse(master["reference_geometry_used"])
        self.assertIn("experimental visual hypothesis", " ".join(master["limitations"]))

    def test_master_profile_rejects_wrong_script_and_unknown_id(self):
        document = analyze_character("明", "kaishu")["semantic_document"]
        with self.assertRaises(ValueError):
            render_brush_svg(document, master_profile_id="he_shaoji_kong_zhou")
        document = dict(document, style="lishu")
        with self.assertRaises(ValueError):
            render_brush_svg(document, master_profile_id="unknown_master")


    def test_he_shaoji_men_lishu_uses_double_door_topology(self):
        from real_calligraphy.character.pipeline import analyze_character_evidence
        evidence = analyze_character_evidence("門", "lishu")
        self.assertTrue(evidence["simulation_ready"])
        document = evidence["analysis"]["semantic_document"]
        result = render_brush_svg(
            document, seed=42, master_profile_id="he_shaoji_kong_zhou"
        )
        root = ET.fromstring(result["svg"])
        self.assertEqual(result["stroke_mark_count"], 8)
        self.assertEqual(result["layout_method"],
                         "topology_constrained_character_layout")
        self.assertEqual(result["visual_status"],
                         "topology_constrained_exploratory_rendering")
        self.assertEqual(len(root.findall("{http://www.w3.org/2000/svg}path")), 8)
        self.assertFalse(result["reference_geometry_used"])


    def test_master_profile_overrides_are_bounded(self):
        document = analyze_character("明", "kaishu")["semantic_document"]
        document = dict(document, style="lishu")
        with self.assertRaises(ValueError):
            render_brush_svg(
                document, master_profile_id="he_shaoji_kong_zhou",
                master_profile_overrides={"width": 2.0},
            )
        with self.assertRaises(ValueError):
            render_brush_svg(
                document, master_profile_id="he_shaoji_kong_zhou",
                master_profile_overrides={"unreviewed_parameter": 0.5},
            )

    def test_invalid_color_rejected(self):
        document = analyze_character("龍", "kaishu", tradition="唐楷")["semantic_document"]
        with self.assertRaises(ValueError):
            render_brush_svg(document, ink="black")


if __name__ == "__main__":
    unittest.main()
