import unittest

from real_calligraphy.character import analyze_character, list_known_characters
from real_calligraphy.execution import simulate_brush_dynamics


class CharacterAnalysisTests(unittest.TestCase):
    def test_long_character_analyzed_without_manual_stroke_input(self):
        result = analyze_character("龍", "kaishu", tradition="唐楷")
        self.assertEqual(result["unicode"], "U+9F8D")
        self.assertEqual(result["stroke_count"], 16)
        self.assertEqual(len(result["semantic_document"]["strokes"]), 16)
        self.assertFalse(result["geometry_supplied_by_author"])
        self.assertEqual(result["rendering_status"], "semantic_analysis_ready_for_execution")

    def test_character_analysis_flows_into_brush_simulation(self):
        analysis = analyze_character("龍", "kaishu", tradition="唐楷")
        simulation = simulate_brush_dynamics(analysis["semantic_document"])
        self.assertEqual(simulation["character"], "龍")
        self.assertEqual(len(simulation["strokes"]), 16)
        self.assertFalse(simulation["image_rendered"])

    def test_unknown_character_is_not_guessed(self):
        with self.assertRaisesRegex(KeyError, "No reviewed character knowledge record"):
            analyze_character("永", "kaishu")

    def test_kaishu_stroke_order_is_not_reused_for_other_scripts(self):
        with self.assertRaisesRegex(ValueError, "will not be reused"):
            analyze_character("龍", "xingshu")

    def test_known_character_registry(self):
        self.assertIn("龍", list_known_characters())


if __name__ == "__main__":
    unittest.main()
