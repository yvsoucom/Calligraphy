"""Tests for the evidence-aware hierarchical CWSR analysis task planner."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.notation_authoring.general_cwsr_composer import compose_score
from layer1_intelligence.notation_authoring.hierarchical_knowledge_analysis import (
    DOMAINS, build_hierarchical_analysis_plan, complete_hierarchical_analysis,
)
from layer1_intelligence.notation_authoring.libai_jingyesi_v1_2_1_scenarios import (
    REQUEST_DIR,
    compose_text_file,
    load_text_request,
)


class Request:
    title = "静夜思"
    style = None
    exemplar = None
    script_profile = "kaishu"


class TestHierarchicalKnowledgeAnalysis(unittest.TestCase):
    def setUp(self):
        # Build the analysis input through the current text-file -> general
        # composer path; do not depend on retired scenario builder functions.
        self.score, self.coverage_report = compose_text_file(
            REQUEST_DIR / "libai_jingyesi_quiet_studio.txt",
            expected_scenario="quiet_studio",
        )
        self.knowledge_root = Path("/__cwsr_test_no_knowledge_scan__")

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
        by_scope = {task["scope"]: task for task in plan["tasks"] if task["scope"] in {"whole_artwork", "page"}}
        self.assertEqual([], by_scope["whole_artwork"]["parent_context_ids"])
        self.assertEqual(["work-authored-work"], by_scope["page"]["parent_context_ids"])
        line = next(task for task in plan["tasks"] if task["scope"] == "line" and task["node_id"] == "line-1")
        self.assertEqual(["work-authored-work", "page-1"], line["parent_context_ids"])
        character = next(task for task in plan["tasks"] if task["scope"] == "character" and task["node_id"] == "line-1-char-1")
        self.assertEqual(
            ["work-authored-work", "page-1", "line-1"],
            character["parent_context_ids"],
        )

    def test_optional_stroke_tasks_are_created_only_when_requested(self):
        score = copy.deepcopy(self.score)
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        character["stroke_plan"] = {
            "plan_status": "partial",
            "strokes": [{
                "stroke_id": "stroke-1",
                "stroke_index": 1,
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
        self.assertEqual(1, len(stroke_tasks))
        self.assertEqual(
            ["work-authored-work", "page-1", "line-1", "line-1-char-1"],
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


    def test_only_explicit_complete_reviewed_exact_scope_findings_complete_tasks(self):
        plan = build_hierarchical_analysis_plan(self.score, Request(), knowledge_root=self.knowledge_root)
        target = next(task for task in plan["tasks"] if task["scope"] == "character")
        node_id = target["node_id"]
        records = [
            {"knowledge_id": "partial", "domain": "WORK", "scope": "character",
             "review_status": "reviewed", "coverage_complete": False,
             "applies_to": [node_id], "claim": "partial", "source_ids": ["src-1"]},
            {"knowledge_id": "framework", "domain": "RHYTHM", "scope": "character",
             "review_status": "reviewed", "coverage_complete": True, "coverage_level": "framework_only",
             "applies_to": [node_id], "claim": "general framework", "source_ids": ["src-2"]},
            {"knowledge_id": "wrong-node", "domain": "PERFORMANCE", "scope": "character",
             "review_status": "verified", "coverage_complete": True, "applies_to": ["another-character"],
             "claim": "not applicable", "source_ids": ["src-3"]},
            {"knowledge_id": "supported", "domain": "WORK", "scope": "character",
             "review_status": "reviewed", "coverage_complete": True, "coverage_level": "task_evidence",
             "applies_to": [node_id], "claim": "A scoped source-backed claim.",
             "source_ids": ["museum-record-1"], "limitations": "Does not establish brush execution."},
        ]
        result = complete_hierarchical_analysis(plan, records)
        completed_target = next(task for task in result["tasks"] if task["node_id"] == node_id)
        self.assertEqual("partial", completed_target["analysis_status"])
        self.assertEqual(["supported"], [finding["finding_id"] for finding in completed_target["findings"]])
        self.assertEqual("museum-record-1", completed_target["findings"][0]["source_refs"][0])
        self.assertFalse(result["analysis_complete"])

    def test_schema_invalid_score_is_rejected_before_task_generation(self):
        invalid = copy.deepcopy(self.score)
        invalid["schema_version"] = "wrong"
        with self.assertRaises(Exception):
            build_hierarchical_analysis_plan(invalid, Request(), knowledge_root=self.knowledge_root)

    def test_composer_applies_completed_findings_to_exact_score_scope(self):
        request = load_text_request(REQUEST_DIR / "libai_jingyesi_quiet_studio.txt")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            initial_score, _ = compose_score(request, knowledge_root=root)
            work_id = initial_score["work"]["work_id"]
            record = {
                "knowledge_id": "test-reviewed-work-finding", "domain": "WORK",
                "scope": "whole_artwork", "coverage_level": "task_evidence",
                "coverage_complete": True, "applies_to": [work_id], "review_status": "reviewed",
                "verification_status": "reviewed_not_independently_verified",
                "claim": "The work-level catalogue identity is supported by this test record.",
                "source_ids": ["test-catalogue-record"], "evidence_kind": "institutional_object_metadata",
                "limitations": "Does not support character stroke execution.", "rights": {"status": "unknown"},
            }
            (root / "reviewed-work.json").write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
            score, report = compose_score(request, knowledge_root=root)
            attributes = score["work"]["information"]["attributes"]
            findings = attributes["hierarchical_knowledge_findings"]
            self.assertEqual(1, len(findings))
            self.assertEqual("WORK", findings[0]["domain"])
            self.assertIn("test-catalogue-record", score["work"]["information"]["source_refs"])
            provenance_id = score["work"]["information"]["provenance_refs"][0]
            self.assertIn(provenance_id, {item["provenance_id"] for item in score["provenance"]})
            self.assertEqual(1, report["knowledge_findings_application"]["applied_count"])
            self.assertEqual(work_id, report["knowledge_findings_application"]["applied_findings"][0]["node_id"])

    def test_plan_never_claims_analysis_is_already_complete(self):
        plan = build_hierarchical_analysis_plan(
            self.score, Request(), knowledge_root=self.knowledge_root
        )
        self.assertFalse(plan["analysis_complete"])
        self.assertEqual(0, plan["completed_task_count"])
        self.assertIn("not verified", plan["evidence_policy"])


if __name__ == "__main__":
    unittest.main()
