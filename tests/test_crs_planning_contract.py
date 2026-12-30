# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

"""Focused tests for the typed CRS/CRP v0.4.0 contract primitives."""

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from layer3_implementation.crs.planning.alternatives import (
    AlternativeCandidate, AlternativeGroup, AlternativeState, SelectionMode,
)
from layer3_implementation.crs.planning.constraints import (
    Constraint, EpistemicStatus, SemanticBinding,
)
from layer3_implementation.crs.planning.frames import (
    CoordinateFrame, CoordinateTransform, FrameKind, require_transform,
    validate_frame_graph,
)
from layer3_implementation.crs.planning.models import (
    CharacterPlan, CharacterRealizationPlan, PlanStatus, RelationGraph, UncertaintySet,
)
from layer3_implementation.crs.planning.provenance import (
    DerivationActivity, IdentityKind, PinnedIdentity, ProvenanceRecord,
)
from layer3_implementation.crs.planning.relations import (
    Interval, Operand, OperandKind, Relation, RelationKind,
)


class CoordinateFrameTests(unittest.TestCase):
    def test_grid_requires_one_explicit_anchor(self):
        with self.assertRaisesRegex(ValueError, "exactly one declared anchor"):
            CoordinateFrame("grid", FrameKind.GRID)
        with self.assertRaisesRegex(ValueError, "not parent_frame_id"):
            CoordinateFrame("grid", FrameKind.GRID, parent_frame_id="char",
                            grid_anchor_frame_id="char")

    def test_frame_graph_checks_parent_types_references_and_cycles(self):
        page = CoordinateFrame("page", FrameKind.PAGE)
        layout = CoordinateFrame("layout", FrameKind.LAYOUT, parent_frame_id="page")
        line = CoordinateFrame("line", FrameKind.LINE, parent_frame_id="layout")
        char = CoordinateFrame("char", FrameKind.CHARACTER, parent_frame_id="line")
        grid = CoordinateFrame("grid", FrameKind.GRID, grid_anchor_frame_id="char")
        validate_frame_graph((page, layout, line, char, grid))
        with self.assertRaisesRegex(ValueError, "unknown parent/anchor"):
            validate_frame_graph((CoordinateFrame("bad", FrameKind.LAYOUT, parent_frame_id="missing"),))
        with self.assertRaisesRegex(ValueError, "invalid parent kind"):
            validate_frame_graph((page, CoordinateFrame("bad", FrameKind.COMPONENT, parent_frame_id="page")))
        a = CoordinateFrame("a", FrameKind.COMPONENT, parent_frame_id="b")
        b = CoordinateFrame("b", FrameKind.COMPONENT, parent_frame_id="a")
        with self.assertRaisesRegex(ValueError, "cycle"):
            validate_frame_graph((a, b))

    def test_transform_is_invertible_and_composes_explicitly(self):
        first = CoordinateTransform("t1", "a", "b", (2, 0, 0, 2, 1, 1))
        second = CoordinateTransform("t2", "b", "c", (1, 0, 0, 1, 3, 4))
        self.assertEqual(first.then(second).apply((1, 1)), (6, 7))
        with self.assertRaisesRegex(ValueError, "invertible"):
            CoordinateTransform("singular", "a", "b", (1, 2, 2, 4, 0, 0))
        with self.assertRaisesRegex(ValueError, "do not compose"):
            first.then(CoordinateTransform("other", "x", "y", (1, 0, 0, 1, 0, 0)))
        with self.assertRaisesRegex(ValueError, "same-frame identity"):
            require_transform({}, "a", "a")


class RelationContractTests(unittest.TestCase):
    def operand(self, suffix, kind):
        return Operand("op-" + suffix, kind, "ref-" + suffix)

    def test_crossing_relations_require_paths(self):
        Relation("cross", RelationKind.CROSSES,
                 (self.operand("a", OperandKind.PATH), self.operand("b", OperandKind.PATH)))
        with self.assertRaisesRegex(ValueError, "requires path operands"):
            Relation("bad-cross", RelationKind.CROSSES,
                     (self.operand("x", OperandKind.REGION), self.operand("y", OperandKind.REGION)))

    def test_near_and_spacing_require_nonnegative_typed_distances(self):
        operands = (self.operand("a", OperandKind.POINT), self.operand("b", OperandKind.REGION))
        Relation("near", RelationKind.NEAR, operands, value=2.0, units="normalized")
        with self.assertRaisesRegex(ValueError, "explicit distance"):
            Relation("missing", RelationKind.NEAR, operands, value=2.0)
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            Relation("negative", RelationKind.SPACING, operands, value=-1.0, units="px")
        with self.assertRaisesRegex(ValueError, "cannot include negative"):
            Relation("negative-range", RelationKind.NEAR, operands,
                     value=Interval(-1, 2, units="px"), units="px")

    def test_proportion_and_negative_space_have_explicit_value_semantics(self):
        regions = (self.operand("a", OperandKind.REGION), self.operand("b", OperandKind.REGION))
        Relation("ratio", RelationKind.PROPORTION, regions, value=1.5)
        with self.assertRaisesRegex(ValueError, "positive numeric ratio"):
            Relation("bad-ratio", RelationKind.PROPORTION, regions, value=0)
        with self.assertRaisesRegex(ValueError, "explicit units"):
            Relation("area", RelationKind.NEGATIVE_SPACE,
                     (self.operand("space", OperandKind.REGION),), value=0.25)
        Relation("area-ok", RelationKind.NEGATIVE_SPACE,
                 (self.operand("space-ok", OperandKind.REGION),), value=0.25, units="normalized_area")

    def test_interval_units_and_relation_arity_are_checked(self):
        operands = (self.operand("a", OperandKind.POINT), self.operand("b", OperandKind.POINT))
        with self.assertRaisesRegex(ValueError, "units must agree"):
            Relation("mismatch", RelationKind.SPACING, operands,
                     value=Interval(1, 2, units="px"), units="normalized")
        with self.assertRaisesRegex(ValueError, "exactly two"):
            Relation("one", RelationKind.OVERLAPS, (self.operand("only", OperandKind.REGION),))
        self.assertNotIn("aligned", {kind.value for kind in RelationKind})


