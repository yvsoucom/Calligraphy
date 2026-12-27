# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
"""Tests for evidence-gated component stroke-sequence inference."""
import unittest

from layer1_intelligence.notation_authoring.component_stroke_sequence_inference import (
    infer_component_stroke_sequence,
)


def tree():
    return {
        "analysis_kind": "external_graphic_structure",
        "root": {
            "glyph": "AB", "decomposition_status": "verified_exact_glyph",
            "relation_operator": "⿰",
            "children": [
                {"glyph": "A", "decomposition_status": "verified_exact_glyph"},
                {"glyph": "B", "decomposition_status": "verified_exact_glyph"},
            ],
        },
    }


def sequences():
    return {
        glyph: [{
            "stroke_type_concept_id": "WORK.stroke.horizontal",
            "rhythm": {}, "performance": {},
            "source_refs": ["https://example.org/component-sequence"],
        }]
        for glyph in ("A", "B")
    }


class TestComponentStrokeSequenceInference(unittest.TestCase):
    def test_sourced_cross_component_order_resolves_unique_sequence(self):
        result = infer_component_stroke_sequence(
            tree(), sequences(), [{
                "before": {"component_glyph": "A", "stroke_index": 1},
                "after": {"component_glyph": "B", "stroke_index": 1},
                "source_refs": ["https://example.org/reviewed-order"],
            }],
        )
        self.assertEqual(result["status"], "unique")
        self.assertEqual(
            [item["component_glyph"] for item in result["ordered_strokes"]],
            ["A", "B"],
        )

    def test_relative_position_without_order_evidence_remains_ambiguous(self):
        result = infer_component_stroke_sequence(tree(), sequences())
        self.assertEqual(result["status"], "ambiguous")

    def test_unsourced_cross_component_constraint_is_rejected(self):
        result = infer_component_stroke_sequence(
            tree(), sequences(), [{
                "before": {"component_glyph": "A", "stroke_index": 1},
                "after": {"component_glyph": "B", "stroke_index": 1},
            }],
        )
        self.assertEqual(result["status"], "unresolved")
        self.assertEqual(result["reason"], "cross_component_constraint_requires_sources")

    def test_cycle_is_rejected(self):
        result = infer_component_stroke_sequence(
            tree(), sequences(), [
                {"before": {"component_glyph": "A", "stroke_index": 1},
                 "after": {"component_glyph": "B", "stroke_index": 1},
                 "source_refs": ["https://example.org/a"]},
                {"before": {"component_glyph": "B", "stroke_index": 1},
                 "after": {"component_glyph": "A", "stroke_index": 1},
                 "source_refs": ["https://example.org/b"]},
            ],
        )
        self.assertEqual(result["status"], "unresolved")
        self.assertEqual(result["reason"], "precedence_cycle")


if __name__ == "__main__":
    unittest.main()
