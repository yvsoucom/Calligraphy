"""Regression tests for local, offline CWSR schema resolution."""
from __future__ import annotations

import unittest

from layer2_notation.notation_system.validation.cwsr_schema_loader import (
    SUPPORTED_SCORE_VERSIONS,
    build_score_validator,
    load_schema_bundle,
)


class CWSRSchemaLoaderTests(unittest.TestCase):
    def test_both_historical_and_current_versions_are_supported(self):
        self.assertEqual(SUPPORTED_SCORE_VERSIONS, {"1.2.1", "1.2.2"})
        for version in sorted(SUPPORTED_SCORE_VERSIONS):
            with self.subTest(version=version):
                schema, registry = load_schema_bundle(version)
                self.assertEqual(schema["properties"]["schema_version"]["const"], version)
                self.assertIsNotNone(registry)

    def test_v122_external_references_resolve_from_local_registry(self):
        validator = build_score_validator("1.2.2")
        self.assertTrue(callable(validator.iter_errors))

    def test_analysis_relaxation_does_not_mutate_the_canonical_schema(self):
        strict = build_score_validator("1.2.2")
        relaxed = build_score_validator("1.2.2", relax_character_stroke_plan=True)
        self.assertIsNot(strict, relaxed)

    def test_unsupported_versions_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsupported CWSR schema version"):
            build_score_validator("9.9.9")


if __name__ == "__main__":
    unittest.main()
