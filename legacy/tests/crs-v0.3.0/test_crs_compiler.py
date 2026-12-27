"""Regression tests for deterministic CWSR v1.2.1 to CRS compilation."""
from copy import deepcopy
import json
import unittest
from pathlib import Path

from layer3_implementation.crs.compiler import (
    compile_cwsr_score,
    compile_cwsr_score_to_crp_mapping,
)
from layer3_implementation.crs.validation import validate_crs_instance, validate_crs_references
from layer1_intelligence.notation_authoring.general_cwsr_composer import AuthoringRequest, _apply_spatial_annotations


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
    def test_phase_c_mapping_indexes_authoritative_score_without_mutation(self):
        root = Path(__file__).resolve().parents[1]
        score = json.loads((root / "layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_v1.2.1.json").read_text(encoding="utf-8"))
        before = deepcopy(score)
        mapping = compile_cwsr_score_to_crp_mapping(score)
        self.assertEqual(score, before)
        self.assertEqual(mapping["source_score"]["score_id"], score["score_id"])
        self.assertEqual(mapping["source_score"]["taxonomy_versions"], score["taxonomy_versions"])
        expected_strokes = sum(
            len(character.get("stroke_plan", {}).get("strokes", []))
            for page in score["work"]["pages"]
            for line in page["lines"]
            for character in line["characters"]
        )
        stroke_bindings = [
            item for item in mapping["semantic_bindings"]
            if item["source_record_kind"] == "stroke_type"
        ]
        self.assertEqual(len(stroke_bindings), expected_strokes)
        self.assertTrue(all(
            item["source_field_pointer"].endswith("/stroke_type_concept_id")
            and item["source_score_event_id"]
            and item["taxonomy_domain"] == "WORK"
            for item in stroke_bindings
        ))
        self.assertEqual(
            [item["source_order"] for item in mapping["semantic_bindings"]],
            list(range(len(mapping["semantic_bindings"]))),
        )
        self.assertEqual(mapping["executable_constraints"], [])

    def test_fixture_matches_compiler_source_digest_and_resolutions(self):
        root = Path(__file__).resolve().parents[1]
        score = json.loads((root / "layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_v1.2.1.json").read_text(encoding="utf-8"))
        fixture = json.loads((root / "layer3_implementation/crs/fixtures/libai_jingyesi_kaishu_v1.2.1.crs.json").read_text(encoding="utf-8"))
        self.assertEqual(fixture.get("crs_schema_version"), "0.3.0")
        compiled = compile_cwsr_score(score)
        validate_crs_instance(fixture)
        self.assertEqual(compiled, fixture)
        self.assertEqual(compiled["source_score"]["sha256"], fixture["source_score"]["sha256"])
        self.assertEqual(compiled["realization_hierarchy"]["resolved_layout"], fixture["realization_hierarchy"]["resolved_layout"])
        self.assertEqual(compiled["realization_hierarchy"]["resolved_components"], fixture["realization_hierarchy"]["resolved_components"])


    def test_nested_taxonomy_versions_scope_context_and_typed_refs(self):
        score = make_score()
        score["taxonomy_versions"] = {
            "taxonomy_manifest_version": "1.0.0",
            "domains": {"WORK": {"version": "1.2", "manifest": {"digest": "abc"}}},
        }
        score["work"]["pages"][0]["lines"][0]["rhythm"] = {"line_pattern": "authored"}
        score["work"]["pages"][0]["lines"][0]["characters"][0]["performance"] = {
            "character_method": "authored"
        }
        score["work"]["pages"][0]["lines"][0]["characters"][0]["stroke_plan"]["strokes"][0]["rhythm"] = {
            "relative_units": 2
        }
        result = compile_cwsr_score(score)
        self.assertEqual(result["source_score"]["taxonomy_versions"], score["taxonomy_versions"])
        root = result["source_hierarchy"]
        page, = root["children"]
        line, = page["children"]
        character, = line["children"]
        stroke, = character["children"]
        self.assertEqual(root["source_context"]["work"]["title"], "test")
        self.assertEqual(line["source_context"]["rhythm"], {"line_pattern": "authored"})
        self.assertEqual(character["source_context"]["performance"], {"character_method": "authored"})
        self.assertEqual(stroke["source_context"]["rhythm"], {"relative_units": 2})
        self.assertEqual(stroke["taxonomy_concept_refs"], [{
            "domain": "WORK", "concept_id": "WORK.stroke.dot"
        }])
        task = result["realization_graph"]["tasks"][0]
        self.assertNotIn("WORK.stroke.dot", task["provenance"]["source_refs"])

    def test_general_profile_does_not_invent_performer_material_or_spatial_choices(self):
        result = compile_cwsr_score(make_score())
        self.assertEqual(result["calligraphy_profile"], {})
        self.assertFalse(any("unselected." in str(value) for value in result["calligraphy_profile"].values()))
        validate_crs_instance(result)

    def test_dependency_edges_must_be_unique_and_use_supported_relations(self):
        result = compile_cwsr_score(make_score())
        task_id = result["realization_graph"]["tasks"][0]["task_id"]
        edge = {"from_task_id": task_id, "to_task_id": task_id, "relation": "precedes"}
        result["realization_graph"]["dependency_edges"] = [edge, edge]
        with self.assertRaisesRegex(ValueError, "duplicate dependency edge"):
            validate_crs_references(result)
        result["realization_graph"]["dependency_edges"] = [
            {"from_task_id": task_id, "to_task_id": task_id, "relation": "invented"}
        ]
        with self.assertRaisesRegex(ValueError, "unsupported dependency relation"):
            validate_crs_references(result)

    def test_dependency_graph_rejects_cycles(self):
        result = compile_cwsr_score(make_score())
        task_id = result["realization_graph"]["tasks"][0]["task_id"]
        result["realization_graph"]["dependency_edges"] = [
            {"from_task_id": task_id, "to_task_id": task_id, "relation": "requires"}
        ]
        with self.assertRaisesRegex(ValueError, "contains a cycle"):
            validate_crs_references(result)

    def test_compiler_does_not_infer_dependency_edges_from_hierarchy(self):
        result = compile_cwsr_score(make_score())
        self.assertEqual(result["realization_graph"]["dependency_edges"], [])



