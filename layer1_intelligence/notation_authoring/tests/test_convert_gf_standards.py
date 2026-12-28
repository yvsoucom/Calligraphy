"""Regression tests for GF standards PDF text-layer usability."""
import unittest

from layer1_intelligence.knowledge.convert_gf_standards import has_usable_text, meaningful_text


class TestGFStandardTextDetection(unittest.TestCase):
    def test_repeated_website_footer_is_not_usable_page_content(self):
        footer = "更多资源请访问: 中国语言文字网   http://www.china-language.gov.cn"
        self.assertEqual(meaningful_text(footer), "")
        self.assertFalse(has_usable_text(footer))

    def test_footer_plus_real_table_content_remains_usable(self):
        page = (
            "GF 0012—2009 现代常用汉字部首规范\\n"
            "表 1 部首名称\\n"
            "一画：一 丨 丶 丿 乙 亅\\n"
            "更多资源请访问: 中国语言文字网 http://www.china-language.gov.cn"
        )
        self.assertTrue(has_usable_text(page))

    def test_short_or_empty_page_is_not_usable(self):
        self.assertFalse(has_usable_text(""))
        self.assertFalse(has_usable_text("目录"))
        self.assertFalse(has_usable_text("http://www.china-language.gov.cn"))


if __name__ == "__main__":
    unittest.main()
