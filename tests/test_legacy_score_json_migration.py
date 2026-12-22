# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Compatibility and path tests for the archived Shu Dao score generator."""

import unittest
from pathlib import Path

from layer1_intelligence.notation_authoring.legacy.score_json.characterLibrary import (
    CharacterLibrary,
)
from layer1_intelligence.notation_authoring.legacy.score_json.generate_score import (
    generate_notes_from_templates_with_lines,
)
from layer1_intelligence.notation_authoring.score_json.characterLibrary import (
    CharacterLibrary as CompatCharacterLibrary,
)
from layer1_intelligence.notation_authoring.score_json.generate_score import (
    generate_notes_from_templates_with_lines as compat_generate,
)

ROOT = Path(__file__).resolve().parents[1]


class LegacyScoreJSONMigrationTests(unittest.TestCase):
    def test_old_paths_reexport_the_archived_implementation(self):
        self.assertIs(CompatCharacterLibrary, CharacterLibrary)
        self.assertIs(compat_generate, generate_notes_from_templates_with_lines)

    def test_character_library_resolves_repository_layer2_directory(self):
        self.assertEqual(
            CharacterLibrary().base_dir,
            ROOT / "layer2_notation" / "character_library",
        )


if __name__ == "__main__":
    unittest.main()
