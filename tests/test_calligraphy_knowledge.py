import unittest

from real_calligraphy.knowledge import (
    SCRIPT_KNOWLEDGE,
    build_execution_guidance,
    get_brushwork_knowledge,
    get_script_knowledge,
    list_knowledge_sources,
    get_stroke_variants,
)


class CalligraphyKnowledgeTests(unittest.TestCase):
    def test_five_script_families_have_distinct_knowledge(self):
        self.assertEqual(
            set(SCRIPT_KNOWLEDGE),
            {"zhuanshu", "lishu", "kaishu", "xingshu", "caoshu"},
        )
        for style in SCRIPT_KNOWLEDGE:
            knowledge = get_script_knowledge(style)
            self.assertTrue(knowledge["brushwork_emphasis"])
            self.assertTrue(knowledge["source_refs"])
            self.assertEqual(
                knowledge["validation_status"],
                "documented_general_knowledge_requires_model_specific_validation",
            )

    def test_guidance_is_qualitative_and_does_not_require_geometry(self):
        for style in SCRIPT_KNOWLEDGE:
            guidance = build_execution_guidance(style, "heng")
            self.assertFalse(guidance["geometry_generated"])
            self.assertEqual(
                guidance["validation_status"],
                "knowledge_based_guidance_not_exemplar_validated",
            )
            self.assertTrue(guidance["movement_phases"])
            self.assertTrue(guidance["source_refs"])

    def test_running_and_cursive_connection_rules_are_not_identical_to_regular(self):
        regular = build_execution_guidance("kaishu")
        running = build_execution_guidance("xingshu")
        cursive = build_execution_guidance("caoshu")
        self.assertIn("do not invent ligatures", regular["connection_policy"])
        self.assertIn("explicitly", running["connection_policy"])
        self.assertIn("only when", cursive["connection_policy"])

    def test_brushwork_vocabulary_contains_core_actions(self):
        brushwork = get_brushwork_knowledge()
        terms = {item["term"] for item in brushwork["brush_control"]}
        self.assertTrue({"中锋", "侧锋", "藏锋", "露锋", "提按"} <= terms)

    def test_sources_are_traceable(self):
        sources = list_knowledge_sources()
        self.assertIn("smithsonian_calligraphic_arts", sources)
        self.assertTrue(all(item["url"].startswith("https://") for item in sources.values()))

    def test_documented_stroke_variants_are_available_without_geometry(self):
        variants = get_stroke_variants("竖")
        names = {item["name_zh"] for item in variants}
        self.assertTrue({"垂露竖", "悬针竖"} <= names)
        self.assertTrue(all(item["source_refs"] for item in variants))

    def test_tradition_specific_guidance_can_be_selected(self):
        guidance = build_execution_guidance("kaishu", tradition="唐楷")
        self.assertEqual(guidance["tradition"], "唐楷")
        self.assertTrue(guidance["tradition_notes"])
        with self.assertRaises(KeyError):
            build_execution_guidance("kaishu", tradition="invented-style")

    def test_unknown_script_is_rejected(self):
        with self.assertRaises(KeyError):
            get_script_knowledge("unknown")


if __name__ == "__main__":
    unittest.main()
