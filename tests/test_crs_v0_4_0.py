# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# Synthetic contract tests only; no third-party stroke dataset is embedded.
import unittest
from pathlib import Path

from layer1_intelligence.notation_authoring.general_cwsr_composer import AuthoringRequest, compose_score
from layer3_implementation.crs.v0_4_0.compiler import compile_cwsr_to_crp, assert_score_instance_ready
from layer3_implementation.crs.v0_4_0.validation import validate_crp
from layer3_implementation.crs.v0_4_0.render_preview import render_svg
from layer3_implementation.crs.v0_4_0.knowledge_adapter import load_repository_knowledge

ROOT = Path(__file__).resolve().parents[1]


def synthetic_score():
    stroke_plan = {
        "plan_status": "complete",
        "authoring": {"author": "CRS contract test", "origin": "human_authored"},
        "strokes": [{
            "stroke_id": "test-stroke-1",
            "stroke_index": 1,
            "stroke_type_concept_id": "cwsr.work.stroke.family.horizontal",
            "rhythm": {},
            "performance": {},
        }],
    }
    score, _ = compose_score(
        AuthoringRequest(
            text="木",
            script_profile="kaishu",
            language="zh-Hans",
            stroke_plans={"木": stroke_plan},
        ),
        allow_proposed=True,
        use_web_research=False,
        knowledge_root=Path("/__crs_test_empty_knowledge__"),
    )
    return score


class CRS040ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.score = synthetic_score()
        cls.plan = compile_cwsr_to_crp(cls.score)

    def test_historical_cwsr_v121_scores_remain_supported(self):
        historical = dict(self.score)
        historical["schema_version"] = "1.2.1"
        plan = compile_cwsr_to_crp(historical)
        self.assertEqual(validate_crp(plan), [])

    def test_v040_schema_and_references(self):
        self.assertEqual(self.plan["crs_schema_version"], "0.4.0")
        self.assertEqual(validate_crp(self.plan), [])

    def test_geometry_free_source_remains_geometry_free(self):
        source_text = str(self.score)
        for forbidden in ("geometry_path", "median_points", "coordinate_space", "geometry_format"):
            self.assertNotIn(forbidden, source_text)
        self.assertFalse(any("geometry" in stroke for char in self.plan["characters"] for stroke in char["strokes"]))

    def test_source_traceability_and_unresolved_stroke_status(self):
        source_hash = next(
            x["sha256"] for x in self.plan["provenance"]["identities"]
            if x["kind"] == "SOURCE_SCORE"
        )
        self.assertEqual(len(source_hash), 64)
        self.assertEqual(len(self.plan["characters"]), 1)
        strokes = [s for char in self.plan["characters"] for s in char.get("strokes", [])]
        self.assertEqual(len(strokes), 1)
        self.assertEqual(strokes[0]["classification"]["level"], "UNCLASSIFIED")
        self.assertEqual(strokes[0]["status"], "UNRESOLVED")
        self.assertNotIn("geometry", strokes[0])

    def test_unresolved_strokes_block_crs_score_instance_generation(self):
        with self.assertRaisesRegex(ValueError, "unresolved stroke"):
            assert_score_instance_ready(self.plan)

    def test_svg_preserves_authored_glyph_without_stroke_paths(self):
        svg = render_svg(self.score, self.plan).decode("utf-8")
        self.assertIn("木", svg)
        self.assertEqual(svg.count('data-target-geometry="unresolved"'), 1)

    def test_compound_type_and_exact_decomposition_knowledge_bundle(self):
        bundle = load_repository_knowledge()
        bundle["compound_stroke_types"] = {"木": {"1": {
            "concept_id": "cwsr.work.stroke.family.horizontal",
            "name_zh": "横", "name_en": "horizontal", "source_id": "test-reviewed-source",
            "source_locator": "synthetic test fixture", "status": "REVIEWED"}}}
        bundle["character_decompositions"] = {"木": {
            "operator": "⿻", "structure_status": "EXACT_GLYPH_IDS",
            "source_id": "test-ids-source", "source_locator": "synthetic test fixture",
            "license": "MIT", "provenance_ref": "prov:cwsr-source",
            "components": [{"glyph": "十", "position": "upper"}, {"glyph": "人", "position": "lower"}]}}
        plan = compile_cwsr_to_crp(self.score, knowledge_bundle=bundle)
        char_id = self.score["work"]["pages"][0]["lines"][0]["characters"][0]["character_id"]
        record = next(c for c in plan["characters"] if c["character_id"] == char_id)
        self.assertEqual(record["components"][0]["structure_status"], "EXACT_GLYPH_IDS")
        self.assertEqual(record["strokes"][0]["classification"]["level"], "COMPOUND_TYPE")
        self.assertEqual(validate_crp(plan), [])

    def test_deterministic_compilation(self):
        self.assertEqual(self.plan, compile_cwsr_to_crp(self.score))


if __name__ == "__main__":
    unittest.main()
