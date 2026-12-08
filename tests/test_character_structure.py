import unittest

from real_calligraphy.character.structure import compile_character_structure
from real_calligraphy.semantic import make_semantic_document


class CharacterStructureTests(unittest.TestCase):
    def test_left_right_structure_compiles_relational_constraints(self):
        doc = make_semantic_document(
            "明", "kaishu", [{"stroke_type": "横", "role": "principal"}],
            structure={
                "structure_type": "left_right",
                "components": [
                    {"label": "日", "description": "sun component"},
                    {"label": "月", "description": "moon component"},
                ],
            },
        )
        plan = compile_character_structure(doc)
        self.assertEqual(plan["structural_relation"], "left_right")
        self.assertIn("preserve_inter_component_breathing_space",
                      plan["composition_decisions"])
        self.assertFalse(plan["geometry_used"])
        self.assertFalse(plan["coordinates_generated"])
        self.assertEqual(plan["layout_status"], "qualitative_constraints_ready")

    def test_complex_single_block_does_not_force_decomposition(self):
        doc = make_semantic_document(
            "龍", "kaishu", [{"stroke_type": "竖", "role": "principal"}],
            structure={"structure_type": "complex_single_block", "components": []},
        )
        plan = compile_character_structure(doc)
        self.assertEqual(plan["structural_relation"], "single_block")
        self.assertIn("avoid_forcing_an_unverified_component_decomposition",
                      plan["composition_decisions"])
        self.assertIn("internal_component_analysis", plan["unresolved_requirements"])

    def test_unknown_structure_is_explicitly_unresolved(self):
        doc = make_semantic_document("一", "xingshu", [{"stroke_type": "横"}])
        plan = compile_character_structure(doc)
        self.assertEqual(plan["structural_relation"], "unresolved")
        self.assertEqual(plan["layout_status"],
                         "partial_constraints_requires_more_structural_evidence")

    def test_five_scripts_receive_distinct_decision_profiles(self):
        outputs = []
        for style in ("kaishu", "xingshu", "caoshu", "lishu", "zhuanshu"):
            doc = make_semantic_document(
                "明", style, [{"stroke_type": "横"}],
                structure={"structure_type": "left_right",
                           "components": ["日", "月"]},
            )
            outputs.append(compile_character_structure(doc)["script_decisions"]["priority"])
        self.assertEqual(len(set(outputs)), 5)


if __name__ == "__main__":
    unittest.main()
