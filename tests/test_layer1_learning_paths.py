# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Smoke tests for the consolidated Layer-1 learning subsystem."""

import importlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEARNING = ROOT / "layer1_intelligence" / "learning"


class Layer1LearningPathTests(unittest.TestCase):
    def test_learning_modules_import_from_canonical_locations(self):
        for module in (
            "layer1_intelligence.learning.curricula.select_next_exercise",
            "layer1_intelligence.learning.curricula.rsl_feedback_to_curriculum",
            "layer1_intelligence.learning.feedback.export_rsl_run",
        ):
            with self.subTest(module=module):
                self.assertIsNotNone(importlib.import_module(module))

    def test_curriculum_and_feedback_schemas_are_present_and_valid_json(self):
        paths = (
            LEARNING / "legacy" / "curricula" / "kaishu_jingyesi_foundation_v0.1.json",
            LEARNING / "legacy" / "curricula" / "kaishu_jingyesi_progress.example.json",
            LEARNING / "curricula" / "schemas" / "curriculum-progress.schema.json",
            LEARNING / "curricula" / "schemas" / "calligraphy-exercise.schema.json",
            LEARNING / "feedback" / "rsl_feedback.schema.json",
        )
        for path in paths:
            with self.subTest(path=path):
                self.assertTrue(path.is_file())
                json.loads(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
