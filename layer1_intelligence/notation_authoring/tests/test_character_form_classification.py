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


class GF0013ListTests(unittest.TestCase):
    def test_complete_official_list_has_256_unique_entries_and_consistent_groups(self):
        data = _load_gf0013_independent_characters(KNOWLEDGE)
        self.assertTrue(data["available"])
        self.assertEqual(256, len(data["characters"]))
        self.assertTrue({"月", "上", "头", "乡"}.issubset(data["characters"]))

    def test_corrupt_or_incomplete_list_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "sources/calligraphy/foundations"
            target.mkdir(parents=True)
            record = json.loads((KNOWLEDGE / "sources/calligraphy/foundations/gf0013_2009_independent_character_standard.json").read_text(encoding="utf-8"))
            record["official_list"]["characters"].pop()
            (target / "gf0013_2009_independent_character_standard.json").write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "exactly 256"):
                _load_gf0013_independent_characters(root)


    def test_score_schema_exposes_binary_class_and_separate_evidence(self):
        schema_path = ROOT / "layer2_notation" / "notation_system" / "schemas" / "cwsr-score-v1.2.1.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        properties = schema["$defs"]["character"]["properties"]
        required = schema["$defs"]["character"]["required"]
        self.assertIn("character_form_type", properties)
        self.assertIn("character_form_evidence", properties)
        self.assertIn("character_form_type", required)
        self.assertIn("character_form_evidence", required)
        enum = properties["character_form_type"]["enum"]
        self.assertEqual(["independent", "compound"], enum)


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

    def test_gf_members_are_verified_independent_and_candidate_trees_removed(self):
        score=self._score(["月","上","头","乡"])
        report=_apply_character_form_classification(score,AuthoringRequest(text="月上头乡",language="zh-Hans"),KNOWLEDGE)
        chars=score["work"]["pages"][0]["lines"][0]["characters"]
        self.assertEqual(4,report["independent_verified_gf0013"])
        self.assertTrue(all(c["character_form_type"]=="independent" for c in chars))
        self.assertTrue(all(c["character_form_evidence"]["evidence_status"]=="verified" for c in chars))
        self.assertTrue(all("components" not in c and "component_tree" not in c for c in chars))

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
