"""Regression tests for provisional external evidence in score instances."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import unittest

from layer1_intelligence.notation_authoring.external_instance_evidence import (
    apply_provisional_external_evidence,
    validate_external_character_evidence,
)


def evidence(glyph="永", codes=None):
    codes = codes or [1, 2, 3]
    return {
        "glyph": glyph,
        "script": "kaishu",
        "jurisdiction": "Mainland China",
        "character_form": "standardized simplified form",
        "stroke_count": len(codes),
        "sequence_codes": codes,
        "source": {
            "title": "Official character sequence source",
            "url": "https://example.org/character/永",
            "locator": "Table 3, entry 永",
        },
        "evidence_claim": {
            "claim": "The cited entry gives this primary-feature sequence.",
            "evidence_text": "永: 1, 2, 3",
            "review_status": "reviewed",
            "reviewer": "human-reviewer",
            "reviewed_at": "2026-12-23T00:00:00Z",
        },
    }


def score_for(glyph="永"):
    return {
        "provenance": [],
        "work": {"pages": [{"lines": [{"characters": [{
            "glyph": glyph, "character_id": "char-1"
        }]}]}]},
    }


class ExternalInstanceEvidenceTests(unittest.TestCase):
    def test_reviewed_structured_evidence_adds_provisional_plan(self):
        score = score_for()
        report = apply_provisional_external_evidence(
            score, [evidence()], script_profile="kaishu"
        )
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertEqual(report["applied_count"], 1)
        self.assertEqual(character["stroke_plan"]["detail_level"], "primary_feature")
        self.assertEqual(character["stroke_plan"]["authoring"]["origin"],
                         "external_source_derived_provisional")
        self.assertEqual(character["stroke_plan"]["strokes"][0]["information"]["attributes"]
                         ["external_evidence_status"], "reviewed_unpromoted")
        self.assertIn("not been promoted", score["provenance"][0]["description"])

    def test_search_snippet_without_claim_level_review_is_rejected(self):
        candidate = evidence()
        candidate["evidence_claim"]["review_status"] = "discovered_unreviewed"
        report = apply_provisional_external_evidence(
            score_for(), [candidate], script_profile="kaishu"
        )
        self.assertEqual(report["applied_count"], 0)
        self.assertTrue(report["rejected"])

    def test_script_scope_and_rights_are_checked(self):
        candidate = evidence()
        candidate["script"] = "xingshu"
        self.assertTrue(validate_external_character_evidence(
            candidate, script_profile="kaishu"
        ))
        candidate = evidence()
        candidate["rights_status"] = "blocked"
        self.assertTrue(validate_external_character_evidence(
            candidate, script_profile="kaishu"
        ))

    def test_existing_local_or_human_plan_is_preserved(self):
        score = score_for()
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        character["stroke_plan"] = {"plan_status": "complete", "strokes": []}
        report = apply_provisional_external_evidence(
            score, [evidence()], script_profile="kaishu"
        )
        self.assertEqual(report["applied_count"], 0)
        self.assertEqual(character["stroke_plan"]["strokes"], [])

    def test_conflicting_external_sequences_are_not_selected(self):
        first = evidence()
        second = evidence(codes=[2, 1, 3])
        second["source"]["url"] = "https://example.org/other"
        report = apply_provisional_external_evidence(
            score_for(), [first, second], script_profile="kaishu"
        )
        self.assertEqual(report["applied_count"], 0)
        self.assertIn("conflicting external sequences", report["rejected"][0]["errors"][0])


if __name__ == "__main__":
    unittest.main()
