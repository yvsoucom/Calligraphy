# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
"""Regression tests for the CWSR v1.2.1 human-score PDF path."""

import json
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.notation_authoring.rendering.pdf.cwsr_score_renderer import render_pdf
from layer2_notation.notation_system.validation.taxonomy_loader import (
    load_all_domain_taxonomies,
    load_taxonomy_manifest,
)


def minimal_score():
    manifest = load_taxonomy_manifest()
    domains = load_all_domain_taxonomies()
    stroke_type = next(item["id"] for item in domains["WORK"]["concepts"] if "stroke" in item.get("scope", []))
    return {
        "schema_id": "cwsr.calligraphy_score",
        "schema_version": "1.2.1",
        "score_id": "test-cwsr-v12",
        "score_version": "1.2.1-test",
        "taxonomy_versions": {
            "taxonomy_manifest_version": manifest["taxonomy_manifest_version"],
            "domains": {name: domains[name]["taxonomy_version"]
                        for name in ("WORK", "RHYTHM", "PERFORMANCE")},
        },
        "metadata": {
            "title": "静夜思 — renderer test",
            "script_profile": "kaishu",
            "description": "Synthetic structural test; not a historical calligraphy transcription.",
        },
        "work": {
            "work_id": "work-test",
            "title": "静夜思 — renderer test",
            "text": "床前明月光",
            "information": {"epistemic_status": "authored"},
            "pages": [{
                "page_id": "page-test",
                "page_index": 1,
                "information": {"attributes": {
                    "character_direction": "top-to-bottom",
                    "line_order": "right-to-left",
                }},
                "lines": [{
                    "line_id": "line-test",
                    "line_index": 1,
                    "text": "床前明月光",
                    "characters": [
                        {
                            "character_id": f"char-{i}", "character_index": i, "glyph": glyph,
                            "character_form_type": "independent",
                            "character_form_evidence": {
                                "evidence_status": "provisional",
                                "review_required": True,
                                "evidence_kind": "synthetic renderer fixture",
                                "exact_glyph": glyph,
                                "source_refs": [],
                                "rationale": "Synthetic test glyph; no reviewed structural evidence is asserted.",
                            },
                            "information": {"epistemic_status": "authored"},
                            "structure": [],
                            "stroke_plan": {
                                "plan_status": "complete",
                                "authoring": {"origin": "human_authored", "author": "synthetic PDF test"},
                                "strokes": [
                                    {
                                        "stroke_id": f"char-{i}-stroke-{stroke_index}",
                                        "stroke_index": stroke_index,
                                        "stroke_type_concept_id": stroke_type,
                                        "rhythm": {}, "performance": {},
                                    }
                                    for stroke_index in range(1, 3 if i == 1 else 2)
                                ],
                            },
                        }
                        for i, glyph in enumerate("床前明月光", 1)
                    ],
                }],
            }],
        },
        "provenance": [{
            "provenance_id": "prov-test",
            "epistemic_status": "authored",
            "source": "synthetic test fixture",
            "description": "Created only to test v1.2.1 PDF dispatch and layout.",
        }],
    }


class CWSRV12PDFRendererTests(unittest.TestCase):
    def test_dispatcher_compiles_canonical_v12_hierarchy(self):
        try:
            import reportlab  # noqa: F401
        except ImportError:
            self.skipTest("ReportLab is not installed.")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            score_path = root / "score.json"
            output_path = root / "score.pdf"
            score_path.write_text(
                json.dumps(minimal_score(), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            result = render_pdf(score_path, output_path)
            self.assertEqual(result, output_path)
            self.assertTrue(output_path.is_file())
            self.assertGreater(output_path.stat().st_size, 500)

    def test_detail_view_builds_one_row_per_stroke_with_separate_domain_columns(self):
        from layer1_intelligence.notation_authoring.rendering.pdf.cwsr_score_renderer_v1_2_1 import _stroke_table_rows
        score = minimal_score()
        rows = _stroke_table_rows(score)
        expected = sum(
            len(character["stroke_plan"]["strokes"])
            for page in score["work"]["pages"]
            for line in page["lines"]
            for character in line["characters"]
        )
        self.assertEqual(expected, len(rows))
        self.assertTrue({"structure", "rhythm", "performance"}.issubset(rows[0]))
        self.assertEqual(2, sum(row["glyph"] == "床" for row in rows))

    def test_stroke_rows_keep_evidence_compact_and_scope_labeled(self):
        from layer1_intelligence.notation_authoring.rendering.pdf.cwsr_score_renderer_v1_2_1 import _stroke_table_rows
        score = minimal_score()
        rows = _stroke_table_rows(score)
        self.assertEqual(rows[0]["position"], "P1 / L1 / C1")
        self.assertEqual(rows[0]["stroke"], "1")
        self.assertLess(len(" | ".join(rows[0]["evidence"])), 100)

    def test_renderer_rejects_non_v12_schema(self):
        from layer1_intelligence.notation_authoring.rendering.pdf.cwsr_score_renderer_v1_2_1 import render_score
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "only CWSR schema_version 1.2.1"):
                render_score({"schema_version": "1.0.0"}, Path(directory) / "bad.pdf")




class CharacterScaleSchemaTests(unittest.TestCase):
    def test_character_scale_is_part_of_typed_score_data(self):
        score = minimal_score()
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        character["size"] = {"mode":"relative","relative_scale":1.3,"origin":"explicit"}
        from jsonschema import Draft202012Validator
        schema_path = Path(__file__).resolve().parents[1] / "layer2_notation" / "notation_system" / "schemas" / "legacy" / "v1.2.1" / "cwsr-score-v1.2.1.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertTrue(Draft202012Validator(schema).is_valid(score))

if __name__ == "__main__":
    unittest.main()
