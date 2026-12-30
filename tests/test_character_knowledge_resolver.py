"""Regression tests for exact-glyph knowledge retrieval and agent fallback."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import unittest

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    AuthoringRequest,
    compose_score,
)
from layer1_intelligence.notation_authoring.character_knowledge_resolver import (
    _analyze_component_order_record,
    _validate_sequence,
    resolve_character_knowledge,
    run_notation_agent_for_character_gaps,
)

ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE_ROOT = ROOT / "layer1_intelligence" / "knowledge"


class SequencePromotionPolicyTests(unittest.TestCase):
    def test_unreviewed_candidate_sequence_cannot_be_promoted(self):
        record = {
            "stroke_count": 2,
            "sequence_codes": [1, 2],
            "primary_feature_sequence": ["heng", "shu"],
            "primary_feature_names_zh": ["横", "竖"],
            "sequence_status": "candidate_pending_official_source_crosscheck",
            "full_stroke_subtype_status": "pending_subtype_mapping",
            "source_id": "candidate-source",
            "source_locator": "candidate record",
        }
        taxonomy = {
            "work_stroke_family_checks": {
                "heng": {"exists": True, "stroke_scope": True},
                "shu": {"exists": True, "stroke_scope": True},
            }
        }
        errors = _validate_sequence(record, taxonomy)
        self.assertTrue(any("sequence_status" in error for error in errors))

    def test_reviewed_primary_feature_transcription_remains_eligible(self):
        record = {
            "stroke_count": 2,
            "sequence_codes": [1, 2],
            "primary_feature_sequence": ["heng", "shu"],
            "primary_feature_names_zh": ["横", "竖"],
            "sequence_status": "primary_feature_transcribed",
            "full_stroke_subtype_status": "pending_subtype_mapping",
            "source_id": "moe_gf0023_2020",
            "source_locator": "GF 0023-2020, test row",
        }
        taxonomy = {
            "work_stroke_family_checks": {
                "heng": {"exists": True, "stroke_scope": True},
                "shu": {"exists": True, "stroke_scope": True},
            }
        }
        self.assertEqual([], _validate_sequence(record, taxonomy))


class ComponentOrderFallbackTests(unittest.TestCase):
    def test_exact_decomposition_is_sent_to_evidence_aware_component_rules(self):
        record = {
            "character_form": "simplified",
            "jurisdiction": "CN",
            "components": [
                {"component_id": "left", "position": "left",
                 "decomposition_evidence_refs": ["decomp"],
                 "internal_stroke_sequence": ["l1"],
                 "internal_order_evidence_refs": ["left_order"]},
                {"component_id": "right", "position": "right",
                 "decomposition_evidence_refs": ["decomp"],
                 "internal_stroke_sequence": ["r1"],
                 "internal_order_evidence_refs": ["right_order"]},
            ],
            "component_order_evidence": [
                {
                    "evidence_id": "decomp", "source_id": "src",
                    "publisher": "Standards body", "title": "Character decomposition",
                    "url": "https://example.org/decomp", "claim_type": "decomposition",
                    "locator": "entry", "jurisdiction": "CN",
                    "script_profile": "kaishu", "character_form": "simplified",
                    "rights_status": "metadata_only",
                },
                {
                    "evidence_id": "left_order", "source_id": "src",
                    "publisher": "Standards body", "title": "Left component order",
                    "url": "https://example.org/order", "claim_type": "internal_stroke_order",
                    "locator": "entry", "jurisdiction": "CN",
                    "script_profile": "kaishu", "character_form": "simplified",
                    "rights_status": "metadata_only",
                },
                {
                    "evidence_id": "right_order", "source_id": "src",
                    "publisher": "Standards body", "title": "Right component order",
                    "url": "https://example.org/order", "claim_type": "internal_stroke_order",
                    "locator": "entry", "jurisdiction": "CN",
                    "script_profile": "kaishu", "character_form": "simplified",
                    "rights_status": "metadata_only",
                },
            ],
        }
        result = _analyze_component_order_record(record, script_profile="kaishu")
        self.assertEqual(
            "component_order_requires_review_or_is_ambiguous", result["status"]
        )
        resolution = result["resolution"]
        self.assertEqual("multiple_valid_orders", resolution["resolution_status"])
        self.assertEqual(2, len(resolution["candidate_orders"]))
        self.assertEqual(
            {"left", "right"},
            {item["component_id"] for item in resolution["internal_sequences"]},
        )

    def test_component_registry_alone_does_not_create_character_decomposition(self):
        result = _analyze_component_order_record(
            {"character_form": "simplified"}, script_profile="kaishu"
        )
        self.assertEqual("no_character_specific_decomposition", result["status"])


class CharacterKnowledgeResolverTests(unittest.TestCase):
    def test_ming_does_not_create_stroke_plan_without_license_cleared_sequence(self):
        request = AuthoringRequest(
            text="明", script_profile="kaishu", scenario="quiet_studio"
        )
        score = {"provenance": [], "work": {"pages": [{"lines": [{"characters": [
            {"character_id": "line-1-char-1", "glyph": "明"}
        ]}]}]}}
        report = resolve_character_knowledge(
            score, request, knowledge_root=KNOWLEDGE_ROOT, repo_root=ROOT
        )
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        occurrence = report["occurrences"][0]
        self.assertNotIn("stroke_plan", character)
        self.assertFalse(occurrence["stroke_plan_added"])
        self.assertEqual(0, occurrence["sequence_record_count"])
        self.assertNotEqual(occurrence["knowledge_status"], "determinate_primary_feature_sequence")
        self.assertFalse(any(
            item.get("provenance_id") == "prov-knowledge-moe-gf0023-2020"
            for item in score["provenance"]
        ))


class _FakeAgent:
    def __init__(self):
        self.request = None

    def run(self, request):
        self.request = request
        return _FakeAgentResult()


class NotationAgentFallbackTests(unittest.TestCase):
    def test_existing_notation_system_agent_contract_is_used_for_character_gaps(self):
        knowledge = {
            "occurrences": [{
                "glyph": "明",
                "script_profile": "kaishu",
                "gaps": ["Full script-specific stroke subtype mapping remains unresolved."],
            }]
        }
        agent = _FakeAgent()
        result = run_notation_agent_for_character_gaps(
            knowledge,
            repository_root=ROOT,
            use_web=False,
            agent=agent,
        )
        self.assertEqual("agent_unavailable", result["status"])
        self.assertTrue(result["human_review_required"])
        self.assertIn("明", result["unresolved_characters"][0]["glyph"])
        self.assertEqual([], result["sources"])
        self.assertEqual([], result["claims"])
        self.assertIn("No evidence was promoted", result["promotion_policy"])

    def test_composer_invokes_injected_agent_for_unresolved_character_knowledge(self):
        request = AuthoringRequest(
            text="龘",
            script_profile="kaishu",
            scenario="quiet_studio",
        )
        agent = _FakeAgent()
        with self.assertRaisesRegex(ValueError, "龘"):
            compose_score(
                request,
                knowledge_root=Path("/__character_knowledge_test_empty__"),
                research_agent=agent,
                use_web_research=True,
            )
        self.assertIn("龘", agent.request.instruction)
        self.assertTrue(agent.request.use_web)

    def test_agent_is_not_called_when_character_knowledge_has_no_gaps(self):
        class NeverCall:
            def run(self, request):
                raise AssertionError("agent should not run when no character gaps exist")

        result = run_notation_agent_for_character_gaps(
            {"occurrences": [{"glyph": "明", "gaps": []}]},
            repository_root=ROOT,
            agent=NeverCall(),
        )
        self.assertEqual("not_needed", result["status"])


if __name__ == "__main__":
    unittest.main()
