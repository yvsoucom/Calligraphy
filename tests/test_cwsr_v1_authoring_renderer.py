"""Forward-only CWSR v1.0.0 authoring and PDF rendering tests."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.notation_authoring.legacy.cwsr_instance_authoring import (
    author_instance,
    build_score_instance,
    load_json,
    validate_score_instance,
)
from layer1_intelligence.notation_authoring.rendering.pdf.cwsr_score_renderer_v1 import (
    build_concept_index,
    concept_glyphs,
    render_pdf,
    resolve_concepts,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "layer2_notation/notation_system/schemas/legacy/cwsr-score-v1.0.0.schema.json"


class CWSRV1AuthoringRendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.draft = {
            "score_id": "minimal-cwsr-test",
            "score_version": "1.0.0-draft",
            "work": {"title": "测试作品", "text": "永"},
            "systems": [{"text": "永", "characters": [{"glyph": "永"}]}],
        }
        cls.score = build_score_instance(cls.draft)
        cls.concepts = build_concept_index()

    @staticmethod
    def _write_synthetic_candidate(path):
        path.write_text(
            json.dumps(CWSRV1AuthoringRendererTests.setUpClass and CWSRV1AuthoringRendererTests.draft,
                       ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def test_migration_candidate_validates_against_forward_only_schema_and_manifests(self):
        report = validate_score_instance(self.score)
        self.assertEqual(report["schema_version"], "1.0.0")
        self.assertEqual(report["domain_concept_counts"], {
            "WORK": 182, "RHYTHM": 37, "PERFORMANCE": 32
        })
        self.assertEqual(report["status"], "VALIDATED_STRUCTURALLY_NOT_HUMAN_APPROVED")

    def test_schema_uses_concept_ids_not_symbol_ids(self):
        schema = load_json(SCHEMA)
        self.assertIn("conceptIds", schema["$defs"])
        self.assertNotIn("symbolIds", schema["$defs"])
        self.assertEqual(
            schema["properties"]["art_whole"]["properties"]["notation_symbols"],
            {"$ref": "#/$defs/conceptIds"},
        )

    def test_concept_glyphs_resolve_from_embedded_taxonomy_records(self):
        ids = ["cwsr.work.alignment", "cwsr.rhythm.accelerate"]
        resolved = resolve_concepts(ids, self.concepts)
        self.assertEqual([item["id"] for item in resolved], ids)
        self.assertEqual(concept_glyphs(ids, self.concepts), [
            ("cwsr.work.alignment", "≡"),
            ("cwsr.rhythm.accelerate", "↗"),
        ])

    def test_unknown_or_legacy_symbol_ids_are_rejected(self):
        damaged = json.loads(json.dumps(self.score))
        damaged["systems"][0]["characters"][0]["notation_symbols"] = ["accent"]
        with self.assertRaisesRegex(ValueError, "schema validation failed|Unknown CWSR concept ID"):
            validate_score_instance(damaged)



    def test_builder_creates_only_structural_defaults_and_typed_unknowns(self):
        draft = {
            "score_id": "minimal-cwsr-test",
            "score_version": "1.0.0-draft",
            "work": {"title": "测试作品", "text": "永"},
            "systems": [{
                "text": "永",
                "characters": [{"glyph": "永"}],
            }],
        }
        score = build_score_instance(draft)
        report = validate_score_instance(score)
        character = score["systems"][0]["characters"][0]
        self.assertEqual(report["schema_version"], "1.0.0")
        self.assertEqual(character["rhythm"]["status"], "unspecified")
        self.assertEqual(character["performance"]["status"], "unspecified")
        self.assertEqual(character["stroke_plan"]["transcription_status"], "not_transcribed")
        self.assertEqual(character["stroke_plan"]["stroke_events"], [])
        self.assertNotIn("geometry", character["stroke_plan"])
        self.assertNotIn("symbol_legend", score)

    def test_authoring_handoff_preserves_authored_and_unresolved_content(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "validated-score.json"
            candidate = Path(directory) / "synthetic-score.json"
            self._write_synthetic_candidate(candidate)
            report = author_instance(candidate, output)
            self.assertTrue(output.is_file())
            self.assertEqual(report["status"], "VALIDATED_STRUCTURALLY_NOT_HUMAN_APPROVED")
            written = load_json(output)
            self.assertEqual(written, self.score)
            self.assertEqual(
                written["migration_review"]["review_gate"],
                self.score["migration_review"]["review_gate"],
            )

    def test_v1_pdf_is_generated_from_the_validated_machine_instance(self):
        try:
            import reportlab  # noqa: F401
        except ImportError:
            self.skipTest("ReportLab is not installed.")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "libai-jingyesi-v1.pdf"
            candidate = Path(directory) / "synthetic-score.json"
            self._write_synthetic_candidate(candidate)
            render_pdf(candidate, output)
            self.assertTrue(output.is_file())
            self.assertGreater(output.stat().st_size, 1000)
            self.assertEqual(output.read_bytes()[:5], b"%PDF-")


if __name__ == "__main__":
    unittest.main()
