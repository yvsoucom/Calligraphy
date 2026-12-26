"""Tests for conservative exact-glyph component resolution."""
import unittest
from layer3_implementation.crs.resolvers.components import resolve_components

class ComponentResolutionTests(unittest.TestCase):
    def test_candidate_components_are_not_promoted(self):
        score = {"work":{"pages":[{"lines":[{"characters":[{"character_id":"c1","glyph":"明","components":[{"component_id":"x","glyph":"日","decomposition_status":"candidate","origin":"explicit"}]}]}]}]}}
        result = resolve_components(score)[0]
        self.assertEqual(result["status"], "unresolved")
        self.assertEqual(result["components"], [])

    def test_verified_sourced_exact_glyph_decomposition_is_retained(self):
        score = {"work":{"pages":[{"lines":[{"characters":[{"character_id":"c1","glyph":"明","components":[{"component_id":"x","glyph":"日","decomposition_status":"verified_exact_glyph","origin":"sourced","source_refs":["source-1"]}]}]}]}]}}
        result = resolve_components(score)[0]
        self.assertEqual(result["status"], "resolved")
        self.assertEqual(len(result["components"]), 1)
