"""Tests for the evidence-aware hierarchical CWSR analysis task planner."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
import copy
import unittest
from pathlib import Path

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    SCHEMA_ID, SCHEMA_VERSION, _taxonomy_pins,
)
from layer1_intelligence.notation_authoring.hierarchical_knowledge_analysis import (
    DOMAINS, build_hierarchical_analysis_plan,
)

EMPTY_KNOWLEDGE = Path("/__cwsr_test_no_knowledge_scan__")
GENERIC_TEXT = "甲乙丙丁戊\n己庚辛壬癸\n子丑寅卯辰\n巳午未申酉"
WORK_ID = "work-generic-hierarchy-test"


class Request:
    title = "Generic Hierarchy Test"
    style = None
    exemplar = None
    script_profile = "kaishu"


def build_analysis_only_score():
    """Build a structural draft without inventing character stroke sequences.

    These tests exercise the analysis planner, not score generation. Character
    stroke plans are deliberately absent so the planner can create research
    tasks for unresolved glyphs without treating them as verified notation.
    """
    lines = []
    for line_index, text in enumerate(GENERIC_TEXT.split("\n"), start=1):
        characters = [
            {
                "character_id": f"line-{line_index}-char-{character_index}",
                "character_index": character_index,
                "glyph": glyph,
                "character_form_type": "independent",
                "character_form_evidence": {
                    "evidence_status": "provisional",
                    "review_required": True,
                    "evidence_kind": "unreviewed analysis fixture; provisional binary classification",
                    "exact_glyph": glyph,
                    "source_refs": [],
                    "rationale": "Synthetic analysis fixture has no reviewed exact-glyph classification evidence.",
                },
            }
            for character_index, glyph in enumerate(text, start=1)
        ]
        lines.append({
            "line_id": f"line-{line_index}",
            "line_index": line_index,
            "text": text,
            "characters": characters,
        })
    return {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "score_id": "cwsr-generic-hierarchy-analysis-test",
        "score_version": "analysis-test",
        "taxonomy_versions": _taxonomy_pins(),
        "work": {
            "work_id": WORK_ID,
            "title": Request.title,
            "text": GENERIC_TEXT,
            "pages": [{
                "page_id": "page-1",
                "page_index": 1,
                "lines": lines,
            }],
        },
    }


class TestHierarchicalKnowledgeAnalysis(unittest.TestCase):
    def setUp(self):
        self.score = build_analysis_only_score()
        self.knowledge_root = EMPTY_KNOWLEDGE

    def test_creates_whole_page_line_and_every_character_task(self):
        plan = build_hierarchical_analysis_plan(
            self.score, Request(), knowledge_root=self.knowledge_root
        )
        tasks = plan["tasks"]
        self.assertEqual(1 + 1 + 4 + 20, len(tasks))
        self.assertEqual(26, plan["task_count"])
        self.assertEqual(
            ["whole_artwork", "page", "line", "character"],
            [task["scope"] for task in tasks[:4]],
        )
        self.assertEqual("whole_artwork", tasks[0]["scope"])
        self.assertEqual(20, sum(task["scope"] == "character" for task in tasks))

    def test_analysis_only_validation_accepts_partial_stroke_plan_carrier(self):
        score = copy.deepcopy(self.score)
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        character["stroke_plan"] = {
            "plan_status": "partial",
            "strokes": [{"stroke_id": "candidate-1", "stroke_index": 1}],
        }
        plan = build_hierarchical_analysis_plan(
            score, Request(), knowledge_root=self.knowledge_root
        )
        self.assertGreater(plan["task_count"], 0)

    def test_every_scope_requires_all_three_domains(self):
        plan = build_hierarchical_analysis_plan(
            self.score, Request(), knowledge_root=self.knowledge_root
        )
        for task in plan["tasks"]:
            self.assertEqual(list(DOMAINS), task["required_domains"])
            self.assertEqual(set(DOMAINS), set(task["domain_guidance"]))
            self.assertEqual("pending", task["analysis_status"])

    def test_child_tasks_reference_parent_context(self):
        plan = build_hierarchical_analysis_plan(
            self.score, Request(), knowledge_root=self.knowledge_root
        )
        by_scope = {
            task["scope"]: task for task in plan["tasks"]
            if task["scope"] in {"whole_artwork", "page"}
        }
        self.assertEqual([], by_scope["whole_artwork"]["parent_context_ids"])
        self.assertEqual([WORK_ID], by_scope["page"]["parent_context_ids"])
        line = next(
            task for task in plan["tasks"]
            if task["scope"] == "line" and task["node_id"] == "line-1"
        )
        self.assertEqual([WORK_ID, "page-1"], line["parent_context_ids"])
        character = next(
            task for task in plan["tasks"]
            if task["scope"] == "character" and task["node_id"] == "line-1-char-1"
        )
        self.assertEqual([WORK_ID, "page-1", "line-1"], character["parent_context_ids"])

    def test_stroke_tasks_cover_every_present_character_stroke_when_requested(self):
        score = copy.deepcopy(self.score)
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        character["stroke_plan"] = {
            "plan_status": "partial",
            "strokes": [{
                "stroke_id": "stroke-1", "stroke_index": 1,
                "information": {"epistemic_status": "unknown"},
            }],
        }
        without = build_hierarchical_analysis_plan(
            score, Request(), knowledge_root=self.knowledge_root
        )
        with_strokes = build_hierarchical_analysis_plan(
            score, Request(), knowledge_root=self.knowledge_root,
            include_optional_strokes=True,
        )
        self.assertFalse(any(t["scope"] == "stroke" for t in without["tasks"]))
        stroke_tasks = [t for t in with_strokes["tasks"] if t["scope"] == "stroke"]
        expected_strokes = sum(
            len(character.get("stroke_plan", {}).get("strokes", []))
            for page in score["work"]["pages"]
            for line in page["lines"]
            for character in line["characters"]
        )
        self.assertEqual(expected_strokes, len(stroke_tasks))
        self.assertEqual(
            [WORK_ID, "page-1", "line-1", "line-1-char-1"],
            stroke_tasks[0]["parent_context_ids"],
        )

    def test_every_actual_page_is_analyzed(self):
        score = copy.deepcopy(self.score)
        second = copy.deepcopy(score["work"]["pages"][0])
        second["page_id"] = "page-2"
        second["page_index"] = 2
        for li, line in enumerate(second["lines"], 1):
            line["line_id"] = f"page-2-line-{li}"
            for ci, char in enumerate(line["characters"], 1):
                char["character_id"] = f"page-2-line-{li}-char-{ci}"
        score["work"]["pages"].append(second)
        plan = build_hierarchical_analysis_plan(
            score, Request(), knowledge_root=self.knowledge_root
        )
        pages = [t for t in plan["tasks"] if t["scope"] == "page"]
        self.assertEqual({"page-1", "page-2"}, {t["node_id"] for t in pages})

    def test_plan_never_claims_analysis_is_already_complete(self):
        plan = build_hierarchical_analysis_plan(
            self.score, Request(), knowledge_root=self.knowledge_root
        )
        self.assertFalse(plan["analysis_complete"])
        self.assertEqual(0, plan["completed_task_count"])
        self.assertIn("not verified", plan["evidence_policy"])


if __name__ == "__main__":
    unittest.main()
