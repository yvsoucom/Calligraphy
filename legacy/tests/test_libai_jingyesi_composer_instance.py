"""Fail-closed regression for the Li Bai poem request through the generic composer."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import unittest
from pathlib import Path

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    load_request, parse_text, compose_score,
)

ROOT = Path(__file__).resolve().parents[1]
REQUEST = ROOT / "layer1_intelligence" / "notation_authoring" / "legacy" / "examples" / "requests" / "libai_jingyesi_kaishu_v1_2_1.json"
EXPECTED_LINES = ["床前明月光，", "疑是地上霜。", "举头望明月，", "低头思故乡。"]
PUNCTUATION = "，。！？；：、,.!?;:"


class TestLibaiJingyesiGenericComposer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.request = load_request(REQUEST)

    def test_request_preserves_poem_text_and_editorial_lineation(self):
        self.assertEqual("1.2.1", self.request.score_version)
        self.assertEqual("kaishu", self.request.script_profile)
        self.assertEqual("source_transcription", self.request.scenario)
        self.assertEqual(EXPECTED_LINES, parse_text(self.request.text))
        glyphs = [ch for ch in self.request.text if not ch.isspace() and ch not in PUNCTUATION]
        self.assertEqual(20, len(glyphs))
        self.assertEqual(17, len(set(glyphs)))

    def test_generic_composer_refuses_unresolved_exact_glyph_sequences(self):
        with self.assertRaisesRegex(ValueError, r"Unresolved: .*疑.*霜.*望"):
            compose_score(
                self.request,
                allow_proposed=False,
                use_web_research=False,
            )

    def test_request_forbids_synthetic_and_unsupported_performance_detail(self):
        self.assertFalse(self.request.stroke_plans)
        constraints = self.request.evidence_constraints or ""
        for term in ("synthetic", "brush geometry", "pressure", "speed", "trajectory"):
            self.assertIn(term, constraints.lower())


if __name__ == "__main__":
    unittest.main()
