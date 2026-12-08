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

    def test_arc_is_reported_as_partial_support(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "arc.svg"
            path.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg">'
                '<path d="M 0 0 A 10 10 0 0 1 20 20"/>'
                '</svg>',
                encoding="utf-8",
            )
            result = analyze_svg_glyph(path)
            self.assertIn("A", result["unsupported_path_commands"])
            self.assertTrue(result["analysis_limits"]["svg_arcs_approximated_as_endpoint_only"])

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
