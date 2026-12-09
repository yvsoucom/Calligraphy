import unittest

from real_calligraphy.generation import generate_character


class KnowledgeDrivenGenerationTests(unittest.TestCase):
    def test_reviewed_kaishu_character_runs_full_pipeline(self):
        result = generate_character("龍", "kaishu", tradition="唐楷", seed=17)
        self.assertEqual(result["generation_status"],
                         "knowledge_driven_execution_simulated")
        self.assertEqual(len(result["semantic_document"]["strokes"]), 16)
        self.assertEqual(result["structure_plan"]["structural_relation"], "single_block")
        self.assertTrue(result["generation_policy"]["semantic_knowledge_drives_generation"])
        self.assertFalse(result["generation_policy"]["reference_geometry_used"])
        self.assertEqual(result["artistic_execution"]["artistic_variation"]["seed"], 17)

    def test_other_script_does_not_reuse_kaishu_sequence(self):
        result = generate_character("龍", "xingshu")
        self.assertEqual(result["generation_status"],
                         "blocked_insufficient_script_specific_semantic_evidence")
        self.assertIsNone(result["artistic_execution"])
        self.assertFalse(result["generation_policy"]["unverified_script_sequence_reused"])

    def test_provider_can_supply_script_specific_source_backed_record(self):
        def provider(character, style):
            if character != "永" or style != "lishu":
                return None
            return {
                "stroke_sequence": [
                    ("横", "principal", "horizontal_main"),
                    ("竖", "supporting", "vertical_support"),
                ],
                "sources": [{"title": "Reviewed clerical model", "url": "https://example.org/model"}],
                "structure": {
                    "structure_type": "single_block",
                    "components": [],
                    "analysis_status": "human_reviewed_test_fixture",
                },
            }

        result = generate_character("永", "lishu", knowledge_provider=provider)
        self.assertEqual(result["generation_status"],
                         "knowledge_driven_execution_simulated")
        self.assertEqual(result["semantic_document"]["style"], "lishu")
        self.assertEqual(len(result["artistic_execution"]["strokes"]), 2)


    def test_he_shaoji_men_lishu_has_explicit_script_specific_knowledge(self):
        result = generate_character(
            "門", "lishu", tradition="Han clerical-script convention",
            seed=42, render=True,
            master_profile_id="he_shaoji_kong_zhou",
        )
        self.assertEqual(result["generation_status"],
                         "knowledge_driven_execution_simulated")
        self.assertEqual(len(result["semantic_document"]["strokes"]), 8)
        self.assertEqual(result["semantic_document"]["style"], "lishu")
        self.assertEqual(result["evidence_status"],
                         "canonical_eight_stroke_order_and_general_lishu_brush_conventions_source_documented; He_Shaoji_specific_sequence_and_role_annotations_unverified")
        self.assertEqual(result["visual_rendering"]["master_profile_id"],
                         "he_shaoji_kong_zhou")
        self.assertFalse(result["visual_rendering"]["reference_geometry_used"])
        self.assertEqual(result["visual_rendering"]["layout_method"],
                         "topology_constrained_character_layout")

    def test_he_shaoji_men_does_not_claim_other_script_knowledge(self):
        result = generate_character("門", "kaishu")
        self.assertEqual(result["generation_status"],
                         "blocked_insufficient_script_specific_semantic_evidence")

    def test_same_seed_is_reproducible(self):
        first = generate_character("龍", "kaishu", seed=99)
        second = generate_character("龍", "kaishu", seed=99)
        self.assertEqual(first["artistic_execution"], second["artistic_execution"])

    def test_optional_visual_rendering_returns_procedural_svg(self):
        result = generate_character("龍", "kaishu", seed=7, render=True)
        visual = result["visual_rendering"]
        self.assertEqual(visual["format"], "svg")
        self.assertIn("<svg", visual["svg"])
        self.assertFalse(visual["reference_geometry_used"])
        self.assertIn("exploratory_brush_mark_study", result["rendering_status"])

    def test_geometry_provider_is_not_part_of_generation_api(self):
        self.assertNotIn("geometry_provider", generate_character.__annotations__)


if __name__ == "__main__":
    unittest.main()
