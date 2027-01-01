import unittest
from layer1_intelligence.knowledge.importers.import_gf0023_2020_stroke_sequences import (parse_page, parse_bbox_page, expected_text_rows_for_page, select_ocr_pages)

class GF0023HybridParserTests(unittest.TestCase):

    def test_bbox_parser_separates_two_side_by_side_tables(self):
        words = [
            ("汉字",10,2,30,8), ("匕",10,10,20,20), ("2画",10,22,28,32), ("丿",150,10,160,20),
            ("匕",150,22,160,32), ("3",150,40,158,50), ("5",170,40,178,50),
            ("0013",350,40,380,50), ("05315",420,40,460,50),
            ("人",510,10,520,20), ("2画",510,22,528,32), ("丿",650,10,660,20),
            ("人",650,22,660,32), ("3",650,40,658,50), ("4",670,40,678,50),
            ("0010",850,40,880,50), ("04EBA",920,40,960,50),
        ]
        xml = '<page width="1000" height="100"><flow><block><line>'
        xml += ''.join(f'<word xMin="{x0}" yMin="{y0}" xMax="{x1}" yMax="{y1}">{text}</word>'
                       for text,x0,y0,x1,y1 in words)
        xml += '</line></block></flow></page>'
        rows = parse_bbox_page(xml, 9)
        self.assertEqual({r["glyph"] for r in rows}, {"匕", "人"})
        self.assertEqual({r["unicode_codepoint"] for r in rows}, {"U+5315", "U+4EBA"})
        by_glyph = {r["glyph"]: r["sequence_codes"] for r in rows}
        self.assertEqual(by_glyph["匕"], [3, 5])
        self.assertEqual(by_glyph["人"], [3, 4])


    def test_bbox_parser_collects_sequence_codes_below_ucs_anchor(self):
        words = [
            ("一", 90, 150, 110, 170), ("1画", 90, 175, 112, 185),
            ("1", 123, 175, 128, 185), ("0001", 232, 163, 251, 174),
            ("04E00", 263, 163, 287, 174),
        ]
        xml = '<page width="595" height="842"><flow><block><line>'
        xml += ''.join(
            f'<word xMin="{x0}" yMin="{y0}" xMax="{x1}" yMax="{y1}">{text}</word>'
            for text, x0, y0, x1, y1 in words
        )
        xml += '</line></block></flow></page>'
        rows = parse_bbox_page(xml, 9)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["glyph"], "一")
        self.assertEqual(rows[0]["sequence_codes"], [1])

    def test_bbox_parser_accepts_xml_namespace(self):
        xml = '<doc xmlns="urn:test"><page width="1000" height="100"><word xMin="10" yMin="10" xMax="20" yMax="20">匕</word></page></doc>'
        self.assertEqual(parse_bbox_page(xml, 1), [])

    def test_ocr_page_selection_uses_layout_density_and_row_errors(self):
        # Model a complete text-layer scan: unaffected pages meet their
        # layout-specific expected density; only these fixtures are deficient
        # or explicitly flagged for row errors.
        counts = {
            str(page): expected_text_rows_for_page(page)
            for page in range(9, 581)
        }
        counts.update({
            "9": 25, "10": 26, "63": 13, "100": 14, "446": 9, "447": 10,
        })
        selected = select_ocr_pages(counts, {9: "glyph mismatch", 100: "row mismatch"}, 581)
        self.assertEqual(selected, [9, 63, 100, 446])
        self.assertEqual(expected_text_rows_for_page(9), 26)
        self.assertEqual(expected_text_rows_for_page(100), 14)
        self.assertEqual(expected_text_rows_for_page(446), 10)
    def test_bbox_parser_keeps_valid_sibling_rows_when_one_row_fails(self):
        words = [
            ("一", 10, 10, 20, 20), ("1画", 10, 22, 28, 32),
            ("1", 30, 40, 35, 50), ("0001", 120, 40, 150, 50), ("04E00", 180, 40, 220, 50),
            ("语", 10, 70, 20, 80), ("2画", 10, 82, 28, 92),
            ("1", 30, 100, 35, 110), ("2", 40, 100, 45, 110),
            ("0002", 120, 100, 150, 110), ("04E01", 180, 100, 220, 110),
        ]
        xml = '<page width="500" height="150"><flow><block><line>'
        xml += "".join(
            f'<word xMin="{x0}" yMin="{y0}" xMax="{x1}" yMax="{y1}">{text}</word>'
            for text, x0, y0, x1, y1 in words
        )
        xml += "</line></block></flow></page>"
        errors = []
        rows = parse_bbox_page(xml, 9, row_errors=errors)
        self.assertEqual([row["unicode_codepoint"] for row in rows], ["U+4E00", "U+4E01"])
        self.assertEqual([row["glyph"] for row in rows], ["一", "丁"])
        self.assertFalse(rows[0]["glyph_reconstructed_from_ucs"])
        self.assertTrue(rows[1]["glyph_reconstructed_from_ucs"])
        self.assertEqual(errors, [])

    def test_bbox_parser_uses_ucs_identity_when_pdf_tounicode_mapping_is_wrong(self):
        words = [
            ("语", 10, 10, 20, 20), ("1画", 10, 22, 28, 32),
            ("1", 30, 40, 35, 50), ("0001", 120, 40, 150, 50),
            ("2C8D9", 180, 40, 220, 50),
        ]
        xml = '<page width="500" height="100"><flow><block><line>'
        xml += "".join(
            f'<word xMin="{x0}" yMin="{y0}" xMax="{x1}" yMax="{y1}">{text}</word>'
            for text, x0, y0, x1, y1 in words
        )
        xml += "</line></block></flow></page>"
        rows = parse_bbox_page(xml, 23)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["unicode_codepoint"], "U+2C8D9")
        self.assertEqual(rows[0]["glyph"], chr(0x2C8D9))
        self.assertTrue(rows[0]["glyph_reconstructed_from_ucs"])
        self.assertEqual(rows[0]["sequence_codes"], [1])

    def test_bbox_parser_recognizes_private_use_glyph_cell_from_ucs(self):
        words = [
            ("\\ue82a", 10, 10, 20, 20), ("2画", 10, 22, 28, 32),
            ("1", 30, 40, 35, 50), ("2", 40, 60, 45, 70),
            ("0001", 120, 40, 150, 50), ("039D0", 180, 40, 220, 50),
        ]
        xml = '<page width="500" height="100"><flow><block><line>'
        xml += "".join(
            f'<word xMin="{x0}" yMin="{y0}" xMax="{x1}" yMax="{y1}">{text}</word>'
            for text, x0, y0, x1, y1 in words
        )
        xml += "</line></block></flow></page>"
        rows = parse_bbox_page(xml, 43)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["unicode_codepoint"], "U+39D0")
        self.assertEqual(rows[0]["glyph"], chr(0x39D0))
        self.assertTrue(rows[0]["glyph_reconstructed_from_ucs"])
        self.assertEqual(rows[0]["sequence_codes"], [1, 2])

    def test_bbox_parser_reads_multiline_single_entry_sequence(self):
        words = [
            ("一", 10, 10, 20, 20), ("3画", 10, 22, 28, 32),
            ("1", 123, 40, 128, 50), ("2", 123, 60, 128, 70),
            ("3", 138, 60, 143, 70),
            ("0001", 232, 40, 251, 50), ("04E00", 263, 40, 287, 50),
        ]
        xml = '<page width="595" height="100"><flow><block><line>'
        xml += "".join(
            f'<word xMin="{x0}" yMin="{y0}" xMax="{x1}" yMax="{y1}">{text}</word>'
            for text, x0, y0, x1, y1 in words
        )
        xml += "</line></block></flow></page>"
        rows = parse_bbox_page(xml, 581)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["sequence_codes"], [1, 2, 3])
        self.assertEqual(rows[0]["stroke_count"], 3)

    def test_parenthesized_row(self):
        rows=parse_page("一（1画） 一（1） 0001 04E00",1,"pdftotext")
        self.assertEqual(rows[0]["sequence_codes"],[1])
        self.assertEqual(rows[0]["unicode_codepoint"],"U+4E00")
    def test_unparenthesized_row(self):
        rows=parse_page("于 3画 1 1 2 0024 04E8E",7,"pdftotext")
        self.assertEqual(rows[0]["sequence_codes"],[1,1,2])
    def test_ocr_rows_require_visual_review(self):
        row=parse_page("万 3画 1 5 3 0035 04E07",9,"tesseract_ocr")[0]
        self.assertTrue(row["visual_review_required"])
    def test_rejects_glyph_ucs_mismatch(self):
        with self.assertRaisesRegex(ValueError,"glyph/UCS mismatch"):
            parse_page("一 1画 1 0001 04E59",1,"pdftotext")
    def test_rejects_count_mismatch(self):
        with self.assertRaisesRegex(ValueError,"count 3"):
            parse_page("大 3画 1 3 0024 05927",1,"pdftotext")

if __name__=="__main__": unittest.main()