class SpatialNotationCompilerTests(unittest.TestCase):
    def test_composer_applies_optional_grid_and_geometry_without_overwriting_explicit_values(self):
        score = {"work": {"pages": [{"lines": [{"characters": [
            {"character_id": "c1", "glyph": "永", "layout": {"grid": {"system": "mizige"}},
             "geometry": {"start": {"x": 0.1, "y": 0.1}},
             "stroke_plan": {"strokes": [{"stroke_id": "s1", "stroke_index": 1}]}}
        ]}]}]}}
        request = AuthoringRequest(text="永", composition={
            "grid": {"system": "jiugongge", "rows": 3, "columns": 3},
            "character_geometry": {"c1": {"start": {"x": 0.2, "y": 0.2}}},
            "stroke_geometry": {"s1": {"start": {"x": 0.3, "y": 0.3}}},
        })
        _apply_spatial_annotations(score, request)
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertEqual(character["layout"]["grid"]["system"], "mizige")
        self.assertEqual(character["geometry"]["start"]["x"], 0.1)
        self.assertEqual(character["stroke_plan"]["strokes"][0]["geometry"]["start"]["x"], 0.3)

    def test_relative_points_scale_once_and_jiugong_refines_to_nine_by_nine(self):
        score = make_score()
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        character["size"] = {"mode": "uniform", "relative_scale": 0.5, "origin": "explicit"}
        character["layout"] = {"grid": {"system": "jiugongge", "rows": 3, "columns": 3, "origin": "explicit"}}
        character["stroke_plan"]["strokes"][0]["geometry"] = {
            "coordinate_space": "character_normalized",
            "start": {"x": 0.25, "y": 0.2},
            "end": {"x": 0.75, "y": 0.8},
        }
        before = deepcopy(score)
        result = compile_cwsr_score(score, grid_subdivisions_per_cell=3)
        realized = result["realization_hierarchy"]["pages"][0]["lines"][0]["characters"][0]
        self.assertEqual(realized["spatial_frame"]["grid"]["system"], "jiugongge")
        self.assertEqual(realized["spatial_frame"]["computational_refinement"]["effective_rows"], 9)
        self.assertEqual(realized["spatial_frame"]["computational_refinement"]["effective_columns"], 9)
        geometry = realized["strokes"][0]["relative_geometry"]
        self.assertEqual(geometry["scaled_local_points"][0]["x"], 0.125)
        self.assertEqual(geometry["scaled_local_points"][0]["y"], 0.1)
        self.assertTrue(geometry["scale_applied_once"])
        self.assertEqual(score, before)
        validate_crs_instance(result)

    def test_missing_geometry_stays_unresolved(self):
        result = compile_cwsr_score(make_score())
        stroke = result["realization_hierarchy"]["pages"][0]["lines"][0]["characters"][0]["strokes"][0]
        self.assertEqual(stroke["geometry_status"], "unresolved")
        self.assertNotIn("relative_geometry", stroke)
        validate_crs_instance(result)

    def test_unreviewed_knowledge_is_not_promoted(self):
        def resolver(**_kwargs):
            return {"stroke_geometry": {"s1": {"start": {"x": 0.2, "y": 0.3}}},
                    "evidence": {"status": "PROPOSED", "source_refs": ["unreviewed"]}}
        result = compile_cwsr_score(make_score(), knowledge_resolver=resolver)
        stroke = result["realization_hierarchy"]["pages"][0]["lines"][0]["characters"][0]["strokes"][0]
        self.assertEqual(stroke["geometry_status"], "unresolved")

    def test_reviewed_knowledge_can_fill_only_missing_geometry(self):
        def resolver(**_kwargs):
            return {"stroke_geometry": {"s1": {"start": {"x": 0.2, "y": 0.3}}},
                    "evidence": {"status": "SOURCE_SUPPORTED", "source_refs": ["reviewed-exemplar"]}}
        result = compile_cwsr_score(make_score(), knowledge_resolver=resolver)
        stroke = result["realization_hierarchy"]["pages"][0]["lines"][0]["characters"][0]["strokes"][0]
        self.assertEqual(stroke["geometry_status"], "candidate")
        self.assertEqual(stroke["relative_geometry"]["normalized_geometry"]["evidence"]["source_refs"], ["reviewed-exemplar"])

    def test_explicit_geometry_takes_priority_over_reviewed_knowledge(self):
        score = make_score()
        score["work"]["pages"][0]["lines"][0]["characters"][0]["stroke_plan"]["strokes"][0]["geometry"] = {
            "start": {"x": 0.7, "y": 0.6}
        }
        def resolver(**_kwargs):
            return {"stroke_geometry": {"s1": {"start": {"x": 0.1, "y": 0.1}}},
                    "evidence": {"status": "VALIDATED", "source_refs": ["other-exemplar"]}}
        result = compile_cwsr_score(score, knowledge_resolver=resolver)
        geometry = result["realization_hierarchy"]["pages"][0]["lines"][0]["characters"][0]["strokes"][0]["relative_geometry"]
        self.assertEqual(geometry["normalized_geometry"]["start"], {"x": 0.7, "y": 0.6})



