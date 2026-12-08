import unittest

from real_calligraphy.character import analyze_character_evidence, analyze_character_batch


class CharacterEvidencePipelineTests(unittest.TestCase):
    def test_documented_character_knowledge_has_priority_over_figure_profile(self):
        figure = {
            "character": "龍", "script": "kaishu",
            "profile_status": "figure_profile",
        }
        result = analyze_character_evidence("龍", "kaishu", exemplar_profiles=[figure])
        self.assertEqual(result["resolution"], "documented_character_knowledge")
        self.assertTrue(result["simulation_ready"])
        self.assertIsNone(result["exemplar_profile"])
        self.assertEqual(len(result["analysis"]["semantic_document"]["strokes"]), 16)

    def test_other_scripts_use_figure_fallback_without_fabricating_sequence(self):
        profile = {
            "character": "龍", "script": "xingshu",
            "profile_status": "visual_profile",
            "inference_boundary": {"stroke_order_inferred": False},
        }
        result = analyze_character_evidence("龍", "xingshu", exemplar_profiles=[profile])
        self.assertEqual(result["resolution"], "reference_figure_fallback")
        self.assertFalse(result["simulation_ready"])
        self.assertIsNone(result["analysis"])
        self.assertFalse(result["stroke_sequence_inferred"])

    def test_unknown_character_reports_insufficient_evidence(self):
        result = analyze_character_evidence("永", "kaishu")
        self.assertEqual(result["resolution"], "insufficient_evidence")
        self.assertFalse(result["simulation_ready"])
        self.assertIsNone(result["analysis"])

    def test_external_documented_record_can_enable_another_script(self):
        records = {
            "永": {
                "unicode": "U+6C38",
                "styles": {
                    "lishu": {
                        "stroke_count": 5,
                        "stroke_sequence": [
                            ("点", "top", "point"),
                            ("横", "upper", "horizontal"),
                            ("竖", "middle", "vertical"),
                            ("撇", "left", "left_fall"),
                            ("捺", "lower", "right_fall"),
                        ],
                        "sources": [{"title": "Reviewed lishu source", "url": "https://example.org/source"}],
                        "evidence_status": "reviewed_documented_sequence",
                    }
                },
            }
        }
        result = analyze_character_evidence("永", "lishu", knowledge_records=records)
        self.assertEqual(result["resolution"], "documented_character_knowledge")
        self.assertEqual(len(result["analysis"]["semantic_document"]["strokes"]), 5)
        self.assertEqual(result["analysis"]["style"], "lishu")

    def test_batch_scales_across_characters_and_all_five_scripts(self):
        batch = analyze_character_batch(["龍", "永"])
        self.assertEqual(batch["character_count"], 2)
        self.assertEqual(batch["result_count"], 10)
        self.assertEqual(batch["requested_styles"], [
            "kaishu", "xingshu", "caoshu", "lishu", "zhuanshu"
        ])
        self.assertEqual(batch["simulation_ready_count"], 1)
        self.assertEqual(batch["unresolved_count"], 9)


    def test_web_knowledge_provider_runs_before_figure_fallback(self):
        calls = []
        def provider(character, style):
            calls.append((character, style))
            return {
                "unicode": "U+6C38",
                "stroke_count": 1,
                "stroke_sequence": [("点", "top", "point")],
                "sources": [{"title": "Authoritative source", "url": "https://example.org/authoritative"}],
                "evidence_status": "source_documented",
            }
        figure = {"character": "永", "script": "lishu", "profile_status": "visual"}
        result = analyze_character_evidence(
            "永", "lishu", knowledge_provider=provider, exemplar_profiles=[figure]
        )
        self.assertEqual(calls, [("永", "lishu")])
        self.assertEqual(result["resolution"], "web_knowledge_provider")
        self.assertTrue(result["simulation_ready"])

    def test_unsourced_web_provider_result_is_not_accepted_as_documented(self):
        figure = {"character": "永", "script": "lishu", "profile_status": "visual"}
        result = analyze_character_evidence(
            "永", "lishu",
            knowledge_provider=lambda character, style: {
                "stroke_sequence": [("点", "top", "point")],
                "sources": [],
            },
            exemplar_profiles=[figure],
        )
        self.assertEqual(result["resolution"], "reference_figure_fallback")


    def test_official_geometry_is_second_tier_before_generic_figure_profile(self):
        geometry = {
            "character": "永",
            "stroke_count": 5,
            "strokes": [{"stroke_index": 1, "outline": [{"type": "M", "x": 1, "y": 2}],
                         "track": [{"x": 1, "y": 2}], "stroke_type": None}],
            "source": {"url": "https://stroke-order.learningweb.moe.edu.tw/dictView.jsp?ID=27704"},
        }
        figure = {"character": "永", "script": "kaishu", "profile_status": "generic_figure"}
        result = analyze_character_evidence(
            "永", "kaishu",
            geometry_provider=lambda character, style: geometry,
            exemplar_profiles=[figure],
        )
        self.assertEqual(result["resolution"], "official_geometry_reference")
        self.assertTrue(result["stroke_order_available"])
        self.assertFalse(result["stroke_type_inferred"])
        self.assertFalse(result["simulation_ready"])
        self.assertEqual(result["reference_geometry"]["stroke_count"], 5)

    def test_mismatched_geometry_provider_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "mismatched or empty"):
            analyze_character_evidence(
                "永", "kaishu",
                geometry_provider=lambda character, style: {
                    "character": "龍", "strokes": [{"stroke_index": 1}],
                },
            )

    def test_rejects_multiple_codepoints(self):
        with self.assertRaisesRegex(ValueError, "one Unicode code point"):
            analyze_character_evidence("龍永", "kaishu")


if __name__ == "__main__":
    unittest.main()
