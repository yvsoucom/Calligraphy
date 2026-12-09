# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

import unittest

from domains.calligraphy.layer3.interpretation import (
    interpret_score, generate_performance_variants, ScoreInterpretationError
)


SCORE = {
    "score_id": "dragon-kaishu-study-01",
    "notation_version": "0.2.0",
    "script": "kaishu",
    "hierarchy_level": "character",
    "content": "龍",
    "constraints": {"preserve_character": True, "stroke_order": [1, 2, 3]},
    "events": [
        {"symbol": "↓", "beats": 0.5},
        {"action": "move", "symbol": "→", "beats": 1.0},
        {"symbol": "↑", "beats": 0.25}
    ],
    "source": {"kind": "test_score", "validation": "unreviewed"}
}


class InterpretationTests(unittest.TestCase):
    def test_same_score_and_profile_are_reproducible(self):
        first = interpret_score(SCORE, performer_profile="restrained")
        second = interpret_score(SCORE, performer_profile="restrained")
        self.assertEqual(first["performance_id"], second["performance_id"])
        self.assertEqual(first["events"], second["events"])

    def test_profiles_create_distinct_performances_from_same_score(self):
        variants = generate_performance_variants(SCORE)
        self.assertEqual(len({v["performance_id"] for v in variants}), 3)
        self.assertEqual(len({v["score"]["score_hash"] for v in variants}), 1)
        self.assertEqual(len({v["score"]["score_id"] for v in variants}), 1)

    def test_score_constraints_are_preserved(self):
        result = interpret_score(SCORE, performer_profile="expressive")
        self.assertEqual(result["score"]["content"], "龍")
        self.assertEqual(result["score"]["constraints"], SCORE["constraints"])
        self.assertTrue(result["score"]["constraints"]["preserve_character"])

    def test_inferences_are_marked_with_provenance(self):
        result = interpret_score(SCORE)
        inferred = result["events"][0]["inferred_fields"]
        self.assertIn("dynamics", inferred)
        self.assertTrue(inferred["dynamics"]["sources"])
        self.assertEqual(result["provenance"]["knowledge_status"], "provisional")

    def test_unknown_symbol_is_rejected(self):
        bad = dict(SCORE)
        bad["events"] = [{"symbol": "?", "beats": 1}]
        with self.assertRaises(ScoreInterpretationError):
            interpret_score(bad)

    def test_missing_knowledge_is_reported_not_fabricated(self):
        knowledge = {
            "knowledge_version": "empty-1",
            "status": "unreviewed",
            "action_defaults": {},
            "sources": []
        }
        result = interpret_score(SCORE, knowledge_base=knowledge)
        self.assertTrue(result["unresolved_details"])
        self.assertIsNone(result["events"][0]["dynamics_intention"])


if __name__ == "__main__":
    unittest.main()
