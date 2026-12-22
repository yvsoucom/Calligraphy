# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Compatibility and ownership tests for the legacy AI_Artist generator."""

import unittest

from layer1_intelligence.agents.gen_score_agent import AI_Artist as CompatAIArtist
from layer3_implementation.real_calligraphy.legacy_ai_artist import AI_Artist


class LegacyAIArtistMigrationTests(unittest.TestCase):
    def test_layer1_compatibility_wrapper_reexports_layer3_implementation(self):
        self.assertIs(CompatAIArtist, AI_Artist)

    def test_generator_keeps_its_legacy_name_and_defaults(self):
        artist = AI_Artist(artist_name="Test", style="Legacy")
        self.assertEqual(artist.artist_name, "Test")
        self.assertEqual(artist.style, "Legacy")
        self.assertIn("pressure", artist.DEFAULT_HINT)


if __name__ == "__main__":
    unittest.main()
