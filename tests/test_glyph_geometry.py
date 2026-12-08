import json
import tempfile
import unittest
from pathlib import Path

from real_calligraphy.references import analyze_svg_glyph, analyze_reference_directory


class GlyphGeometryTests(unittest.TestCase):
    def test_samples_line_and_bezier_geometry(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "glyph.svg"
            path.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                '<path d="M 10 10 L 20 10 Q 30 10 30 20 C 30 30 40 30 40 40 Z"/>'
                '</svg>',
                encoding="utf-8",
            )
            result = analyze_svg_glyph(path)
            self.assertEqual(result["path_count"], 1)
            self.assertEqual(result["aggregate_bounds"], [10.0, 10.0, 40.0, 40.0])
            self.assertFalse(result["analysis_limits"]["brush_strokes_inferred"])
            self.assertFalse(result["analysis_limits"]["stroke_order_inferred"])

    def test_elliptical_arc_is_sampled(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "arc.svg"
            path.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg">'
                '<path d="M 0 0 A 10 10 0 0 1 20 0"/>'
                '</svg>',
                encoding="utf-8",
            )
            result = analyze_svg_glyph(path)
            self.assertNotIn("A", result["unsupported_path_commands"])
            self.assertTrue(result["analysis_limits"]["svg_arcs_sampled"])
            self.assertEqual(result["paths"][0]["metrics"]["sampled_points"], 17)
            self.assertAlmostEqual(result["aggregate_bounds"][3], 0.0, places=5)
            self.assertLess(result["aggregate_bounds"][1], -9.9)

    def test_path_shape_features_and_relations_are_extracted(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "parts.svg"
            path.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg">'
                '<path d="M0 0 L40 0 L40 4 L0 4 Z"/>'
                '<path d="M5 20 L9 20 L9 60 L5 60 Z"/>'
                '</svg>', encoding="utf-8")
            result = analyze_svg_glyph(path)
            self.assertEqual(len(result["path_shape_features"]), 2)
            self.assertEqual(result["path_shape_features"][0]["shape_class"], "horizontally_elongated")
            self.assertEqual(result["path_shape_features"][1]["shape_class"], "vertically_elongated")
            self.assertEqual(len(result["path_spatial_relations"]), 1)
            self.assertEqual(result["path_spatial_relations"][0]["relation"], "primarily_vertical_separation")

    def test_manifest_metadata_is_attached_by_exact_filename(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / "refs"
            folder.mkdir()
            (folder / "glyph.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0 L1 1"/></svg>',
                encoding="utf-8",
            )
            manifest = Path(temp) / "manifest.json"
            manifest.write_text(json.dumps({
                "references": [{"filename": "glyph.svg", "style": "kaishu",
                                "reference_tradition": "test tradition"}]
            }), encoding="utf-8")
            result = analyze_reference_directory(folder, manifest=manifest)
            self.assertEqual(result["glyphs"][0]["source"]["style"], "kaishu")
            self.assertEqual(result["style_groups"]["kaishu"], ["glyph.svg"])
            self.assertEqual(len(result["glyphs"][0]["sha256"]), 64)

    def test_committed_five_script_reference_set_is_analyzable(self):
        root = Path(__file__).resolve().parents[1]
        reference_dir = root / "reference_sources" / "commons_long_svg"
        manifest = root / "reference_data" / "龍" / "commons_svg_references.json"
        if not reference_dir.is_dir() or not manifest.is_file():
            self.skipTest("Committed SVG reference set is not present")
        result = analyze_reference_directory(reference_dir, manifest=manifest)
        self.assertEqual(result["glyph_count"], 6)
        self.assertIn("kaishu", result["style_groups"])
        self.assertIn("xingshu", result["style_groups"])
        self.assertIn("caoshu", result["style_groups"])
        self.assertIn("lishu", result["style_groups"])
        self.assertIn("zhuanshu", result["style_groups"])
        for glyph in result["glyphs"]:
            self.assertEqual(glyph["source"].get("filename"), glyph["file"])
            self.assertGreater(glyph["path_count"], 0)
            self.assertNotIn("MALFORMED", glyph["unsupported_path_commands"])
            self.assertNotIn("UNPARSED_TAIL", glyph["unsupported_path_commands"])
            self.assertEqual(glyph["non_path_graphics_elements"], {})
        self.assertEqual(len(result["pairwise_shape_comparison"]), 15)
        for glyph in result["glyphs"]:
            self.assertGreater(glyph["shape_descriptor"]["comparison_sample_count"], 0)
            self.assertTrue(glyph["normalized_contour_samples"])
            self.assertEqual(len(glyph["path_shape_features"]), glyph["path_count"])
            self.assertEqual(len(glyph["path_spatial_relations"]),
                             glyph["path_count"] * (glyph["path_count"] - 1) // 2)
        for comparison in result["pairwise_shape_comparison"]:
            self.assertIsNotNone(comparison["symmetric_chamfer_distance"])

    def test_directory_analysis_writes_json(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / "refs"
            folder.mkdir()
            (folder / "a.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0 L1 1"/></svg>',
                encoding="utf-8",
            )
            output = Path(temp) / "out" / "report.json"
            result = analyze_reference_directory(folder, output)
            self.assertEqual(result["glyph_count"], 1)
            self.assertEqual(json.loads(output.read_text())["glyph_count"], 1)


if __name__ == "__main__":
    unittest.main()
