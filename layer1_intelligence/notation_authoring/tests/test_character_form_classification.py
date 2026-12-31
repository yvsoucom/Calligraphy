"""Tests for GF 0013—2009 binary character-form classification.

These tests exercise the full-list contract and evidence/class separation at occurrence scope.
"""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from layer1_intelligence.knowledge.character_form_research import execute_character_form_research

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    _apply_character_form_classification,
    _load_gf0013_independent_characters,
    AuthoringRequest,
)

ROOT = Path(__file__).resolve().parents[3]
KNOWLEDGE = ROOT / "layer1_intelligence" / "knowledge"


class CharacterFormClassificationTests(unittest.TestCase):
    def _score(self, glyphs):
        return {"work":{"pages":[{"lines":[{"characters":[
            {"character_id":f"c{i}","glyph":glyph,
             "components":[{"component_id":f"c{i}-a","glyph":"日","decomposition_status":"candidate"},
                           {"component_id":f"c{i}-b","glyph":"月","decomposition_status":"candidate"}],
             "information":{"attributes":{"character_component_structure":{"status":"SOURCE_DECOMPOSITION_CANDIDATE"}}}}
            for i,glyph in enumerate(glyphs,1)]}]}]},"provenance":[]}


    def test_every_character_occurrence_gets_binary_class_and_separate_evidence(self):
        glyphs = ["月", "床", "上", "明", "头", "乡", "林", "疑"]
        score = self._score(glyphs)
        report = _apply_character_form_classification(
            score, AuthoringRequest(text="".join(glyphs), language="zh-Hans"), KNOWLEDGE
        )
        chars = score["work"]["pages"][0]["lines"][0]["characters"]
        self.assertEqual(len(glyphs), report["occurrences"])
        self.assertEqual(len(glyphs), len(chars))
        for char in chars:
            self.assertIn(char["character_form_type"], {"independent", "compound"})
            self.assertIn(char["character_form_evidence"]["evidence_status"], {"verified", "provisional"})
            self.assertIsInstance(char["character_form_evidence"]["review_required"], bool)
            self.assertEqual(char["glyph"], char["character_form_evidence"]["exact_glyph"])

    def test_GF0013_positive_membership_verifies_exact_glyphs(self):
        glyphs = ["月", "上", "头", "乡"]
        score = self._score(glyphs)
        report = _apply_character_form_classification(
            score, AuthoringRequest(text="".join(glyphs), language="zh-Hans"), KNOWLEDGE
        )
        chars = score["work"]["pages"][0]["lines"][0]["characters"]
        self.assertEqual(len(glyphs), report["independent_verified_gf0013"])
        self.assertEqual(len(glyphs), len(chars))
        for char in chars:
            evidence = char["character_form_evidence"]
            self.assertEqual("independent", char["character_form_type"])
            self.assertEqual("verified", evidence["evidence_status"])
            self.assertFalse(evidence["review_required"])
            self.assertEqual("positive_membership_gf0013_2009", evidence["evidence_kind"])
            self.assertEqual(char["glyph"], evidence["exact_glyph"])
            self.assertEqual("GF 0013—2009", evidence["standard_number"])
            self.assertEqual(["knowledge.standard.gf0013_2009.modern_common_independent_characters"], evidence["source_refs"])

    def test_absence_from_standard_uses_provisional_binary_compound_fallback(self):
        score=self._score(["床"])
        report=_apply_character_form_classification(score,AuthoringRequest(text="床",language="zh-Hans"),KNOWLEDGE)
        char=score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertEqual(1,report["compound_provisional"])
        self.assertEqual("compound",char["character_form_type"])
        self.assertEqual("provisional",char["character_form_evidence"]["evidence_status"])
        self.assertTrue(char["character_form_evidence"]["review_required"])
        self.assertTrue(all(item["decomposition_status"] == "candidate" for item in char["components"]))
        self.assertTrue(char["character_form_evidence"]["review_required"])

    def test_reviewed_exact_glyph_components_verify_compound(self):
        score=self._score(["明"])
        char=score["work"]["pages"][0]["lines"][0]["characters"][0]
        char["components"]=[
            {"component_id":"sun","glyph":"日","decomposition_status":"verified_exact_glyph","source_refs":["reviewed-source"]},
            {"component_id":"moon","glyph":"月","decomposition_status":"verified_exact_glyph","source_refs":["reviewed-source"]},
        ]
        report=_apply_character_form_classification(score,AuthoringRequest(text="明",language="zh-Hans"),KNOWLEDGE)
        self.assertEqual(1,report["compound_verified_reviewed_components"])
        self.assertEqual("compound",char["character_form_type"])
        self.assertEqual("verified",char["character_form_evidence"]["evidence_status"])

    def test_repeated_same_glyph_components_still_form_a_compound(self):
        score=self._score(["林"])
        char=score["work"]["pages"][0]["lines"][0]["characters"][0]
        char["components"]=[
            {"component_id":"wood-left","glyph":"木","decomposition_status":"verified_exact_glyph","source_refs":["reviewed-source"]},
            {"component_id":"wood-right","glyph":"木","decomposition_status":"verified_exact_glyph","source_refs":["reviewed-source"]},
        ]
        _apply_character_form_classification(score,AuthoringRequest(text="林",language="zh-Hans"),KNOWLEDGE)
        self.assertEqual("compound",char["character_form_type"])
        self.assertEqual("verified",char["character_form_evidence"]["evidence_status"])

    def test_traditional_scope_does_not_inherit_simplified_gf_membership(self):
        score=self._score(["月"])
        _apply_character_form_classification(score,AuthoringRequest(text="月",language="zh-Hant"),KNOWLEDGE)
        char=score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertEqual("provisional",char["character_form_evidence"]["evidence_status"])
        self.assertEqual("compound",char["character_form_type"])



class OptionalCharacterFormWebResearchTests(unittest.TestCase):
    def test_missing_brave_key_skips_web_candidates_without_failing(self):
        score = {"work": {"pages": [{"lines": [{"characters": [
            {"glyph": "床"}
        ]}]}]}}
        with patch.dict(os.environ, {"BRAVE_SEARCH_API_KEY": ""}, clear=False):
            with patch(
                "layer1_intelligence.knowledge.character_form_research._persist_research_report"
            ) as persist:
                result = execute_character_form_research(
                    score, language="zh-Hans", script_profile="kaishu",
                    knowledge_root=KNOWLEDGE, enabled=True, persist_report=False,
                )
                persist.assert_not_called()
        self.assertEqual("search_unavailable", result["discovery_status"])
        self.assertGreater(result["search_request_count"], 0)
        self.assertEqual([], result["candidates"])
        self.assertEqual(0, result["candidate_count"])
        self.assertEqual("provider_configuration", result["search_errors"][0]["stage"])
        self.assertIn("continues with local reviewed knowledge", result["evidence_policy"])
        self.assertEqual("disabled", result["database_persistence"]["status"])


if __name__ == "__main__":
    unittest.main()
