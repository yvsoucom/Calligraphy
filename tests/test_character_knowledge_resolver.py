"""Regression tests for exact-glyph knowledge retrieval and agent fallback."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import unittest

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    AuthoringRequest,
    compose_score,
)
from layer1_intelligence.notation_authoring.character_knowledge_resolver import (
    run_notation_agent_for_character_gaps,
)

ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE_ROOT = ROOT / "layer1_intelligence" / "knowledge"


class CharacterKnowledgeResolverTests(unittest.TestCase):
    def test_ming_retrieves_exact_record_and_creates_only_partial_stroke_plan(self):
        request = AuthoringRequest(
            text="明",
            script_profile="kaishu",
            scenario="quiet_studio",
            title="Knowledge Resolver Regression",
        )
        score, report = compose_score(request, knowledge_root=KNOWLEDGE_ROOT)

        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        plan = character["stroke_plan"]
        self.assertEqual("明", character["glyph"])
        self.assertEqual("partial", plan["plan_status"])
        self.assertEqual(8, len(plan["strokes"]))
        self.assertEqual(
            ["shu", "zhe", "heng", "heng", "pie", "zhe", "heng", "heng"],
            [
                stroke["information"]["attributes"]["primary_feature"]
                for stroke in plan["strokes"]
            ],
        )
        self.assertTrue(all("stroke_type_concept_id" not in s for s in plan["strokes"]))
        self.assertTrue(all(s["information"]["epistemic_status"] == "sourced" for s in plan["strokes"]))
        self.assertEqual(["moe_gf0023_2020"], plan["source_refs"])
        self.assertIn(
            "prov-knowledge-moe-gf0023-2020",
            score["provenance"][1]["provenance_id"],
        )

        knowledge = report["character_knowledge"]["occurrences"][0]
        self.assertEqual("partial_source_sequence", knowledge["knowledge_status"])
        self.assertTrue(knowledge["stroke_plan_added"])
        self.assertEqual(1, knowledge["sequence_record_count"])
        self.assertEqual(0, knowledge["component_record_count"])
        self.assertTrue(any("component decomposition" in gap for gap in knowledge["gaps"]))
        family_checks = knowledge["taxonomy_validation"]["work_stroke_family_checks"]
        self.assertTrue(all(item["exists"] and item["stroke_scope"] for item in family_checks.values()))
        self.assertTrue(all(item["status"] == "PROPOSED" for item in family_checks.values()))
        self.assertEqual([], knowledge["taxonomy_validation"]["script_stroke_registry"]["validation_errors"])
        self.assertEqual([], knowledge["component_registry"]["validation_errors"])
        self.assertEqual("partial_stroke", report["score_level"])
        self.assertEqual(1, report["stroke_plans_composed"])

        character_tasks = [
            task for task in report["analysis_plan"]["tasks"]
            if task["scope"] == "character"
        ]
        stroke_tasks = [
            task for task in report["analysis_plan"]["tasks"]
            if task["scope"] == "stroke"
        ]
        self.assertEqual(1, len(character_tasks))
        self.assertEqual(8, len(stroke_tasks))
        self.assertEqual("明", character_tasks[0]["scope_content"])

    def test_kaishu_record_is_not_reused_for_xingshu(self):
        request = AuthoringRequest(
            text="明",
            script_profile="xingshu",
            scenario="quiet_studio",
        )
        score, report = compose_score(request, knowledge_root=KNOWLEDGE_ROOT)
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertNotIn("stroke_plan", character)
        knowledge = report["character_knowledge"]["occurrences"][0]
        self.assertEqual("no_exact_character_sequence", knowledge["knowledge_status"])

    def test_unknown_glyph_remains_unresolved(self):
        request = AuthoringRequest(
            text="龘",
            script_profile="kaishu",
            scenario="quiet_studio",
        )
        score, report = compose_score(
            request,
            knowledge_root=Path("/__character_knowledge_test_empty__"),
        )
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertNotIn("stroke_plan", character)
        knowledge = report["character_knowledge"]["occurrences"][0]
        self.assertEqual("no_exact_character_sequence", knowledge["knowledge_status"])
        self.assertTrue(knowledge["gaps"])


@dataclass
class _FakePlan:
    task: str = "research"
    rationale: str = "Injected test agent."
    actions: list = field(default_factory=list)
    requires_human_review: bool = True


@dataclass
class _FakeAgentResult:
    status: str = "COMPLETED_WITH_REVIEW_REQUIRED"
    plan: _FakePlan = field(default_factory=_FakePlan)
    research: dict = field(default_factory=lambda: {
        "sources": [{"title": "Test source"}],
        "claims": [],
        "synthesis": {"status": "NEEDS_REVIEW"},
    })
    notation_proposals: list = field(default_factory=list)
    code_review: dict | None = None
    patch_draft: str = ""
    limitations: list = field(default_factory=list)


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
            use_web=True,
            agent=agent,
        )
        self.assertEqual("COMPLETED_WITH_REVIEW_REQUIRED", result["status"])
        self.assertEqual("research", agent.request.task)
        self.assertTrue(agent.request.use_web)
        self.assertIn("明", agent.request.instruction)
        self.assertIn("No agent output is automatically promoted", result["promotion_policy"])

    def test_composer_invokes_injected_agent_for_unresolved_character_knowledge(self):
        request = AuthoringRequest(
            text="龘",
            script_profile="kaishu",
            scenario="quiet_studio",
        )
        agent = _FakeAgent()
        _, report = compose_score(
            request,
            knowledge_root=Path("/__character_knowledge_test_empty__"),
            research_agent=agent,
            use_web_research=True,
        )
        self.assertIn("character_agent_research", report)
        self.assertEqual("龘", report["character_knowledge"]["occurrences"][0]["glyph"])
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
