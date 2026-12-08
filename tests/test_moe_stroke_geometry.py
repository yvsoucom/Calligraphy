import unittest

from real_calligraphy.character.moe_stroke import (
    character_page_url,
    extract_inline_stroke_xml,
    parse_moe_stroke_xml,
)


class MOEStrokeGeometryTests(unittest.TestCase):
    XML = (
        '<Word unicode="永">'
        '<Stroke><Outline>'
        '<MoveTo x="10" y="12"/><LineTo x="20" y="22"/>'
        '<QuadTo x1="21" y1="23" x2="25" y2="28"/>'
        '<CubicTo x1="26" y1="29" x2="27" y2="30" x3="31" y3="34"/>'
        '</Outline><Track>'
        '<MoveTo x="10" y="12" size="3"/><MoveTo x="20" y="22" size="4"/>'
        '</Track></Stroke>'
        '<Stroke><Outline><MoveTo x="40" y="10"/><LineTo x="40" y="30"/></Outline>'
        '<Track><MoveTo x="40" y="10"/><MoveTo x="40" y="30"/></Track></Stroke>'
        '</Word>'
    )

    def test_character_url_uses_decimal_unicode_codepoint(self):
        self.assertEqual(
            character_page_url("永"),
            "https://stroke-order.learningweb.moe.edu.tw/dictView.jsp?ID=27704",
        )

    def test_extracts_inline_xml_and_checks_character(self):
        html = 'var xml[27704]="' + self.XML.replace('"', '\\"') + '";'
        self.assertEqual(extract_inline_stroke_xml(html, "永"), self.XML)
        self.assertIsNone(extract_inline_stroke_xml("var xml[1]=\"x\";", "永"))

    def test_parses_ordered_outlines_and_track_points(self):
        result = parse_moe_stroke_xml(self.XML, "永")
        self.assertEqual(result["stroke_count"], 2)
        self.assertEqual(result["stroke_order_status"], "official_MOE_ordered_animation_data")
        self.assertEqual(result["stroke_type_status"], "requires_expert_taxonomy_mapping")
        self.assertEqual(result["strokes"][0]["outline"][2]["type"], "Q")
        self.assertEqual(result["strokes"][0]["outline"][3]["type"], "C")
        self.assertEqual(result["strokes"][0]["track"][0]["size"], 3.0)
        self.assertIsNone(result["strokes"][0]["stroke_type"])

    def test_rejects_unicode_mismatch_and_incomplete_stroke(self):
        with self.assertRaisesRegex(ValueError, "does not match"):
            parse_moe_stroke_xml(self.XML, "龍")
        malformed = '<Word unicode="永"><Stroke><Outline/></Stroke></Word>'
        with self.assertRaisesRegex(ValueError, "missing Outline or Track"):
            parse_moe_stroke_xml(malformed, "永")


if __name__ == "__main__":
    unittest.main()
