import unittest

from real_calligraphy.relational_layout import compile_procedural_layout
from real_calligraphy.semantic import make_semantic_document


class RelationalProceduralLayoutTests(unittest.TestCase):
    def test_semantic_roles_create_distinct_relative_regions(self):
        document = make_semantic_document(
            "龍", "kaishu",
            [
                {"stroke_type": "竖", "role": "upper_structure"},
                {"stroke_type": "撇", "role": "left_upper_detail"},
                {"stroke_type": "横", "role": "right_structure"},
                {"stroke_type": "横", "role": "lower_structure"},
            ],
            structure={
                "structure_type": "complex_single_block",
                "components": ["upper", "middle", "lower"],
            },
        )
        plan = compile_procedural_layout(document)
        upper, left, right, lower = plan["placements"]
        self.assertLess(left["x"], right["x"])
        self.assertLess(upper["y"], lower["y"])
        self.assertEqual(plan["layout_status"], "provisional_layout_from_semantic_role_regions")
        self.assertFalse(plan["reference_geometry_used"])
        self.assertFalse(plan["author_coordinates_required"])

    def test_left_right_layout_requires_explicit_stroke_component_links(self):
        document = make_semantic_document(
            "明", "kaishu",
            [
                {"stroke_type": "横", "role": "principal", "component_id": "日"},
                {"stroke_type": "竖", "role": "supporting", "component_id": "月"},
            ],
            structure={
                "structure_type": "left_right",
                "components": [{"label": "日"}, {"label": "月"}],
            },
        )
        plan = compile_procedural_layout(document)
        self.assertEqual(plan["layout_status"], "relational_layout_from_explicit_component_links")
        self.assertLess(plan["placements"][0]["x"], plan["placements"][1]["x"])

    def test_missing_spatial_evidence_is_marked_low_confidence(self):
        document = make_semantic_document(
            "一", "kaishu", [{"stroke_type": "横", "role": "unspecified"}]
        )
        plan = compile_procedural_layout(document)
        self.assertEqual(plan["layout_status"], "partial_layout_with_explicit_uncertainty")
        self.assertEqual(plan["placements"][0]["confidence"], "very_low")
        self.assertIn("stroke_1_placement", plan["unresolved_requirements"])


if __name__ == "__main__":
    unittest.main()
