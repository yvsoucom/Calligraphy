"""Without a rights-cleared exact-glyph source, decomposition stays unresolved."""
from __future__ import annotations
import unittest
from pathlib import Path

from layer1_intelligence.notation_authoring.general_cwsr_composer import AuthoringRequest, compose_score
from layer2_notation.notation_system.validation.taxonomy_loader import load_all_domain_taxonomies

ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE = ROOT / "layer1_intelligence" / "knowledge"


def synthetic_plans(text: str):
    concepts = load_all_domain_taxonomies()["WORK"]["concepts"]
    stroke_type = next(item["id"] for item in concepts if "stroke" in item.get("scope", []))
    return {
        glyph: {
            "plan_status": "complete",
            "authoring": {"author": "synthetic test fixture", "origin": "human_authored"},
            "strokes": [{
                "stroke_id": f"test-{ord(glyph):x}-stroke-1",
                "stroke_index": 1,
                "stroke_type_concept_id": stroke_type,
                "rhythm": {},
                "performance": {},
            }],
        }
        for glyph in dict.fromkeys(text)
    }


class ReviewedComponentDecompositionTests(unittest.TestCase):
    def compose(self, text, **kwargs):
        kwargs.setdefault("stroke_plans", synthetic_plans(text))
        return compose_score(
            AuthoringRequest(text=text, script_profile="kaishu", **kwargs),
            allow_proposed=True, use_web_research=False, knowledge_root=KNOWLEDGE,
        )

    def test_compound_glyph_is_not_given_unlicensed_exact_glyph_tree(self):
        score, report = self.compose("明")
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertNotIn("component_tree", character)
        self.assertEqual([], report["reviewed_component_evidence"]["applied_glyphs"])

    def test_independent_character_membership_remains_provisional_without_GF0013(self):
        score, _ = self.compose("月")
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        evidence = character["character_form_evidence"]
        self.assertEqual("provisional", evidence["evidence_status"])
        self.assertTrue(evidence["review_required"])

    def test_candidate_without_supported_operator_is_not_promoted(self):
        score, _ = self.compose("床")
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertNotIn("component_tree", character)

    def test_auto_decomposition_can_be_disabled(self):
        score, report = self.compose("明", auto_decompose_components=False)
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertNotIn("component_tree", character)
        self.assertFalse(report["component_trees"]["reviewed_auto_decomposition"]["enabled"])


if __name__ == "__main__":
    unittest.main()
