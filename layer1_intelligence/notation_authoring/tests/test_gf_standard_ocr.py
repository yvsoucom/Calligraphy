import unittest

from layer1_intelligence.knowledge.extract_gf_standard_ocr import parse_tesseract_tsv


class TestGFStandardOCR(unittest.TestCase):
    def test_tsv_parser_preserves_text_coordinates_and_confidence(self):
        tsv = (
            "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\t"
            "left\ttop\twidth\theight\tconf\ttext\n"
            "5\t1\t1\t1\t1\t1\t20\t30\t40\t18\t92.5\t部首\n"
        )
        words = parse_tesseract_tsv(tsv)
        self.assertEqual(len(words), 1)
        self.assertEqual(words[0]["text"], "部首")
        self.assertEqual(words[0]["confidence"], 92.5)
        self.assertEqual((words[0]["left"], words[0]["top"],
                          words[0]["width"], words[0]["height"]),
                         (20, 30, 40, 18))

    def test_tsv_parser_skips_empty_and_non_word_rows(self):
        tsv = (
            "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\t"
            "left\ttop\twidth\theight\tconf\ttext\n"
            "4\t1\t1\t1\t1\t0\t0\t0\t100\t20\t-1\t\n"
        )
        self.assertEqual(parse_tesseract_tsv(tsv), [])


if __name__ == "__main__":
    unittest.main()
