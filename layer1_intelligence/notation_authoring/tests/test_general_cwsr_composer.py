"""Tests for the general-purpose CWSR v1.2.1 authoring composer."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    AuthoringRequest,
    compose_score,
    apply_human_stroke_plan,
    save_score_instance,
    load_text_request,
    parse_text,
    retrieve_knowledge,
)
from layer2_notation.notation_system.validation.taxonomy_loader import load_taxonomy_manifest


ROOT = Path(__file__).resolve().parents[3]
SCHEMA_PATH = ROOT / "layer2_notation" / "notation_system" / "schemas" / "cwsr-score-v1.2.1.schema.json"

def synthetic_stroke_plans(text: str) -> dict[str, dict]:
    """Explicit synthetic test plans; these are not presented as calligraphy facts."""
    from layer2_notation.notation_system.validation.taxonomy_loader import load_all_domain_taxonomies
    taxonomy = load_all_domain_taxonomies()["WORK"]["concepts"]
    stroke_type = next(item["id"] for item in taxonomy if "stroke" in item.get("scope", []))
    return {
        glyph: {
            "plan_status": "complete",
            "authoring": {"author": "synthetic test fixture", "origin": "human_authored"},
            "strokes": [{
                "stroke_id": "template-stroke-1", "stroke_index": 1,
                "stroke_type_concept_id": stroke_type, "rhythm": {}, "performance": {},
            }],
        }
        for glyph in dict.fromkeys(ch for ch in text if not ch.isspace())
    }



class GeneralComposerTests(unittest.TestCase):
    def test_preserves_line_breaks_punctuation_and_blank_lines(self):
        self.assertEqual(parse_text("甲，乙。\n\n丙！"), ["甲，乙。", "", "丙！"])

    def test_same_engine_accepts_different_text_script_and_style(self):
        requests = [
            AuthoringRequest(text="春眠不觉晓，\n处处闻啼鸟。", script_profile="kaishu", scenario="quiet_studio", style="颜体", stroke_plans=synthetic_stroke_plans("春眠不觉晓，\n处处闻啼鸟。")),
            AuthoringRequest(text="山重水复疑无路。", script_profile="xingshu", scenario="quiet_studio", style="米芾", exemplar="蜀素帖", stroke_plans=synthetic_stroke_plans("山重水复疑无路。")),
        ]
        results = []
        for request in requests:
            score, report = compose_score(
                request, allow_proposed=True,
                knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
            )
            results.append((score, report))
        first, second = results[0][0], results[1][0]
        self.assertEqual(first["work"]["text"], requests[0].text)
        self.assertEqual([line["text"] for line in first["work"]["pages"][0]["lines"]],
                         ["春眠不觉晓，", "处处闻啼鸟。"])
        self.assertEqual(first["metadata"]["script_profile"], "kaishu")
        self.assertEqual(second["metadata"]["script_profile"], "xingshu")
        self.assertEqual(second["work"]["information"]["attributes"]["requested_style"], "米芾")
        self.assertEqual(second["work"]["information"]["attributes"]["requested_exemplar"], "蜀素帖")
        self.assertEqual(results[0][1]["score_level"], "stroke")
        self.assertGreater(results[0][1]["stroke_plans_composed"], 0)

    def test_composed_score_matches_json_schema_and_semantic_contract(self):
        request = AuthoringRequest(
            text="静夜思，\n疑是地上霜。",
            script_profile="kaishu",
            scenario="quiet_studio",
            composition={"orientation": "vertical", "density": "open", "spacing": {"character": "1.2"}},
            stroke_plans=synthetic_stroke_plans("静夜思，\n疑是地上霜。"),
        )
        score, _ = compose_score(
            request, allow_proposed=True,
            knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
        )
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        errors = list(Draft202012Validator(schema).iter_errors(score))
        self.assertEqual(errors, [])
        self.assertEqual(score["taxonomy_versions"]["taxonomy_manifest_version"],
                         load_taxonomy_manifest()["taxonomy_manifest_version"])
        self.assertEqual(score["work"]["pages"][0]["information"]["attributes"]["orientation"], "vertical")

    def test_retrieval_reports_review_candidates_without_importing_strokes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "character.json").write_text(json.dumps({
                "records": [{"glyph": "永", "script_profile": "kaishu",
                             "stroke_sequence": ["candidate-1"], "status": "PROPOSED"}]
            }, ensure_ascii=False), encoding="utf-8")
            report = retrieve_knowledge(
                AuthoringRequest(text="永，山", script_profile="kaishu"),
                root,
            )
        self.assertEqual(report["candidate_count"], 1)
        self.assertEqual(report["matched_glyphs"], ["永"])
        self.assertEqual(report["unmatched_glyphs"], ["山"])
        self.assertTrue(report["candidates"][0]["review_required"])
        self.assertFalse(report["candidates"][0]["stroke_plan_imported"])

    def test_script_and_style_reference_catalog_is_used_as_context(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "script_reference_catalog.json").write_text(json.dumps({
                "scripts": {"kaishu": {"reference_works": [
                    {"title": "Duobao Pagoda Stele", "artist": "Yan Zhenqing",
                     "institution": "Museum", "url": "https://example.org/source",
                     "evidence_scope": "script exemplar",
                     "validation_status": "rights_checked"}
                ]}}
            }, ensure_ascii=False), encoding="utf-8")
            report = retrieve_knowledge(
                AuthoringRequest(text="永", script_profile="kaishu", style="Yan Zhenqing"),
                root,
            )
        self.assertEqual(report["script_reference_count"], 1)
        self.assertEqual(report["style_reference_count"], 1)
        self.assertEqual(report["style_references"][0]["knowledge_level"], "script_or_style_reference")
        self.assertEqual(report["candidate_count"], 0)


    def test_text_request_extracts_scenario_and_multiline_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "request.txt"
            path.write_text(
                "title: Test Work\n"
                "script_profile: kaishu\n"
                "scenario: rhythm_authored\n"
                "composition.orientation: vertical\n"
                "authoring_intent: Relative pacing only\n"
                "evidence_constraints: No inferred brush geometry\n"
                "text: |\n"
                "  春眠不觉晓，\n"
                "  处处闻啼鸟。\n",
                encoding="utf-8",
            )
            request = load_text_request(path)
        self.assertEqual(request.scenario, "rhythm_authored")
        self.assertEqual(request.text, "春眠不觉晓，\n处处闻啼鸟。")
        self.assertEqual(request.composition["orientation"], "vertical")
        self.assertEqual(request.authoring_intent, "Relative pacing only")

    def test_text_request_requires_explicit_scenario(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "missing-scenario.txt"
            path.write_text(
                "script_profile: kaishu\ntext: |\n  永\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "scenario"):
                load_text_request(path)

    def test_compose_rejects_missing_or_unsupported_scenario(self):
        for scenario in (None, "invented_scenario"):
            with self.subTest(scenario=scenario):
                request = AuthoringRequest(
                    text="字", script_profile="kaishu", scenario=scenario
                )
                with self.assertRaisesRegex(ValueError, "scenario"):
                    compose_score(
                        request,
                        knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
                    )

    def test_scenario_profile_is_applied_to_the_work_hierarchy(self):
        request = AuthoringRequest(
            text="甲乙\n丙丁", script_profile="kaishu", scenario="rhythm_authored",
            stroke_plans=synthetic_stroke_plans("甲乙\n丙丁"),
        )
        score, report = compose_score(
            request, knowledge_root=Path("/__general_composer_test_empty_knowledge__")
        )
        self.assertEqual(
            score["work"]["information"]["attributes"]["authoring_scenario"],
            "rhythm_authored",
        )
        self.assertIn("rhythm", score["work"])
        self.assertIn("rhythm", score["work"]["pages"][0]["lines"][0])
        self.assertIn("rhythm", score["work"]["pages"][0]["lines"][0]["characters"][0])
        self.assertEqual(report["scenario"], "rhythm_authored")
        serialized = json.dumps(score, ensure_ascii=False).lower()
        self.assertNotIn("stroke_geometry", serialized)
        self.assertNotIn("trajectory_points", serialized)

    def test_human_can_edit_and_persist_a_calligrapher_specific_stroke_variant(self):
        request = AuthoringRequest(
            text="甲", script_profile="kaishu", scenario="quiet_studio",
            stroke_plans=synthetic_stroke_plans("甲"),
        )
        score, _ = compose_score(
            request, allow_proposed=True,
            knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
        )
        taxonomy = __import__(
            "layer2_notation.notation_system.validation.taxonomy_loader",
            fromlist=["load_all_domain_taxonomies"],
        ).load_all_domain_taxonomies()
        stroke_type = next(
            item["id"] for item in taxonomy["WORK"]["concepts"]
            if "stroke" in item.get("scope", [])
        )
        character_id = score["work"]["pages"][0]["lines"][0]["characters"][0]["character_id"]
        apply_human_stroke_plan(
            score, character_id,
            {
                "plan_status": "complete",
                "strokes": [
                    {"stroke_index": 1, "stroke_type_concept_id": stroke_type, "rhythm": {}, "performance": {}},
                    {"stroke_index": 2, "stroke_type_concept_id": stroke_type, "rhythm": {}, "performance": {}},
                ],
            },
            author="human reviewer", calligrapher="Calligrapher A",
            revision="2", rationale="Edited instance-specific stroke order.",
        )
        plan = score["work"]["pages"][0]["lines"][0]["characters"][0]["stroke_plan"]
        self.assertEqual(2, len(plan["strokes"]))
        self.assertEqual("human_edited", plan["authoring"]["origin"])
        self.assertEqual("Calligrapher A", plan["authoring"]["calligrapher"])
        with tempfile.TemporaryDirectory() as tmp:
            saved = save_score_instance(score, Path(tmp) / "variant.json", allow_proposed=True)
            self.assertTrue(saved.is_file())
            persisted = json.loads(saved.read_text(encoding="utf-8"))
            self.assertEqual(2, len(persisted["work"]["pages"][0]["lines"][0]["characters"][0]["stroke_plan"]["strokes"]))

    def test_instance_generation_fails_without_determinate_stroke_plans(self):
        request = AuthoringRequest(
            text="未知字", script_profile="kaishu", scenario="quiet_studio"
        )
        with self.assertRaisesRegex(ValueError, "determinate stroke type and sequence"):
            compose_score(
                request, knowledge_root=Path("/__general_composer_test_empty_knowledge__")
            )

    def test_invalid_script_is_rejected(self):
        with self.assertRaises(ValueError):
            compose_score(
                AuthoringRequest(text="字", script_profile="invented"),
                knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
            )


if __name__ == "__main__":
    unittest.main()
