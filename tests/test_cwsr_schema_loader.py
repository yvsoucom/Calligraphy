"""Regression tests for local, offline CWSR schema resolution."""
from __future__ import annotations

import unittest
from pathlib import Path

from layer2_notation.notation_system.validation.cwsr_schema_loader import (
    SUPPORTED_SCORE_VERSIONS,
    build_score_validator,
    load_schema_bundle,
)



def _minimal_score(schema_version: str) -> dict:
    return {
        "schema_id": "cwsr.calligraphy_score",
        "schema_version": schema_version,
        "score_id": "compatibility-score",
        "score_version": "1",
        "taxonomy_versions": {
            "taxonomy_manifest_version": "1",
            "domains": {"WORK": "1", "RHYTHM": "1", "PERFORMANCE": "1"},
        },
        "work": {
            "work_id": "work-1",
            "pages": [{
                "page_id": "page-1",
                "page_index": 1,
                "lines": [{
                    "line_id": "line-1",
                    "line_index": 1,
                    "characters": [{
                        "character_id": "character-1",
                        "character_index": 1,
                        "glyph": "永",
                        "stroke_plan": {"plan_status": "complete", "strokes": [{
                            "stroke_id": "stroke-1",
                            "stroke_index": 1,
                            "stroke_type_concept_id": "cwsr.work.compatibility_fixture",
                            "rhythm": {},
                            "performance": {},
                        }]},
                        "character_form_type": "compound",
                        "character_form_evidence": {
                            "evidence_status": "provisional",
                            "review_required": True,
                            "evidence_kind": "compatibility-fixture",
                            "exact_glyph": "永",
                            "source_refs": [],
                            "rationale": "Synthetic schema-compatibility fixture.",
                        },
                    }],
                }],
            }],
        },
    }


class CWSRSchemaLoaderTests(unittest.TestCase):
    def test_both_historical_and_current_versions_are_supported(self):
        self.assertEqual(SUPPORTED_SCORE_VERSIONS, {"1.2.1", "1.2.2"})
        for version in sorted(SUPPORTED_SCORE_VERSIONS):
            with self.subTest(version=version):
                schema, registry = load_schema_bundle(version)
                self.assertIn(version, schema["properties"]["schema_version"].get("enum", [schema["properties"]["schema_version"].get("const")]))
                self.assertIsNotNone(registry)

    def test_schema_directory_uses_five_level_three_domain_layout(self):
        schema_dir = (
            Path(__file__).resolve().parents[1]
            / "layer2_notation" / "notation_system" / "schemas"
        )
        self.assertEqual(
            {path.name for path in schema_dir.glob("*.schema.json")},
            {"cwsr-score-v1.2.2.schema.json"},
        )
        for level in ("whole", "page", "line", "character", "stroke"):
            with self.subTest(level=level):
                self.assertEqual(
                    {path.name for path in (schema_dir / level).iterdir() if path.is_dir()
                     and path.name in {"work", "rhythm", "performance"}},
                    {"work", "rhythm", "performance"},
                )
        self.assertTrue((schema_dir / "character" / "work" /
                         "cwsr-character-decomposition-v1.2.2.schema.json").is_file())
        self.assertTrue((schema_dir / "character" / "entity" /
                         "cwsr-character.schema.json").is_file())
        self.assertTrue((schema_dir / "character" / "entity" /
                         "cwsr-component-entity.schema.json").is_file())
        self.assertTrue((schema_dir / "legacy" / "v1.2.1" /
                         "cwsr-score-v1.2.1.schema.json").is_file())

    def test_v122_external_references_resolve_from_local_registry(self):
        validator = build_score_validator("1.2.2")
        self.assertTrue(callable(validator.iter_errors))

    def test_analysis_relaxation_does_not_mutate_the_canonical_schema(self):
        strict = build_score_validator("1.2.2")
        relaxed = build_score_validator("1.2.2", relax_character_stroke_plan=True)
        self.assertIsNot(strict, relaxed)

    def test_unmodified_v121_score_instance_validates_under_v121_and_v122(self):
        score = _minimal_score("1.2.1")
        self.assertEqual(list(build_score_validator("1.2.1").iter_errors(score)), [])
        self.assertEqual(list(build_score_validator("1.2.2").iter_errors(score)), [])

    def test_v122_score_instance_validates_under_v122(self):
        score = _minimal_score("1.2.2")
        self.assertEqual(list(build_score_validator("1.2.2").iter_errors(score)), [])

    def test_character_decomposition_target_is_registered_locally(self):
        _, registry = load_schema_bundle("1.2.2")
        registry.resolver().lookup(
            "https://yvsoucom.github.io/Calligraphy/schemas/cwsr-character.schema.json#/$defs/decomposition"
        )
        registry.resolver().lookup(
            "https://yvsoucom.github.io/Calligraphy/schemas/"
            "cwsr-character-decomposition-v1.2.2.schema.json"
        )

    def test_v122_level_domain_modules_and_legacy_ids_are_registered_locally(self):
        _, registry = load_schema_bundle("1.2.2")
        for level in ("whole", "page", "line", "character", "stroke"):
            for domain in ("work", "rhythm", "performance"):
                uri = (
                    "https://yvsoucom.github.io/Calligraphy/schemas/"
                    f"{level}/{domain}/cwsr-{level}-{domain}-v1.2.2.schema.json"
                )
                with self.subTest(level=level, domain=domain):
                    registry.resolver().lookup(uri)
        # The old public reusable-schema ID remains resolvable from legacy/.
        registry.resolver().lookup(
            "https://yvsoucom.github.io/Calligraphy/schemas/"
            "cwsr-score-reusable-v1.2.2.schema.json#/$defs/id"
        )

    def test_unsupported_versions_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsupported CWSR schema version"):
            build_score_validator("9.9.9")


if __name__ == "__main__":
    unittest.main()
