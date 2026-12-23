# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Tests for the legacy symbolic renderer's new ownership and compatibility path."""

import unittest

from layer1_intelligence.notation_authoring.rendering.pdf.legacy_symbolic.generate_symbolic_score import (
    render_score_pdf_with_char_left as canonical_renderer,
)
from layer1_intelligence.notation_system_develop.score_symbolic.generate_symbolic_score import (
    render_score_pdf_with_char_left as compatibility_renderer,
)


class LegacySymbolicRendererMigrationTests(unittest.TestCase):
    def test_compatibility_path_reexports_the_canonical_layer1_renderer(self):
        self.assertIs(compatibility_renderer, canonical_renderer)


if __name__ == "__main__":
    unittest.main()