class SemanticBindingTests(unittest.TestCase):
    def test_binding_requires_exact_domain_version_and_json_pointer(self):
        SemanticBinding("WORK", "cwsr.work.position", "1.0.0", "map-1", "1.0")
        with self.assertRaisesRegex(ValueError, "taxonomy_domain"):
            SemanticBinding("GEOMETRY", "x", "1", "m", "1")
        with self.assertRaisesRegex(ValueError, "JSON Pointer"):
            SemanticBinding("WORK", "x", "1", "m", "1", source_field_pointer="field")

    def test_constraints_allow_absent_binding_and_default_no_inheritance(self):
        relation = Relation("inside", RelationKind.INSIDE, (
            Operand("a", OperandKind.REGION, "region-a"),
            Operand("b", OperandKind.REGION, "region-b"),
        ))
        constraint = Constraint("c1", "character-1", relation, EpistemicStatus.AUTHORED)
        self.assertIsNone(constraint.semantic_binding)
        self.assertIsNone(constraint.inheritance_policy_id)


class AlternativeTests(unittest.TestCase):
    def test_decisions_require_review_and_single_select_is_enforced(self):
        with self.assertRaisesRegex(ValueError, "review event"):
            AlternativeCandidate("a", "1", AlternativeState.SELECTED)
        a = AlternativeCandidate("a", "1", AlternativeState.SELECTED, review_event_ids=("review-1",))
        b = AlternativeCandidate("b", "1", AlternativeState.SELECTED, review_event_ids=("review-2",))
        with self.assertRaisesRegex(ValueError, "multiple selected"):
            AlternativeGroup("g", "1", SelectionMode.SINGLE, (a, b), "decision-1")
        AlternativeGroup("g2", "1", SelectionMode.MULTI, (a, b), "decision-1")

    def test_dependencies_must_exist_and_be_acyclic(self):
        with self.assertRaisesRegex(ValueError, "unknown dependencies"):
            AlternativeGroup("g", "1", SelectionMode.SINGLE,
                             (AlternativeCandidate("a", "1", depends_on=("missing",)),))
        a = AlternativeCandidate("a", "1", depends_on=("b",))
        b = AlternativeCandidate("b", "1", depends_on=("a",))
        with self.assertRaisesRegex(ValueError, "cycle"):
            AlternativeGroup("g", "1", SelectionMode.MULTI, (a, b))


class ProvenanceTests(unittest.TestCase):
    def test_algorithm_must_be_pinned_and_all_references_resolve(self):
        source = PinnedIdentity(IdentityKind.SOURCE_SCORE, "score", "v1")
        algorithm = PinnedIdentity(IdentityKind.ALGORITHM, "solver", "v2")
        activity = DerivationActivity("run-1", algorithm, ("score",), ("plan",))
        plan = PinnedIdentity(IdentityKind.PLAN, "plan", "v1")
        with self.assertRaisesRegex(ValueError, "algorithm must be present"):
            ProvenanceRecord("p1", (source, plan), (activity,))
        record = ProvenanceRecord("p2", (source, algorithm, plan), (activity,))
        self.assertEqual(record.activities, (activity,))

    def test_duplicate_identities_bad_checksums_and_missing_refs_are_rejected(self):
        item = PinnedIdentity(IdentityKind.SOURCE_SCORE, "score", "v1")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            ProvenanceRecord("p", (item, item))
        with self.assertRaisesRegex(ValueError, "64 hexadecimal"):
            PinnedIdentity(IdentityKind.SOURCE_SCORE, "bad", "v1", sha256="xyz")
        algorithm = PinnedIdentity(IdentityKind.ALGORITHM, "alg", "1")
        activity = DerivationActivity("run", algorithm, ("missing",), ("output",))
        with self.assertRaisesRegex(ValueError, "unknown provenance identities"):
            ProvenanceRecord("p", (algorithm,), (activity,))


