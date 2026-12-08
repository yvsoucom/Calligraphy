import unittest

from real_calligraphy.references import inspect_svg_bytes


class SvgInspectorTests(unittest.TestCase):
    def test_reports_vector_path_metadata_without_claiming_brush_actions(self):
        svg = b"""<svg xmlns="http://www.w3.org/2000/svg" width="300px" height="300px" viewBox="0 0 300 300">
        <path d="M 10 10 L 100 100 Q 120 130 140 100 Z" fill="#000"/>
        </svg>"""
        result = inspect_svg_bytes(svg)
        self.assertTrue(result["valid_svg_xml"])
        self.assertEqual(result["width"], 300.0)
        self.assertEqual(result["viewBox_numbers"], [0.0, 0.0, 300.0, 300.0])
        self.assertEqual(result["path_count"], 1)
        self.assertEqual(result["paths"][0]["command_histogram"], {"L": 1, "M": 1, "Q": 1, "Z": 1})
        self.assertFalse(result["interpretation"]["brush_trajectory_inferred"])
        self.assertFalse(result["interpretation"]["stroke_order_inferred"])

    def test_rejects_non_svg_xml(self):
        with self.assertRaisesRegex(ValueError, "root element"):
            inspect_svg_bytes(b"<html/>")

    def test_rejects_dtd_and_entity_declarations(self):
        payload = b'<!DOCTYPE svg [<!ENTITY x "boom">]><svg>&x;</svg>'
        with self.assertRaisesRegex(ValueError, "DTD/entity"):
            inspect_svg_bytes(payload)

    def test_accepts_svg_with_no_path_elements(self):
        result = inspect_svg_bytes(b'<svg xmlns="http://www.w3.org/2000/svg"/>')
        self.assertEqual(result["path_count"], 0)


if __name__ == "__main__":
    unittest.main()
