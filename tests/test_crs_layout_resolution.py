"""Tests for provenance-preserving CRS layout inheritance."""
import unittest
from layer3_implementation.crs.resolvers.layout import resolve_layout

class LayoutResolutionTests(unittest.TestCase):
    def test_inherits_parent_layout_without_mutating_score(self):
        score = {"work":{"work_id":"w","layout":{"writing_mode":"vertical","origin":"composer_default"},"pages":[{"page_id":"p","lines":[{"line_id":"l","characters":[{"character_id":"c","glyph":"永","size":{"relative_scale":1.2,"origin":"explicit"}}]}]}]}}
        before = repr(score)
        result = resolve_layout(score)
        self.assertEqual(result["pages"][0]["lines"][0]["layout"]["writing_mode"], "vertical")
        self.assertEqual(result["pages"][0]["lines"][0]["characters"][0]["size"]["origin"], "explicit")
        self.assertEqual(repr(score), before)

    def test_child_layout_overrides_parent(self):
        score = {"work":{"layout":{"writing_mode":"vertical","origin":"composer_default"},"pages":[{"layout":{"writing_mode":"horizontal","origin":"explicit"},"lines":[]}]}}
        result = resolve_layout(score)
        self.assertEqual(result["pages"][0]["layout"]["writing_mode"], "horizontal")
        self.assertEqual(result["pages"][0]["layout"]["origin"], "explicit")

    def test_explicit_parent_value_is_not_replaced_by_child_default(self):
        score = {"work":{"layout":{"writing_mode":"horizontal","origin":"explicit"},"pages":[{"layout":{"writing_mode":"vertical","origin":"composer_default"},"lines":[]}]}}
        result = resolve_layout(score)
        self.assertEqual(result["pages"][0]["layout"]["writing_mode"], "horizontal")
        self.assertEqual(result["pages"][0]["layout"]["origin"], "explicit")