class PlanModelTests(unittest.TestCase):
    def test_character_status_requires_explicit_unresolved_reason(self):
        with self.assertRaisesRegex(ValueError, "requires explicit reasons"):
            CharacterPlan("char", "event", "frame", None, PlanStatus.UNRESOLVED)
        with self.assertRaisesRegex(ValueError, "cannot carry unresolved"):
            CharacterPlan("char", "event", "frame", None, PlanStatus.READY, unresolved_reasons=("unknown",))
        CharacterPlan("char", "event", "frame", None, PlanStatus.UNRESOLVED,
                      unresolved_reasons=("insufficient evidence",))

    def test_plan_rejects_duplicate_top_level_ids(self):
        source = PinnedIdentity(IdentityKind.SOURCE_SCORE, "score", "v1")
        provenance = ProvenanceRecord("p", (source,))
        frame = CoordinateFrame("page", FrameKind.PAGE)
        char = CharacterPlan("char", "event", "page", None, PlanStatus.UNRESOLVED,
                             unresolved_reasons=("not resolved",))
        with self.assertRaisesRegex(ValueError, "frame IDs must be unique"):
            CharacterRealizationPlan("plan", "0.4.0", "score", PlanStatus.UNRESOLVED,
                (frame, frame), (), (), (char,), RelationGraph(), provenance, UncertaintySet())


class CRS040SchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema_path = Path("layer3_implementation/crs/schemas/crs-core-v0.4.0.schema.json")
        cls.schema = json.loads(schema_path.read_text(encoding="utf-8"))
        vocab_path = schema_path.with_name("crs-vocabulary.schema.json")
        cls.vocabulary = json.loads(vocab_path.read_text(encoding="utf-8"))
        cls.registry = Registry().with_resource(
            cls.vocabulary["$id"], Resource.from_contents(cls.vocabulary)
        )
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema, registry=cls.registry)

    def minimal_plan(self):
        return {
            "crs_schema_id": "crs.realization_specification",
            "crs_schema_version": "0.4.0",
            "plan_id": "plan-1",
            "plan_version": "0.4.0",
            "source_score_ref": "score-1",
            "status": "UNRESOLVED",
            "frames": [],
            "transforms": [],
            "constraints": [],
            "characters": [],
            "relations": [],
            "provenance": {"record_id": "prov-1", "identities": [], "activities": []},
            "uncertainty": {"unresolved_constraint_ids": [], "alternative_groups": [], "diagnostics": []},
        }

    def test_schema_is_valid_and_accepts_minimal_plan_with_omitted_optional_fields(self):
        self.assertEqual(self.schema["properties"]["crs_schema_version"]["const"], "0.4.0")
        self.assertEqual(list(self.validator.iter_errors(self.minimal_plan())), [])

    def test_schema_rejects_wrong_version_extra_properties_and_unanchored_grid(self):
        plan = self.minimal_plan()
        plan["crs_schema_version"] = "0.3.0"
        self.assertTrue(list(self.validator.iter_errors(plan)))
        plan = self.minimal_plan()
        plan["unexpected"] = True
        self.assertTrue(list(self.validator.iter_errors(plan)))
        plan = self.minimal_plan()
        plan["frames"] = [{"frame_id": "grid", "kind": "GRID", "origin": "upper_left",
                           "x_axis": "right", "y_axis": "down", "units": "normalized"}]
        self.assertTrue(list(self.validator.iter_errors(plan)))

    def test_schema_and_python_vocabularies_match(self):
        relation_enum = {
            item["const"] for item in self.vocabulary["$defs"]["relationKind"]["oneOf"]
        }
        operand_enum = {
            item["const"] for item in self.vocabulary["$defs"]["operandKind"]["oneOf"]
        }
        self.assertEqual(relation_enum, {kind.value for kind in RelationKind})
        self.assertEqual(operand_enum, {kind.value for kind in OperandKind})
        self.assertNotIn("aligned", relation_enum)
        self.assertIn("PATH", operand_enum)

    def test_schema_accepts_path_crossing_and_rejects_aligned(self):
        plan = self.minimal_plan()
        plan["relations"] = [{
            "relation_id": "cross-1", "kind": "crosses",
            "operands": [
                {"operand_id": "a", "kind": "PATH", "reference_id": "path-a"},
                {"operand_id": "b", "kind": "PATH", "reference_id": "path-b"},
            ],
        }]
        self.assertEqual(list(self.validator.iter_errors(plan)), [])
        plan["relations"][0]["kind"] = "aligned"
        self.assertTrue(list(self.validator.iter_errors(plan)))


if __name__ == "__main__":
    unittest.main()
