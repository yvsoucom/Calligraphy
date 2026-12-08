import unittest

from real_calligraphy.character import build_exemplar_profile, build_exemplar_profiles


def make_glyph(style="kaishu", filename="glyph.svg"):
    return {
        "file": filename,
        "sha256": "a" * 64,
        "viewBox": "0 0 100 100",
        "aggregate_bounds": [0, 0, 100, 100],
        "shape_descriptor": {"aspect_ratio": 1.0, "sampled_point_count": 12},
        "paths": [{"id": "path-a"}],
        "path_shape_features": [{
            "shape_class": "horizontally_elongated",
            "normalized_center": [0.5, 0.2],
            "normalized_bounds": [0.1, 0.1, 0.9, 0.3],
        }],
        "path_spatial_relations": [],
        "source": {
            "character": "龍",
            "style": style,
            "reference_tradition": "test exemplar",
            "filename": filename,
        },
    }


class ExemplarProfileTests(unittest.TestCase):
    def test_profile_separates_observation_from_expert_interpretation(self):
        profile = build_exemplar_profile(make_glyph("kaishu"))
        self.assertEqual(profile["script"], "kaishu")
        self.assertEqual(profile["character"], "龍")
        self.assertEqual(profile["visual_observations"]["path_components"][0]["semantic_identity"], "unassigned")
        self.assertIsNone(profile["visual_observations"]["path_components"][0]["is_brush_stroke"])
        self.assertFalse(profile["inference_boundary"]["svg_path_equals_brush_stroke"])
        self.assertIn("clear entry", " ".join(profile["expert_script_constraints"]["brushwork_emphasis"]))

    def test_all_five_scripts_receive_their_own_expert_constraints(self):
        for style in ("kaishu", "xingshu", "caoshu", "lishu", "zhuanshu"):
            with self.subTest(style=style):
                profile = build_exemplar_profile(make_glyph(style))
                self.assertEqual(profile["script"], style)
                self.assertTrue(profile["expert_script_constraints"]["source_refs"])
                self.assertTrue(profile["brush_action_vocabulary"]["phases"])
                self.assertEqual(profile["inference_boundary"]["stroke_order_inferred"], False)

    def test_alternate_lishu_reference_maps_to_lishu_knowledge_but_keeps_source_identity(self):
        profile = build_exemplar_profile(make_glyph("lishu_alternate", "龍 張遷碑.svg"))
        self.assertEqual(profile["script"], "lishu")
        self.assertEqual(profile["source_metadata"]["style"], "lishu_alternate")
        self.assertEqual(profile["reference_tradition"], "test exemplar")

    def test_collection_builds_five_script_coverage(self):
        report = {
            "glyphs": [
                make_glyph(style, style + ".svg")
                for style in ("kaishu", "xingshu", "caoshu", "lishu", "lishu_alternate", "zhuanshu")
            ]
        }
        collection = build_exemplar_profiles(report)
        self.assertEqual(collection["profile_count"], 6)
        self.assertEqual(collection["coverage"], ["caoshu", "kaishu", "lishu", "xingshu", "zhuanshu"])
        self.assertIn("no_stroke_sequence_claim", collection["validation_status"])

    def test_committed_svg_references_build_all_five_profiles(self):
        from pathlib import Path
        from real_calligraphy.references import analyze_reference_directory
        root = Path(__file__).resolve().parents[1]
        reference_dir = root / "reference_sources" / "commons_long_svg"
        manifest = root / "reference_data" / "龍" / "commons_svg_references.json"
        if not reference_dir.is_dir() or not manifest.is_file():
            self.skipTest("Committed SVG reference set is not present")
        report = analyze_reference_directory(reference_dir, manifest=manifest)
        profiles = build_exemplar_profiles(report)
        self.assertEqual(profiles["profile_count"], 6)
        self.assertEqual(profiles["character"], "龍")
        self.assertEqual(profiles["coverage"], ["caoshu", "kaishu", "lishu", "xingshu", "zhuanshu"])
        for profile in profiles["profiles"]:
            self.assertFalse(profile["inference_boundary"]["svg_path_equals_brush_stroke"])

    def test_unknown_style_fails_explicitly(self):
        with self.assertRaisesRegex(ValueError, "no supported script style"):
            build_exemplar_profile(make_glyph("unknown"))


if __name__ == "__main__":
    unittest.main()
