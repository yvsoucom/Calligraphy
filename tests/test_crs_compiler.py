"""Regression tests for deterministic CWSR v1.2.1 to CRS compilation."""
from copy import deepcopy
import json
import unittest
from pathlib import Path

from layer3_implementation.crs.compiler import compile_cwsr_score
from layer3_implementation.crs.validation import validate_crs_references


def make_score():
    return {
        "schema_id": "cwsr.calligraphy_score",
        "schema_version": "1.2.1",
        "score_id": "test-score",
        "score_version": "1",
        "taxonomy_versions": {"domains": {"WORK": "1", "RHYTHM": "1", "PERFORMANCE": "1"}},
        "metadata": {"title": "test"},
        "work": {
            "work_id": "w1",
            "title": "test",
            "pages": [{
                "page_id": "p1",
                "lines": [{
                    "line_id": "l1",
                    "characters": [{
                        "character_id": "c1",
                        "glyph": "永",
                        "stroke_plan": {"strokes": [{
                            "stroke_id": "s1",
                            "stroke_index": 1,
                            "stroke_type_concept_id": "WORK.stroke.dot",
                            "rhythm": {},
                            "performance": {},
                        }]},
                    }],
                }],
            }],
        },
    }


class CompilerTests(unittest.TestCase):
    def test_deterministic_and_non_mutating(self):
        score = make_score()
        before = deepcopy(score)
        first = compile_cwsr_score(score)
        second = compile_cwsr_score(score)
        self.assertEqual(first, second)
        self.assertEqual(score, before)
        self.assertEqual(first["source_score"]["schema_version"], "1.2.1")

    def test_hierarchy_and_source_pointers_preserved(self):
        result = compile_cwsr_score(make_score())
        root = result["source_hierarchy"]
        page = root["children"][0]
        line = page["children"][0]
        character = line["children"][0]
        stroke = character["children"][0]
        self.assertEqual([root["node_type"], page["node_type"], line["node_type"],
                          character["node_type"], stroke["node_type"]],
                         ["work", "page", "line", "character", "stroke"])
        self.assertEqual(stroke["source_pointer"],
                         "/work/pages/0/lines/0/characters/0/stroke_plan/strokes/0")
        validate_crs_references(result)

    def test_empty_page_information_does_not_create_page_task(self):
        result = compile_cwsr_score(make_score())
        self.assertFalse(any(task["task_type"] == "calligraphy.page_realization_requirements"
                             for task in result["realization_graph"]["tasks"]))

    def test_explicit_page_requirement_creates_page_task(self):
        score = make_score()
        score["work"]["pages"][0]["realization_requirements"] = {
            "layout_constraint": {"alignment": "center"}
        }
        result = compile_cwsr_score(score)
        page_tasks = [task for task in result["realization_graph"]["tasks"]
                      if task["task_type"] == "calligraphy.page_realization_requirements"]
        self.assertEqual(len(page_tasks), 1)
        self.assertEqual(page_tasks[0]["provenance"]["origin"], "explicit")

    def test_rejects_other_schema_versions(self):
        score = make_score()
        score["schema_version"] = "1.3.0"
        with self.assertRaises(ValueError):
            compile_cwsr_score(score)

    def test_no_invented_geometry(self):
        result = compile_cwsr_score(make_score())
        task = result["realization_graph"]["tasks"][0]
        self.assertEqual(task["status"], "partially_resolved")
        self.assertIn("trajectory", task["unresolved_features"][0]["feature_id"])
        self.assertEqual(
            result["realization_hierarchy"]["pages"][0]["lines"][0]["characters"][0]["strokes"][0]["geometry_status"],
            "unresolved",
        )





class LayoutAndComponentCompilerTests(unittest.TestCase):
    def test_layout_and_component_resolution_are_non_mutating(self):
        score = make_score()
        score["work"]["layout"] = {"writing_mode": "vertical", "origin": "composer_default"}
        before = deepcopy(score)
        result = compile_cwsr_score(score)
        self.assertEqual(result["realization_hierarchy"]["resolved_layout"]["layout"]["writing_mode"], "vertical")
        self.assertEqual(result["realization_hierarchy"]["resolved_components"][0]["status"], "whole_character_fallback")
        self.assertEqual(score, before)



class LiBaiCRSFixtureParityTests(unittest.TestCase):
    def test_fixture_matches_compiler_source_digest_and_resolutions(self):
        root = Path(__file__).resolve().parents[1]
        score = json.loads((root / "layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_v1.2.1.json").read_text(encoding="utf-8"))
        fixture = json.loads((root / "layer3_implementation/crs/fixtures/libai_jingyesi_kaishu_v1.2.1.crs.json").read_text(encoding="utf-8"))
        compiled = compile_cwsr_score(score)
        self.assertEqual(compiled["source_score"]["sha256"], fixture["source_score"]["sha256"])
        self.assertEqual(compiled["realization_hierarchy"]["resolved_layout"], fixture["realization_hierarchy"]["resolved_layout"])
        self.assertEqual(compiled["realization_hierarchy"]["resolved_components"], fixture["realization_hierarchy"]["resolved_components"])

if __name__ == "__main__":
    unittest.main()
