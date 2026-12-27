# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
import json
import unittest
from pathlib import Path
from layer3_implementation.crs.v0_4_0.compiler import compile_cwsr_to_crp, assert_score_instance_ready
from layer3_implementation.crs.v0_4_0.validation import validate_crp
from layer3_implementation.crs.v0_4_0.render_preview import render_svg
from layer3_implementation.crs.v0_4_0.knowledge_adapter import load_repository_knowledge

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_v1.2.1.json"

class CRS040ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.score = json.loads(SOURCE.read_text(encoding="utf-8"))
        cls.plan = compile_cwsr_to_crp(cls.score)

    def test_v040_schema_and_references(self):
        self.assertEqual(self.plan["crs_schema_version"], "0.4.0")
        self.assertEqual(validate_crp(self.plan), [])

    def test_geometry_free_source_remains_geometry_free(self):
        source_text = json.dumps(self.score, ensure_ascii=False)
        for forbidden in ("geometry_path", "median_points", "coordinate_space", "geometry_format"):
            self.assertNotIn(forbidden, source_text)

    def test_source_traceability_and_stroke_knowledge_coverage(self):
        source_hash = next(x["sha256"] for x in self.plan["provenance"]["identities"] if x["kind"] == "SOURCE_SCORE")
        self.assertEqual(len(source_hash), 64)
        chars = list(self.plan["characters"])
        self.assertEqual(len(chars), 20)
        all_strokes = [s for c in chars for s in c.get("strokes", [])]
        self.assertEqual(len(all_strokes), 153)
        source_characters = [
            char for page in self.score["work"]["pages"]
            for line in page["lines"] for char in line["characters"]
        ]
        self.assertTrue(all(
            char.get("character_form_type") in {"independent", "compound"}
            and char.get("character_form_evidence", {}).get("evidence_status") in {"verified", "provisional"}
            for char in source_characters
        ))
        levels = [s["classification"]["level"] for s in all_strokes]
        self.assertEqual(len(all_strokes), len(levels))
        self.assertNotIn("UNCLASSIFIED", levels)
        geometry = [s["geometry"] for s in all_strokes if "geometry" in s]
        self.assertEqual(len(geometry), 42)
        self.assertTrue(all(set(g["grid_systems"]) == {"JIUGONGGE", "MIZIGE"} for g in geometry))
        self.assertTrue(all(g["source_blob_sha"] for g in geometry))
        self.assertTrue(all(set(("start", "middle", "end")).issubset(g) for g in geometry))
        self.assertTrue(all(
            c.get("character_form_type") in {"independent", "compound"}
            for c in source_characters
        ))
        self.assertEqual(len(self.plan["constraints"]), 19)
        self.assertEqual(len(self.plan["relations"]), 19)
        taxonomies = {x["identity"]: x["revision"] for x in self.plan["provenance"]["identities"] if x["kind"] == "TAXONOMY"}
        self.assertEqual(taxonomies["taxonomy:WORK"], self.score["taxonomy_versions"]["domains"]["WORK"])
        self.assertEqual(taxonomies["taxonomy:RHYTHM"], self.score["taxonomy_versions"]["domains"]["RHYTHM"])
        self.assertEqual(taxonomies["taxonomy:PERFORMANCE"], self.score["taxonomy_versions"]["domains"]["PERFORMANCE"])

    def test_unresolved_strokes_block_crs_score_instance_generation(self):
        diagnostic = next(
            item for item in self.plan["uncertainty"]["diagnostics"]
            if item["code"] == "CRS_SCORE_INSTANCE_BLOCKED_UNRESOLVED_STROKES"
        )
        self.assertEqual(diagnostic["severity"], "ERROR")
        self.assertIn("153 stroke records do not yet", diagnostic["message"])
        with self.assertRaisesRegex(ValueError, "153 unresolved stroke"):
            assert_score_instance_ready(self.plan)

    def test_svg_preserves_all_authored_glyphs_without_stroke_paths(self):
        svg = render_svg(self.score, self.plan).decode("utf-8")
        glyphs = [char["glyph"] for page in self.score["work"]["pages"]
                  for line in page["lines"] for char in line["characters"]]
        self.assertEqual(len(glyphs), 20)
        self.assertTrue(all(glyph in svg for glyph in glyphs))
        self.assertEqual(svg.count('data-target-geometry="unresolved"'), 20)

    def test_compound_type_and_exact_decomposition_knowledge_bundle(self):
        bundle = load_repository_knowledge()
        bundle["compound_stroke_types"] = {"床": {"1": {
            "concept_id": "cwsr.work.stroke.type.kaishu.dian",
            "name_zh": "点", "name_en": "dot", "source_id": "test-reviewed-source",
            "source_locator": "test fixture", "status": "REVIEWED"}}}
        bundle["character_decompositions"] = {"床": {
            "operator": "⿸", "structure_status": "EXACT_GLYPH_IDS",
            "source_id": "test-ids-source", "source_locator": "test fixture",
            "license": "MIT", "provenance_ref": "prov:cwsr-source",
            "components": [{"glyph": "广", "position": "upper-left"}, {"glyph": "木", "position": "lower-right"}]}}
        plan = compile_cwsr_to_crp(self.score, knowledge_bundle=bundle)
        first = next(c for c in plan["characters"] if c["character_id"] == "line-1-char-1")
        self.assertEqual(first["components"][0]["structure_status"], "EXACT_GLYPH_IDS")
        self.assertEqual(first["strokes"][0]["classification"]["level"], "COMPOUND_TYPE")
        self.assertEqual(validate_crp(plan), [])

    def test_deterministic_compilation(self):
        self.assertEqual(self.plan, compile_cwsr_to_crp(self.score))

if __name__ == "__main__":
    unittest.main()
