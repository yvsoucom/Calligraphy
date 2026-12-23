# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

import unittest

from layer3_implementation.performance import (
    compile_performance, PerformanceNotationError
)


class PerformanceNotationTests(unittest.TestCase):
    def test_compiles_symbolic_events_to_timeline(self):
        score = {
            "scope": "character",
            "events": [
                {"action": "press", "symbol": "↓", "beats": 0.5, "dynamics": "heavy"},
                {"action": "move", "symbol": "→", "beats": 1.0, "pace": "moderate"},
                {"action": "pause", "symbol": "∥", "beats": 0.5},
                {"action": "lift", "symbol": "↑", "beats": 0.25}
            ]
        }
        result = compile_performance(score, tempo_bpm=60)
        self.assertEqual(result["scope"], "character")
        self.assertEqual(result["timing"]["total_duration_seconds"], 2.25)
        self.assertEqual(result["events"][2]["start_seconds"], 1.5)
        self.assertEqual(result["events"][3]["action"], "lift")

    def test_supports_page_and_whole_work_scopes(self):
        for scope in ("page", "whole_work"):
            result = compile_performance({
                "scope": scope, "events": [{"action": "pause", "beats": 1}]
            })
            self.assertEqual(result["scope"], scope)

    def test_rejects_invalid_action(self):
        with self.assertRaises(PerformanceNotationError):
            compile_performance({"events": [{"action": "fly", "beats": 1}]})

    def test_rejects_invalid_dynamics(self):
        with self.assertRaises(PerformanceNotationError):
            compile_performance({
                "events": [{"action": "press", "dynamics": "maximum"}]
            })


if __name__ == "__main__":
    unittest.main()