class CWSRToCRPSemanticMappingTests(unittest.TestCase):
    def _annotated_score(self):
        score = make_score()
        score["taxonomy_versions"]["taxonomy_manifest_version"] = "manifest-1"
        work = score["work"]
        work["work_concept_annotations"] = [{
            "annotation_id": "work-annotation-1",
            "concept_id": "cwsr.work.composition.balance",
            "value": {"display": {"concept_id": "not-a-taxonomy-reference"}},
        }]
        work["rhythm"] = {"annotations": [{
            "annotation_id": "work-rhythm-1",
            "concept_id": "cwsr.rhythm.work.pacing",
        }]}
        work["performance"] = {"events": [{
            "event_id": "work-performance-1",
            "concept_id": "cwsr.performance.calligrapher.preparation",
        }]}
        page = work["pages"][0]
        page["composition"] = [{
            "annotation_id": "page-composition-1",
            "concept_id": "cwsr.work.composition.margin",
        }]
        page["work_relations"] = [{
            "relation_id": "page-relation-1",
            "from_id": "p1",
            "to_id": "l1",
            "concept_id": "cwsr.work.relation.contains",
            "value": {"classification": "authored"},
            "epistemic_status": "authored",
        }]
        line = page["lines"][0]
        line["flow"] = [{
            "annotation_id": "line-flow-1",
            "concept_id": "cwsr.work.flow.continuity",
        }]
        character = line["characters"][0]
        character["structure"] = [{
            "annotation_id": "character-structure-1",
            "concept_id": "cwsr.work.structure.left_right",
        }]
        character["layout"] = {"writing_mode": "vertical"}
        character["components"] = [{
            "component_id": "component-1",
            "glyph": "亻",
            "decomposition_status": "candidate",
            "origin": "explicit",
        }]
        stroke = character["stroke_plan"]["strokes"][0]
        stroke["stroke_type_concept_id"] = "cwsr.work.stroke.dot"
        stroke["work_concept_annotations"] = [{
            "annotation_id": "stroke-work-1",
            "concept_id": "cwsr.work.stroke.start_appearance",
        }]
        stroke["rhythm"] = {"annotations": [{
            "annotation_id": "stroke-rhythm-1",
            "concept_id": "cwsr.rhythm.stroke.duration",
        }]}
        stroke["performance"] = {"events": [{
            "event_id": "stroke-performance-1",
            "concept_id": "cwsr.performance.brush.entry",
        }]}
        return score

    def test_maps_all_supported_semantic_domains_with_exact_source_trace(self):
        score = self._annotated_score()
        before = deepcopy(score)
        result = compile_cwsr_score_to_crp_mapping(score)
        self.assertEqual(score, before)
        self.assertEqual(result["source_score"]["taxonomy_versions"], score["taxonomy_versions"])
        self.assertEqual(result["compiler"]["mapping_ruleset_version"], "1.0.0")
        self.assertEqual(result["executable_constraints"], [])
        self.assertEqual(len(result["semantic_bindings"]), 11)
        self.assertFalse(any(
            item["source_field_pointer"].endswith("/value/display/concept_id")
            for item in result["semantic_bindings"]
        ))

        by_pointer = {
            item["source_field_pointer"]: item
            for item in result["semantic_bindings"]
        }
        work_annotation = by_pointer[
            "/work/work_concept_annotations/0/concept_id"
        ]
        self.assertEqual(work_annotation["taxonomy_domain"], "WORK")
        self.assertEqual(work_annotation["taxonomy_version"], "1")
        self.assertEqual(work_annotation["source_score_event_id"], "work-annotation-1")
        self.assertEqual(work_annotation["source_scope_type"], "WORK")
        self.assertEqual(work_annotation["source_scope_id"], "w1")
        self.assertEqual(
            work_annotation["mapping_rule_id"],
            "cwsr-v1.2.1.work-semantic-binding",
        )

        rhythm = by_pointer[
            "/work/rhythm/annotations/0/concept_id"
        ]
        self.assertEqual(rhythm["taxonomy_domain"], "RHYTHM")
        self.assertEqual(rhythm["source_score_event_id"], "work-rhythm-1")

        performance = by_pointer[
            "/work/performance/events/0/concept_id"
        ]
        self.assertEqual(performance["taxonomy_domain"], "PERFORMANCE")
        self.assertEqual(performance["source_score_event_id"], "work-performance-1")

        relation = by_pointer[
            "/work/pages/0/work_relations/0/concept_id"
        ]
        self.assertEqual(relation["source_score_event_id"], "page-relation-1")
        self.assertEqual(relation["source_record_kind"], "relation")

        stroke_type = by_pointer[
            "/work/pages/0/lines/0/characters/0/stroke_plan/strokes/0/stroke_type_concept_id"
        ]
        self.assertEqual(stroke_type["source_score_event_id"], "s1")
        self.assertEqual(stroke_type["source_scope_type"], "STROKE")

        scope_pairs = {
            (item["scope_type"], item["scope_id"])
            for item in result["source_scopes"]
        }
        self.assertEqual(scope_pairs, {
            ("WORK", "w1"), ("PAGE", "p1"), ("LINE", "l1"),
            ("CHARACTER", "c1"), ("LAYOUT", None),
            ("COMPONENT", "component-1"), ("STROKE", "s1"),
        })
        layout_scope = next(
            item for item in result["source_scopes"]
            if item["scope_type"] == "LAYOUT"
        )
        self.assertEqual(
            layout_scope["source_pointer"],
            "/work/pages/0/lines/0/characters/0/layout",
        )
        self.assertEqual(layout_scope["owner_scope_id"], "c1")
        self.assertEqual(
            [item["source_order"] for item in result["semantic_bindings"]],
            list(range(11)),
        )

    def test_mapping_is_deterministic_and_does_not_create_constraints(self):
        score = self._annotated_score()
        first = compile_cwsr_score_to_crp_mapping(score)
        second = compile_cwsr_score_to_crp_mapping(score)
        self.assertEqual(first, second)
        self.assertEqual(first["executable_constraints"], [])
        self.assertIn("does not invent", compile_cwsr_score_to_crp_mapping.__doc__)

    def test_rejects_missing_domain_taxonomy_version(self):
        score = self._annotated_score()
        del score["taxonomy_versions"]["domains"]["PERFORMANCE"]
        with self.assertRaisesRegex(ValueError, "PERFORMANCE"):
            compile_cwsr_score_to_crp_mapping(score)

    def test_rejects_concept_domain_mismatch(self):
        score = self._annotated_score()
        score["work"]["work_concept_annotations"][0]["concept_id"] = (
            "cwsr.rhythm.work.pacing"
        )
        with self.assertRaisesRegex(ValueError, "expected WORK"):
            compile_cwsr_score_to_crp_mapping(score)




if __name__ == "__main__":
    unittest.main()
