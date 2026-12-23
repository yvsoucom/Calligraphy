"""Regression tests for the reusable compositional resolver."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations
import unittest

from layer1_intelligence.notation_authoring.compositional_resolver import (
    accept_resolution, audit_resolution, build_precedence_graph,
    evidence_applies, is_usable_by_composer,
)


def source(evidence_id, claim_type, **extra):
    value = {
        "evidence_id": evidence_id, "source_id": "standard-1",
        "publisher": "National standards body", "title": "Stroke order standard",
        "url": "https://example.org/standard", "claim_type": claim_type,
        "locator": "section 4", "jurisdiction": "CN",
        "script_profile": "kaishu", "character_form": "simplified",
        "rights_status": "metadata_only",
    }
    value.update(extra)
    return value


def four_part_fixture():
    components = [
        {"component_id": "1", "position": "upper_left", "decomposition_evidence_refs": ["decomp"]},
        {"component_id": "2", "position": "lower_left", "decomposition_evidence_refs": ["decomp"]},
        {"component_id": "3", "position": "upper_right", "decomposition_evidence_refs": ["decomp"]},
        {"component_id": "4", "position": "lower_right", "decomposition_evidence_refs": ["decomp"]},
    ]
    evidence = [
        source("decomp", "decomposition"),
        source("xy", "cross_component_order",
               rule_family="left_to_right_top_to_bottom"),
    ]
    return components, evidence


class CompositionalResolverTests(unittest.TestCase):
    def resolve(self, components, evidence, **kwargs):
        return build_precedence_graph(
            components, evidence, script_profile="kaishu",
            character_form="simplified", jurisdiction="CN", **kwargs,
        )

    def test_four_quadrants_produce_partial_order_not_fixed_total_order(self):
        components, evidence = four_part_fixture()
        result = self.resolve(components, evidence)
        self.assertEqual(result["resolution_status"], "multiple_valid_orders")
        self.assertEqual(
            {tuple(order) for order in result["candidate_orders"]},
            {("1", "2", "3", "4"), ("1", "3", "2", "4")},
        )
        self.assertEqual(len(result["edges"]), 4)

    def test_extra_sourced_rule_can_resolve_unique_order(self):
        components, evidence = four_part_fixture()
        evidence.append(source(
            "column_before_row", "cross_component_order",
            precedence=[{"before": "2", "after": "3"}],
        ))
        result = self.resolve(components, evidence)
        self.assertEqual(result["resolution_status"], "unique_order")
        self.assertEqual(result["candidate_orders"], [["1", "2", "3", "4"]])

    def test_two_part_layout_does_not_get_an_unsupported_default_order(self):
        components = [
            {"component_id": "left", "position": "left", "decomposition_evidence_refs": ["decomp"]},
            {"component_id": "right", "position": "right", "decomposition_evidence_refs": ["decomp"]},
        ]
        result = self.resolve(components, [source("decomp", "decomposition")])
        self.assertEqual(result["resolution_status"], "multiple_valid_orders")
        self.assertEqual(
            {tuple(order) for order in result["candidate_orders"]},
            {("left", "right"), ("right", "left")},
        )

    def test_sourced_exception_overrides_only_named_general_rule(self):
        components, evidence = four_part_fixture()
        evidence.append(source(
            "closure_exception", "exception_rule",
            applies_when={"component_ids": ["1", "2", "3", "4"], "component_count": 4},
            overrides_rule_ids=["horizontal_left_to_right"],
            precedence=[{"before": "4", "after": "1"}],
        ))
        result = self.resolve(components, evidence)
        self.assertEqual(result["resolution_status"], "unique_order")
        self.assertEqual(result["candidate_orders"], [["3", "4", "1", "2"]])
        self.assertEqual(result["overridden_general_rule_ids"], ["horizontal_left_to_right"])
        self.assertTrue(all(edge["rule_id"] != "horizontal_left_to_right"
                            for edge in result["edges"]))

    def test_exception_is_ignored_when_character_structure_does_not_match(self):
        components, evidence = four_part_fixture()
        evidence.append(source(
            "enclosure_exception", "exception_rule",
            applies_when={"roles": ["enclosure"], "component_count": 4},
            overrides_rule_ids=["horizontal_left_to_right"],
            precedence=[{"before": "4", "after": "1"}],
        ))
        result = self.resolve(components, evidence)
        self.assertEqual(result["resolution_status"], "multiple_valid_orders")
        self.assertEqual([], result["overridden_general_rule_ids"])
        self.assertEqual(
            [{"evidence_id": "enclosure_exception",
              "reason": "exception roles do not match this character"}],
            result["rejected_exceptions"],
        )

    def test_exception_without_structural_selector_is_not_applied(self):
        components, evidence = four_part_fixture()
        evidence.append(source(
            "unscoped_exception", "exception_rule",
            overrides_rule_ids=["horizontal_left_to_right"],
            precedence=[{"before": "4", "after": "1"}],
        ))
        result = self.resolve(components, evidence)
        self.assertEqual(result["resolution_status"], "multiple_valid_orders")
        self.assertEqual([], result["overridden_general_rule_ids"])
        self.assertTrue(any(
            item["evidence_id"] == "unscoped_exception"
            for item in result["rejected_exceptions"]
        ))

    def test_unique_result_requires_audit_then_explicit_acceptance(self):
        components, evidence = four_part_fixture()
        evidence.append(source(
            "tie", "cross_component_order",
            precedence=[{"before": "2", "after": "3"}],
        ))
        result = self.resolve(components, evidence)
        self.assertFalse(is_usable_by_composer(result))
        audited = audit_resolution(result, reviewer="agent-a", decision="approve")
        self.assertFalse(is_usable_by_composer(audited))
        accepted = accept_resolution(
            audited, accepted_by="agent-b", rationale="Evidence and applicability checked."
        )
        self.assertTrue(is_usable_by_composer(accepted))

    def test_ambiguous_order_cannot_be_accepted(self):
        components, evidence = four_part_fixture()
        audited = audit_resolution(self.resolve(components, evidence),
                                   reviewer="agent-a", decision="approve")
        with self.assertRaisesRegex(ValueError, "unique"):
            accept_resolution(audited, accepted_by="agent-b", rationale="No unique order.")

    def test_decomposition_must_have_exact_applicable_evidence(self):
        components, evidence = four_part_fixture()
        components[0]["decomposition_evidence_refs"] = ["missing"]
        result = self.resolve(components, evidence)
        self.assertTrue(any("decomposition evidence" in item for item in result["errors"]))

    def test_jurisdiction_script_and_form_mismatch_are_rejected(self):
        evidence = source("decomp", "decomposition", jurisdiction="TW")
        applies, errors = evidence_applies(
            evidence, script_profile="kaishu", character_form="simplified",
            jurisdiction="CN",
        )
        self.assertFalse(applies)
        self.assertIn("jurisdiction mismatch", errors)
        self.assertIn("jurisdiction mismatch", self.resolve(
            [{"component_id": "A", "decomposition_evidence_refs": ["decomp"]}],
            [evidence],
        )["errors"])

    def test_special_exception_without_override_remains_a_visible_conflict(self):
        components, evidence = four_part_fixture()
        components[3]["role"] = "enclosure"
        evidence.append(source(
            "enclosure", "exception_rule",
            applies_when={"roles": ["enclosure"]},
            precedence=[{"before": "4", "after": "1"}],
        ))
        result = self.resolve(components, evidence)
        self.assertEqual(result["resolution_status"], "conflict_cycle")
        self.assertTrue(any(edge["rule_id"] == "enclosure" for edge in result["edges"]))

    def test_component_internal_sequence_requires_its_own_evidence(self):
        components, evidence = four_part_fixture()
        components[0]["internal_stroke_sequence"] = ["s1", "s2"]
        components[0]["internal_order_evidence_refs"] = ["internal"]
        evidence.append(source("internal", "internal_stroke_order"))
        result = self.resolve(components, evidence)
        first = next(x for x in result["internal_sequences"] if x["component_id"] == "1")
        self.assertEqual(first["status"], "source_verified")
        self.assertEqual(first["stroke_ids"], ["s1", "s2"])

    def test_internal_sequence_without_evidence_is_not_accepted(self):
        components, evidence = four_part_fixture()
        components[0]["internal_stroke_sequence"] = ["s1", "s2"]
        result = self.resolve(components, evidence)
        self.assertTrue(any("internal sequence has no evidence" in x for x in result["errors"]))

    def test_wrong_claim_type_cannot_support_internal_sequence(self):
        components, evidence = four_part_fixture()
        components[0]["internal_stroke_sequence"] = ["s1", "s2"]
        components[0]["internal_order_evidence_refs"] = ["decomp"]
        result = self.resolve(components, evidence)
        self.assertTrue(any("expected internal_stroke_order" in x for x in result["errors"]))

    def test_cycles_are_detected(self):
        components, evidence = four_part_fixture()
        evidence.append(source(
            "cycle", "exception_rule",
            applies_when={"component_count": 4},
            precedence=[{"before": "4", "after": "1"}],
        ))
        result = self.resolve(components, evidence)
        self.assertEqual(result["resolution_status"], "conflict_cycle")

    def test_unknown_component_and_wrong_claim_type_fail_closed(self):
        components, evidence = four_part_fixture()
        evidence.append(source(
            "bad_edge", "decomposition",
            precedence=[{"before": "1", "after": "UNKNOWN"}],
        ))
        result = self.resolve(components, evidence)
        self.assertTrue(any("wrong claim type" in item for item in result["errors"]))

    def test_no_glyph_or_poem_specific_logic(self):
        import inspect
        from layer1_intelligence.notation_authoring import compositional_resolver
        text = inspect.getsource(compositional_resolver)
        self.assertNotIn("静夜思", text)
        self.assertNotIn("Li Bai", text)
        self.assertNotIn("疑", text)

    def test_audit_rejection_cannot_be_accepted(self):
        components, evidence = four_part_fixture()
        evidence.append(source(
            "tie", "cross_component_order",
            precedence=[{"before": "2", "after": "3"}],
        ))
        audited = audit_resolution(self.resolve(components, evidence),
                                   reviewer="agent-a", decision="reject")
        with self.assertRaisesRegex(ValueError, "approved audit"):
            accept_resolution(audited, accepted_by="agent-b", rationale="Rejected.")


if __name__ == "__main__":
    unittest.main()
