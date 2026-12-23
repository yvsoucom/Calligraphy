# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Tests for archiving the obsolete symbolic renderer compatibility namespace."""

import unittest

from layer1_intelligence.notation_authoring.rendering.pdf.legacy_symbolic.generate_symbolic_score import (
    render_score_pdf_with_char_left as canonical_renderer,
)
from layer1_intelligence.notation_system_develop.legacy.score_symbolic.generate_symbolic_score import (
    render_score_pdf_with_char_left as archived_renderer,
)


class LegacySymbolicRendererMigrationTests(unittest.TestCase):
    def test_archived_wrapper_reexports_the_layer1_legacy_renderer(self):
        self.assertIs(archived_renderer, canonical_renderer)


if __name__ == "__main__":
    unittest.main()
