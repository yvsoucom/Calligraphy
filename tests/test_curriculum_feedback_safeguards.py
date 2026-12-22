# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Behavioral regression tests for accepted-feedback curriculum safeguards."""

import unittest

from layer1_intelligence.learning.curricula.rsl_feedback_to_curriculum import (
    integrate_feedback,
)


class CurriculumFeedbackSafeguardTests(unittest.TestCase):
    def setUp(self):
        self.curriculum = {
            "exercises": [
                {
                    "exercise_id": "stroke-literacy",
                    "weakness_signals": ["stroke-order-error", "spacing-error"],
                }
            ]
        }
        self.progress = {
            "progress_version": "0.1.0",
            "completed_exercises": [],
            "human_reviewed_exercises": [],
            "observed_weakness_signals": [],
            "rsl_feedback_records": [],
            "evidence": {"available_source_types": []},
        }

    @staticmethod
    def record(feedback_id, status, findings):
        return {
            "feedback_id": feedback_id,
            "iteration": 1,
            "reference": {
                "asset_id": "reference-1",
                "immutable_hash": "a" * 64,
            },
            "candidate": {"score_hash": "b" * 64},
            "review_status": status,
            "findings": findings,
        }

    def test_pending_reviewed_and_rejected_records_cannot_change_progress(self):
        records = [
            self.record("pending", "machine_generated_pending_review", [
                {"curriculum_weakness_signals": ["stroke-order-error"]}
            ]),
            self.record("reviewed", "human_reviewed", [
                {"curriculum_weakness_signals": ["stroke-order-error"]}
            ]),
            self.record("rejected", "rejected", [
                {"curriculum_weakness_signals": ["stroke-order-error"]}
            ]),
        ]

        result = integrate_feedback(self.curriculum, self.progress, records)

        self.assertEqual(result["progress"]["observed_weakness_signals"], [])
        self.assertEqual(result["progress"]["rsl_feedback_records"], [])
        self.assertEqual(result["progress"]["completed_exercises"], [])
        self.assertEqual(len(result["integration_report"]["ignored_feedback"]), 3)
        self.assertEqual(result["integration_report"]["accepted_feedback"], [])

    def test_only_explicit_known_signals_from_non_unresolved_findings_are_added(self):
        accepted = self.record("accepted-1", "accepted", [
            {
                "evidence_status": "directly_observed",
                "curriculum_weakness_signals": ["stroke-order-error"],
            },
            {
                "evidence_status": "unresolved",
                "curriculum_weakness_signals": ["spacing-error"],
            },
            {
                "evidence_status": "machine_measured",
                "curriculum_weakness_signals": ["not-in-curriculum"],
            },
            {
                "evidence_status": "directly_observed",
                "curriculum_weakness_signals": [],
            },
        ])

        result = integrate_feedback(self.curriculum, self.progress, [accepted])
        updated = result["progress"]
        report = result["integration_report"]

        self.assertEqual(updated["observed_weakness_signals"], ["stroke-order-error"])
        self.assertEqual(updated["completed_exercises"], [])
        self.assertEqual(updated["human_reviewed_exercises"], [])
        self.assertEqual(
            updated["rsl_feedback_records"][0]["accepted_signals"],
            ["stroke-order-error"],
        )
        self.assertEqual(len(report["unknown_signals"]), 1)
        self.assertEqual(
            [item["reason"] for item in report["accepted_feedback"][0]["ignored_findings"]],
            ["finding_evidence_unresolved", "no_explicit_curriculum_signal_mapping"],
        )

    def test_feedback_integration_is_idempotent(self):
        accepted = self.record("accepted-duplicate", "accepted", [
            {
                "evidence_status": "directly_observed",
                "curriculum_weakness_signals": ["spacing-error"],
            }
        ])

        first = integrate_feedback(self.curriculum, self.progress, [accepted])
        second = integrate_feedback(
            self.curriculum, first["progress"], [accepted]
        )

        self.assertEqual(
            second["progress"]["observed_weakness_signals"], ["spacing-error"]
        )
        self.assertEqual(len(second["progress"]["rsl_feedback_records"]), 1)
        self.assertEqual(
            second["integration_report"]["ignored_feedback"][0]["reason"],
            "feedback_already_integrated",
        )


if __name__ == "__main__":
    unittest.main()
