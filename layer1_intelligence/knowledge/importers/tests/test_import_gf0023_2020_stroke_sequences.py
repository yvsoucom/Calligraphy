import unittest
from layer1_intelligence.knowledge.importers.import_gf0023_2020_stroke_sequences import parse_page

class GF0023HybridParserTests(unittest.TestCase):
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
