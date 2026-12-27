"""Tests for policy-driven bilingual exact-glyph character-form research."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
import json
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.knowledge.character_form_research import (
    build_character_form_search_requests, execute_character_form_research,
)


class TestCharacterFormResearch(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "sources/calligraphy/foundations").mkdir(parents=True)
        (self.root / "sources/calligraphy/source_registry").mkdir(parents=True)
        policy = {"record_id": "knowledge.policy.character_form_resolution.v1"}
        (self.root / "sources/calligraphy/foundations/character_form_resolution_policy_v1.json").write_text(
            json.dumps(policy), encoding="utf-8")
        ids = {
            "moe_gf0013_2009_independent_characters": "https://www.moe.gov.cn/gf0013.pdf",
            "moe_modern_common_component_standard_2009": "https://www.moe.gov.cn/components",
            "moe_tw_dictionary_character_variants_ids": "https://dict.variants.moe.edu.tw/search",
            "cns11643_full_character_library": "https://www.cns11643.gov.tw/",
            "chise_ids_database": "https://gitlab.chise.org/CHISE/ids",
            "cjkvi_ids_dataset": "https://github.com/cjkvi/cjkvi-ids",
            "unicode_unihan_database": "https://www.unicode.org/charts/unihan.html",
        }
        (self.root / "sources/calligraphy/source_registry/sources.json").write_text(
            json.dumps({"sources": [{"id": key, "url": url, "license": "review terms"} for key, url in ids.items()]}),
            encoding="utf-8")
        self.score = {"work": {"pages": [{"lines": [{"characters": [
            {"glyph": "永"}, {"glyph": "明"}, {"glyph": "永"}
        ]}]}]}}

    def tearDown(self):
        self.temp.cleanup()

    def test_generates_distinct_simplified_and_traditional_queries_per_glyph(self):
        requests, report = build_character_form_search_requests(
            self.score, language="zh-Hans", script_profile="kaishu",
            knowledge_root=self.root)
        self.assertEqual(6, len(requests))
        self.assertEqual(2, report["unique_glyph_count"])
        self.assertIn("simplified zh Hans", requests[0]["query"])
        self.assertIn("traditional zh Hant", requests[1]["query"])
        self.assertEqual("永", report["query_contexts"][requests[0]["task_id"]]["exact_glyph"])

    def test_gf0013_positive_member_skips_fallback_search_only_in_simplified_scope(self):
        characters = list("天地玄黄宇宙洪荒日月盈昃辰宿列张寒来暑往秋收冬藏闰余成岁律吕调阳")
        characters = characters[:256]
        characters.extend(chr(0x4E00 + i) for i in range(256 - len(characters)))
        chars = list(dict.fromkeys(characters))[:256]
        while len(chars) < 256:
            candidate = chr(0x5000 + len(chars))
            if candidate not in chars:
                chars.append(candidate)
        payload = {"official_list": {"listed_character_count": 256, "characters": chars}}
        path = self.root / "sources/calligraphy/foundations/gf0013_2009_independent_character_standard.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        self.score = {"work": {"pages": [{"lines": [{"characters": [{"glyph": chars[0]}]}]}]}}
        reqs, _ = build_character_form_search_requests(
            self.score, language="zh-Hans", script_profile="kaishu", knowledge_root=self.root)
        self.assertEqual([], reqs)
        reqs_tw, _ = build_character_form_search_requests(
            self.score, language="zh-Hant", script_profile="kaishu", knowledge_root=self.root)
        self.assertEqual(2, len(reqs_tw))

    def test_candidates_remain_unreviewed_and_query_context_is_retained(self):
        class Provider:
            def search(self, query):
                from layer1_intelligence.notation_system_develop.research_models import SourceRecord
                return [SourceRecord(title="Official dictionary", uri="https://example.org/item",
                                     publisher="Institution", evidence_scope="Entry text")]
        class Reader:
            def read(self, source):
                return "Unreviewed exact glyph source text."
        result = execute_character_form_research(
            self.score, language="zh-Hant", script_profile="kaishu",
            knowledge_root=self.root, provider=Provider(), reader=Reader(), read_limit=1)
        self.assertGreater(result["candidate_count"], 0)
        candidate = result["candidates"][0]
        self.assertEqual("discovered_unreviewed", candidate["review_status"])
        self.assertEqual("blocked_until_claim_level_review", result["promotion"])
        self.assertIn("exact_glyph", candidate["character_form_query_context"])

    def test_missing_policy_or_registry_is_reported_without_aborting_composer(self):
        missing_root = self.root / "not-installed"
        result = execute_character_form_research(
            self.score, language="zh-Hans", script_profile="kaishu",
            knowledge_root=missing_root, enabled=True)
        self.assertEqual("search_unavailable", result["discovery_status"])
        self.assertEqual(0, result["candidate_count"])
        self.assertEqual(
            "load_registered_character_form_research_resources",
            result["search_errors"][0]["stage"],
        )
        self.assertEqual("blocked_until_claim_level_review", result["promotion"])

    def test_disabled_research_does_not_require_knowledge_resources(self):
        result = execute_character_form_research(
            self.score, language="zh-Hans", script_profile="kaishu",
            knowledge_root=self.root / "not-installed", enabled=False)
        self.assertEqual("disabled", result["discovery_status"])
        self.assertEqual([], result["candidates"])
        self.assertEqual([], result["search_errors"])

    def test_missing_credentials_are_reported_as_search_unavailable(self):
        class Provider:
            def search(self, query):
                raise RuntimeError("credentials missing")
        result = execute_character_form_research(
            self.score, language="zh-Hant", script_profile="kaishu",
            knowledge_root=self.root, provider=Provider(), reader=object())
        self.assertEqual("search_unavailable", result["discovery_status"])
        self.assertTrue(result["search_errors"])


if __name__ == "__main__":
    unittest.main()
