"""Tests for the general-purpose CWSR v1.2.1 authoring composer."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from layer1_intelligence.knowledge.knowledge_discovery import (
    retrieve_sqlite_knowledge, sqlite_claims_as_partial_knowledge,
)
from layer1_intelligence.knowledge.knowledge_store import (
    open_knowledge_database, upsert_source, upsert_character, add_claim,
    add_claim_evidence, review_claim, add_decomposition_candidate,
    add_decomposition_evidence, review_decomposition,
)
from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    AuthoringRequest,
    compose_score,
    compose,
    parse_request_text,
    apply_human_stroke_plan,
    save_score_instance,
    load_text_request,
    parse_text,
    retrieve_knowledge,
    _annotate_stroke_component_membership,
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
        for glyph in dict.fromkeys(ch for ch in text if not ch.isspace() and ch not in "，。！？；：、,.!?;:")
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


    def test_omitted_rhythm_and_performance_expand_to_versioned_neutral_defaults(self):
        request = AuthoringRequest(
            text="甲乙",
            stroke_plans=synthetic_stroke_plans("甲乙"),
        )
        score, report = compose_score(
            request,
            knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
        )
        self.assertEqual(score["rhythm"]["unit_system"]["kind"], "relative")
        self.assertFalse(score["rhythm"]["unit_system"]["clock_based"])
        self.assertEqual(
            [event["unit_count"] for event in score["rhythm"]["events"] if event["event_type"] == "gap"],
            [1],
        )
        self.assertEqual(
            [event["scope"] for event in score["rhythm"]["events"] if event["event_type"] == "gap"],
            ["character_gap"],
        )
        preparation = score["performance"]["preparation"]
        self.assertEqual(len(preparation["actions"]), 6)
        resource_ids = {resource["resource_id"] for resource in preparation["resources"]}
        self.assertTrue(all(
            set(action["resource_ids"]).issubset(resource_ids)
            for action in preparation["actions"]
        ))
        origins = score["work"]["information"]["attributes"]["rhythm_performance_authoring"]
        self.assertEqual(origins["rhythm"]["origin"], "composer_default")
        self.assertEqual(origins["performance"]["origin"], "composer_default")
        self.assertEqual(origins["rhythm"]["profile_id"], "cwsr.neutral.rhythm-performance")
        self.assertEqual(origins["rhythm"]["profile_version"], "1.0.0")
        self.assertEqual(report["request_normalization"]["rhythm"], "composer_default")
        self.assertEqual(report["request_normalization"]["performance"], "composer_default")
        self.assertTrue(any(
            item.get("provenance_id") == "prov-cwsr-neutral-rhythm-performance-1-0-0"
            for item in score["provenance"]
        ))

    def test_relative_stroke_units_and_compound_decomposition_are_explicit(self):
        simple_plans = synthetic_stroke_plans("甲")
        simple_plans["甲"]["strokes"][0]["stroke_type_concept_id"] = "cwsr.work.stroke.family.horizontal"
        simple_score, _ = compose_score(
            AuthoringRequest(text="甲", stroke_plans=simple_plans),
            knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
        )
        simple_event = next(
            event for event in simple_score["rhythm"]["events"]
            if event["event_type"] == "stroke_units"
        )
        self.assertEqual(simple_event["unit_count"], 1)
        self.assertEqual(simple_event["derivation"], "simple_stroke")

        compound_plans = synthetic_stroke_plans("乙")
        compound_plans["乙"]["strokes"][0]["stroke_type_concept_id"] = "cwsr.work.stroke.family.compound"
        unresolved_score, _ = compose_score(
            AuthoringRequest(text="乙", stroke_plans=compound_plans),
            knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
        )
        unresolved = next(
            event for event in unresolved_score["rhythm"]["events"]
            if event["event_type"] == "stroke_units"
        )
        self.assertIsNone(unresolved["unit_count"])
        self.assertEqual(unresolved["derivation"], "unresolved")

        compound_plans["乙"]["strokes"][0]["component_stroke_ids"] = ["segment-a", "segment-b", "segment-c"]
        compound_score, _ = compose_score(
            AuthoringRequest(text="乙", stroke_plans=compound_plans),
            knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
        )
        compound = next(
            event for event in compound_score["rhythm"]["events"]
            if event["event_type"] == "stroke_units"
        )
        self.assertEqual(compound["unit_count"], 3)
        self.assertEqual(compound["derivation"], "explicit_compound_components")

    def test_line_gap_uses_two_relative_units(self):
        request = AuthoringRequest(
            text="甲乙\n丙丁",
            stroke_plans=synthetic_stroke_plans("甲乙\n丙丁"),
        )
        score, _ = compose_score(
            request,
            knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
        )
        line_gaps = [
            event for event in score["rhythm"]["events"]
            if event["scope"] == "line_gap"
        ]
        self.assertEqual(len(line_gaps), 1)
        self.assertEqual(line_gaps[0]["unit_count"], 2)
        self.assertEqual(line_gaps[0]["derivation"], "structural_gap")

    def test_explicit_rhythm_and_performance_objects_override_neutral_defaults(self):
        rhythm = {"notes": "Human-authored notation-level rhythm note."}
        performance = {"notes": "Human-authored artistic performance context."}
        request = AuthoringRequest(
            text="甲乙",
            rhythm=rhythm,
            performance=performance,
            stroke_plans=synthetic_stroke_plans("甲乙"),
        )
        score, _ = compose_score(
            request,
            knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
        )
        self.assertEqual(score["rhythm"], rhythm)
        self.assertEqual(score["performance"], performance)
        origins = score["work"]["information"]["attributes"]["rhythm_performance_authoring"]
        self.assertEqual(origins["rhythm"], {"origin": "explicit"})
        self.assertEqual(origins["performance"], {"origin": "explicit"})
        self.assertFalse(any(
            item.get("provenance_id", "").startswith(
                "prov-cwsr-neutral-rhythm-performance-"
            )
            for item in score["provenance"]
        ))


    def test_neutral_defaults_apply_per_section_without_overwriting_explicit_input(self):
        rhythm = {"notes": "Explicit rhythm context only."}
        request = AuthoringRequest(
            text="甲乙",
            rhythm=rhythm,
            performance=None,
            stroke_plans=synthetic_stroke_plans("甲乙"),
        )
        score, report = compose_score(
            request,
            knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
        )
        self.assertEqual(score["rhythm"], rhythm)
        self.assertIn("preparation", score["performance"])
        origins = score["work"]["information"]["attributes"]["rhythm_performance_authoring"]
        self.assertEqual(origins["rhythm"], {"origin": "explicit"})
        self.assertEqual(origins["performance"]["origin"], "composer_default")
        self.assertEqual(report["request_normalization"]["rhythm"], "explicit")
        self.assertEqual(report["request_normalization"]["performance"], "composer_default")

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

    def test_sqlite_retrieval_separates_reviewed_and_unreviewed_exact_glyph_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            database_path = Path(tmp) / "knowledge.sqlite3"
            db = open_knowledge_database(database_path)
            try:
                upsert_character(db, glyph="永", script_profile="kaishu", language="zh-Hans")
                upsert_source(db, source_id="test-source", title="Test source",
                              url="https://example.org/calligraphy", source_type="test")
                claim_id = add_claim(db, subject_type="character", subject_id="永",
                                     predicate="WORK:stroke_sequence",
                                     claim_text="Reviewed exact-glyph sequence claim.", created_by="test")
                add_claim_evidence(db, claim_id=claim_id, relation="supports",
                                   evidence_text="Source documents this glyph.",
                                   locator="section 1", source_id="test-source")
                review_claim(db, claim_id=claim_id, decision="approve",
                             reviewer="test reviewer", rationale="Evidence supports exact glyph.")
                add_claim(db, subject_type="character", subject_id="永",
                          predicate="PERFORMANCE:brush_action",
                          claim_text="Unreviewed performance hypothesis.", created_by="test")
                decomposition_id = add_decomposition_candidate(
                    db, glyph="永", script_profile="kaishu",
                    parts=[{"glyph": "水", "role": "component"}],
                    source_ids=["test-source"], created_by="test")
                add_decomposition_evidence(db, decomposition_id=decomposition_id,
                    source_id="test-source", evidence_text="Candidate evidence.", locator="figure 2")
                review_decomposition(db, decomposition_id=decomposition_id, decision="approve",
                    reviewer="test reviewer", rationale="Evidence supports decomposition.")
                db.commit()
            finally:
                db.close()
            result = retrieve_sqlite_knowledge(database_path, glyphs=["永", "山"],
                                               script_profile="kaishu")
            self.assertEqual(result["status"], "retrieved")
            self.assertEqual(result["requested_glyphs"], ["山", "永"])
            self.assertEqual(len(result["reviewed_claims"]), 1)
            self.assertEqual(len(result["unreviewed_claims"]), 1)
            self.assertEqual(len(result["approved_decompositions"]), 1)
            self.assertFalse(result["promotion_performed"])
            self.assertFalse(result["score_mutation_performed"])
            partial = sqlite_claims_as_partial_knowledge(result, {
                "tasks": [
                    {"scope": "character", "scope_content": "永", "node_id": "char-yong"},
                    {"scope": "character", "scope_content": "山", "node_id": "char-shan"},
                ]
            })
            self.assertEqual(len(partial), 1)
            self.assertEqual(partial[0]["domain"], "WORK")
            self.assertEqual(partial[0]["applies_to"], ["char-yong"])
            self.assertFalse(partial[0]["coverage_complete"])

    def test_sqlite_candidate_decomposition_is_attached_before_file_candidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            database_path = Path(tmp) / "knowledge.sqlite3"
            db = open_knowledge_database(database_path)
            try:
                upsert_character(db, glyph="床", script_profile="kaishu", language="zh-Hans")
                upsert_source(
                    db, source_id="sqlite-candidate-source", title="Candidate component evidence",
                    url="https://example.org/sqlite-candidate", source_type="test",
                )
                decomposition_id = add_decomposition_candidate(
                    db, glyph="床", script_profile="kaishu",
                    parts=[
                        {"glyph": "广", "role": "structural_component", "position": "enclosing"},
                        {"glyph": "木", "role": "structural_component", "position": "enclosed"},
                    ],
                    source_ids=["sqlite-candidate-source"],
                    method="reviewable_database_candidate",
                    notes="Candidate entered for composer integration test.",
                    created_by="test",
                )
                add_decomposition_evidence(
                    db, decomposition_id=decomposition_id,
                    source_id="sqlite-candidate-source",
                    evidence_text="Synthetic test evidence for candidate attachment.",
                    locator="test fixture, decomposition record",
                )
                db.commit()
            finally:
                db.close()

            score, report = compose_score(
                AuthoringRequest(text="床", script_profile="kaishu", language="zh-Hans"),
                knowledge_root=ROOT / "layer1_intelligence" / "knowledge",
                knowledge_database_path=database_path,
                use_web_research=False,
                persist_research_reports=False,
            )

        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        structure = character["information"]["attributes"]["character_component_structure"]
        self.assertEqual(structure["status"], "SQLITE_DECOMPOSITION_CANDIDATE")
        self.assertTrue(structure["review_required"])
        self.assertEqual(
            [item["glyph"] for item in character["components"]],
            ["广", "木"],
        )
        self.assertTrue(all(
            item["decomposition_status"] == "candidate"
            and item["origin"] == "sourced"
            and item["source_refs"] == ["sqlite-candidate-source"]
            for item in character["components"]
        ))
        self.assertEqual(
            structure["candidate_decompositions"][0]["decomposition_id"],
            decomposition_id,
        )
        self.assertEqual(
            structure["candidate_decompositions"][0]["evidence"][0]["locator"],
            "test fixture, decomposition record",
        )
        self.assertEqual(
            report["sqlite_component_decompositions"]["candidate_occurrences_attached"],
            1,
        )
        self.assertEqual(
            report["sqlite_component_decompositions"]["components_attached"],
            2,
        )
        # The file-based MIT candidate for 床 must not replace the DB candidate.
        self.assertEqual(structure["status"], "SQLITE_DECOMPOSITION_CANDIDATE")
        self.assertIn(
            f"prov-layer1-sqlite-decomposition-{decomposition_id}",
            structure["provenance_refs"],
        )
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertEqual([], list(Draft202012Validator(schema).iter_errors(score)))

    def test_sqlite_retrieval_is_fail_soft_when_database_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = retrieve_sqlite_knowledge(Path(tmp) / "missing.sqlite3",
                                               glyphs=["永"], script_profile="kaishu")
        self.assertEqual(result["status"], "database_unavailable")
        self.assertEqual(result["reviewed_claims"], [])
        self.assertFalse(result["promotion_performed"])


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


    def test_text_request_accepts_optional_brief_and_omitted_defaults(self):
        request = parse_request_text(
            "Please make a source transcription study.\n"
            "Title: Minimal example\n"
            "---TEXT---\n"
            "一\n二"
        )
        self.assertEqual(request.text, "一\n二")
        self.assertEqual(request.script_profile, "kaishu")
        self.assertIsNone(request.scenario)
        self.assertEqual(request.title, "Minimal example")
        self.assertEqual(request.request_normalization["script_profile"], "default:kaishu")
        self.assertEqual(request.request_normalization["scenario"], "omitted")

    def test_text_request_extracts_explicit_script_and_optional_style(self):
        request = parse_request_text(
            "A short authored example.\n"
            "Script: Xingshu\n"
            "Style: Mi Fu\n"
            "Mode: experimental calligraphy workshop\n"
            "Score ID: custom-score-id\n"
            "Score Version: 2.0-draft\n"
            "---TEXT---\n"
            "山重水复疑无路。"
        )
        self.assertEqual(request.script_profile, "xingshu")
        self.assertEqual(request.style, "Mi Fu")
        self.assertEqual(request.scenario, "experimental calligraphy workshop")
        self.assertEqual(request.score_id, "custom-score-id")
        self.assertEqual(request.score_version, "2.0-draft")
        self.assertEqual(request.text, "山重水复疑无路。")

    def test_compose_allows_omitted_or_user_defined_mode_without_templates(self):
        for scenario in (None, "a user-defined ceremony and writing process"):
            request = AuthoringRequest(
                text="字", scenario=scenario,
                stroke_plans=synthetic_stroke_plans("字"),
            )
            score, report = compose_score(
                request, knowledge_root=Path("/__general_composer_test_empty_knowledge__")
            )
            self.assertEqual(report["scenario"], scenario)
            self.assertEqual(score["metadata"]["script_profile"], "kaishu")
            self.assertNotIn("rhythm", score["work"])
            self.assertNotIn("performance", score["work"])
            if scenario:
                self.assertEqual(
                    score["work"]["information"]["attributes"]["authoring_scenario"],
                    scenario,
                )

    def test_scenario_label_does_not_invent_rhythm_or_performance(self):
        request = AuthoringRequest(
            text="甲乙\n丙丁", script_profile="kaishu",
            scenario="rhythm_authored",
            stroke_plans=synthetic_stroke_plans("甲乙\n丙丁"),
        )
        score, report = compose_score(
            request, knowledge_root=Path("/__general_composer_test_empty_knowledge__")
        )
        self.assertEqual(
            score["work"]["information"]["attributes"]["authoring_scenario"],
            "rhythm_authored",
        )
        self.assertNotIn("rhythm", score["work"])
        self.assertNotIn("performance", score["work"])
        self.assertEqual(report["scenario"], "rhythm_authored")

    def test_optional_composition_rhythm_performance_sections_are_preserved(self):
        request = parse_request_text(
            "Composition:\nKeep the two editorial lines as supplied.\n"
            "Rhythm:\nDo not infer historical rhythm.\n"
            "Performance:\nDo not infer historical brush execution.\n"
            "---TEXT---\n甲\n乙"
        )
        score, report = compose_score(
            AuthoringRequest(
                text=request.text,
                script_profile=request.script_profile,
                composition_intent=request.composition_intent,
                rhythm_intent=request.rhythm_intent,
                performance_intent=request.performance_intent,
                stroke_plans=synthetic_stroke_plans(request.text),
            ),
            knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
        )
        attributes = score["work"]["information"]["attributes"]
        self.assertEqual(attributes["requested_composition_intent"], "Keep the two editorial lines as supplied.")
        self.assertEqual(attributes["requested_rhythm_intent"], "Do not infer historical rhythm.")
        self.assertEqual(attributes["requested_performance_intent"], "Do not infer historical brush execution.")
        self.assertTrue(report["request_normalization"]["authored_intent_sections"]["rhythm"])

    def test_file_and_in_memory_briefs_share_the_public_compose_entry_point(self):
        from unittest.mock import patch

        request_dir = (
            ROOT / "layer1_intelligence" / "notation_authoring" / "requests"
        )
        examples = [
            request_dir / "minimal_text_only.txt",
            request_dir / "yan_family_temple_opening_excerpt.txt",
        ]
        for path in examples:
            raw = path.read_text(encoding="utf-8")
            with self.subTest(path=path.name):
                with patch(
                    "layer1_intelligence.notation_authoring.general_cwsr_composer.compose_score",
                    return_value=({"ok": True}, {"ok": True}),
                ) as compose_score_mock:
                    result = compose(raw)
                self.assertEqual(result, ({"ok": True}, {"ok": True}))
                normalized = compose_score_mock.call_args.args[0]
                self.assertTrue(normalized.text)
                self.assertIn(normalized.script_profile, {"kaishu", "xingshu", "caoshu", "lishu", "zhuanshu", "other"})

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

    def test_source_transcription_composes_real_yan_family_temple_excerpt(self):
        text = "唐故通議大夫行薛王友柱國贈秘書少監國子祭酒\n太子少保顏君廟碑銘并序"
        request = AuthoringRequest(
            text=text,
            title="顏家廟碑 — opening transcription excerpt",
            creator="Yan Zhenqing (institutional attribution; historical transmission debated)",
            language="zh-Hant",
            script_profile="kaishu",
            scenario="source_transcription",
            style="Yan Zhenqing-attributed Kaishu; source-witness study",
            exemplar="Met object 64029 (visual reference only; distinct from NPM P1996 text witness)",
            score_id="cwsr-yan-family-temple-stele-opening-excerpt-kaishu-source-transcription-v1-2-1",
            authoring_intent="Create a source-grounded transcription excerpt without inventing historical performance, rhythm, geometry, or brush execution.",
            evidence_constraints="Text from NPM P1996; visual reference from Met 1977.375.14a-d is a separate witness. Line breaks are editorial. The NPM transcription's full stops after 祭酒 and 序 are omitted from stroke-character nodes and retained in work attributes. Stroke order is conventional CNS11643/GF 0023 data, not Yan Zhenqing's historical brush-event sequence.",
            work_attributes={
                "original_transcription_with_punctuation": "唐故通議大夫行薛王友柱國贈秘書少監國子祭酒。太子少保顏君廟碑銘并序。",
                "transcription_editorial_punctuation_omitted": ["。"],
                "transcription_layout_note": "Two editorial transcription lines; not a reproduction of the physical columns or page layout of either witness.",
                "stroke_sequence_evidence_note": "CNS11643 and GF 0023 provide conventional primary-feature stroke order, not the historical brush-event sequence of this rubbing or of Yan Zhenqing.",
            },
            source_refs=[
                "npm_yan_family_temple_stele_p1996_transcription",
                "met_yan_family_temple_stele_64029",
                "cns11643_full_character_library",
                "moe_gf0023_2020",
            ],
            text_source_refs=["npm_yan_family_temple_stele_p1996_transcription"],
            text_provenance={
                "provenance_id": "prov-npm-yf-p1996-text",
                "epistemic_status": "sourced",
                "source": "National Palace Museum, 顏氏家廟碑（一）冊, P1996",
                "description": "Opening inscription text transcribed from the NPM P1996 collection record. This is a distinct album witness from the Met 1977.375.14a-d rubbing.",
            },
            additional_provenance=[{
                "provenance_id": "prov-met-yf-64029-image",
                "epistemic_status": "sourced",
                "source": "The Metropolitan Museum of Art, object 64029",
                "description": "Visual reference image for the 20th-century rubbing of the stele dated 780; used as a separate visual witness, not as the source of the NPM text transcription.",
                "sha256": "cddd29cfe88163bb2c4e57b95632cf8d013c5b687418f08fdb891248063941fd",
            }],
        )
        score, report = compose_score(
            request, allow_proposed=True,
            use_web_research=False, persist_research_reports=False,
        )
        self.assertEqual(score["work"]["text"], text)
        self.assertEqual(
            score["work"]["information"]["attributes"]["original_transcription_with_punctuation"],
            "唐故通議大夫行薛王友柱國贈秘書少監國子祭酒。太子少保顏君廟碑銘并序。",
        )
        self.assertEqual(report["scenario"], "source_transcription")
        self.assertNotIn("rhythm", score["work"])
        self.assertNotIn("performance", score["work"])
        characters = [
            character
            for page in score["work"]["pages"]
            for line in page["lines"]
            for character in line["characters"]
        ]
        self.assertEqual(len(characters), len(text.replace("\n", "")))
        self.assertTrue(all(character["stroke_plan"]["plan_status"] == "complete" for character in characters))
        self.assertTrue(all(character["stroke_plan"]["strokes"] for character in characters))
        self.assertTrue(all(
            isinstance(stroke.get("rhythm"), dict) and isinstance(stroke.get("performance"), dict)
            for character in characters for stroke in character["stroke_plan"]["strokes"]
        ))
        self.assertEqual(score["work"]["information"]["epistemic_status"], "sourced")
        self.assertEqual(score["work"]["information"]["source_refs"], [
            "npm_yan_family_temple_stele_p1996_transcription"
        ])
        self.assertEqual(score["provenance"][0]["provenance_id"], "prov-npm-yf-p1996-text")
        with tempfile.TemporaryDirectory() as tmp:
            saved = save_score_instance(score, Path(tmp) / "yan_family_excerpt.json", allow_proposed=True)
            self.assertTrue(saved.is_file())

    def test_committed_yan_family_temple_excerpt_is_a_valid_layer2_instance(self):
        from layer2_notation.notation_system.validation.score_semantic_validator import validate_score

        path = (
            ROOT / "layer2_notation" / "notation_instance" / "instances"
            / "yan_zhenqing_yan_family_temple_stele_opening_excerpt_v1.2.1.json"
        )
        score = json.loads(path.read_text(encoding="utf-8"))
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertEqual(list(Draft202012Validator(schema).iter_errors(score)), [])
        self.assertEqual(validate_score(score, allow_proposed=True), [])
        self.assertEqual(score["schema_version"], "1.2.1")
        self.assertEqual(score["work"]["information"]["epistemic_status"], "sourced")
        self.assertEqual(
            score["work"]["information"]["source_refs"],
            ["npm_yan_family_temple_stele_p1996_transcription"],
        )
        self.assertIn("met_yan_family_temple_stele_64029", score["metadata"]["source_refs"])
        self.assertNotIn("rhythm", score["work"])
        self.assertNotIn("performance", score["work"])
        characters = [
            character
            for page in score["work"]["pages"]
            for line in page["lines"]
            for character in line["characters"]
        ]
        self.assertEqual(len(characters), 32)
        self.assertEqual(len({character["glyph"] for character in characters}), 29)
        self.assertTrue(all(
            character["stroke_plan"]["plan_status"] == "complete"
            and character["stroke_plan"]["detail_level"] == "primary_feature"
            for character in characters
        ))
        self.assertEqual(sum(
            len(character["stroke_plan"]["strokes"]) for character in characters
        ), 300)
        self.assertTrue(all(
            stroke["rhythm"] == {} and stroke["performance"] == {}
            for character in characters for stroke in character["stroke_plan"]["strokes"]
        ))
        self.assertIn(
            "prov-npm-yf-p1996-text",
            score["work"]["information"]["provenance_refs"],
        )

    def test_invalid_script_is_rejected(self):
        with self.assertRaises(ValueError):
            compose_score(
                AuthoringRequest(text="字", script_profile="invented"),
                knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
            )


    def test_reviewed_external_evidence_can_fill_unresolved_instance_glyph(self):
        request = AuthoringRequest(text="永", script_profile="kaishu", scenario="quiet_studio")
        external = [{
            "glyph": "永",
            "script": "kaishu",
            "jurisdiction": "Mainland China",
            "character_form": "standardized simplified form",
            "stroke_count": 3,
            "sequence_codes": [1, 2, 3],
            "source": {
                "title": "Reviewed character sequence source",
                "url": "https://example.org/characters/yong",
                "locator": "Table 1, entry 永",
                "accessed_at": "2026-12-23T00:00:00Z",
            },
            "evidence_claim": {
                "claim": "The cited entry gives this primary-feature sequence.",
                "evidence_text": "永: 1, 2, 3",
                "review_status": "reviewed",
                "reviewer": "test reviewer",
                "reviewed_at": "2026-12-23T00:00:00Z",
            },
        }]
        score, report = compose_score(
            request,
            knowledge_root=Path("/__general_composer_test_empty_knowledge__"),
            external_character_evidence=external,
        )
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertEqual(report["external_instance_evidence"]["applied_count"], 1)
        self.assertEqual(character["stroke_plan"]["detail_level"], "primary_feature")
        self.assertEqual(
            character["stroke_plan"]["authoring"]["origin"],
            "source_derived",
        )
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertEqual(list(Draft202012Validator(schema).iter_errors(score)), [])
        from layer2_notation.notation_system.validation.score_semantic_validator import validate_score
        self.assertEqual(validate_score(score, allow_proposed=True), [])




class ComposerLayoutProfileTests(unittest.TestCase):
    def test_layout_defaults_and_explicit_character_override(self):
        from layer1_intelligence.notation_authoring.general_cwsr_composer import _apply_layout_profile
        request = AuthoringRequest(text="明月", composition={"character_sizes":{"明":{"mode":"relative","relative_scale":1.25}}})
        score = {"work":{"work_id":"w","pages":[{"page_id":"p","lines":[{"line_id":"l","characters":[{"character_id":"c1","glyph":"明"},{"character_id":"c2","glyph":"月"}]}]}]}}
        _apply_layout_profile(score, request)
        line = score["work"]["pages"][0]["lines"][0]
        self.assertEqual(line["characters"][0]["size"]["origin"], "explicit")
        self.assertEqual(line["characters"][0]["size"]["relative_scale"], 1.25)
        self.assertEqual(line["characters"][1]["size"]["origin"], "composer_default")
        self.assertIn("layout", score["work"]["pages"][0])

if __name__ == "__main__":
    unittest.main()


class StrokeComponentMembershipTests(unittest.TestCase):
    def test_membership_and_two_sequence_scopes_are_explicit(self):
        score = {"work": {"pages": [{"lines": [{"characters": [
            {"character_id": "char-1", "glyph": "明", "components": [
                {"component_id": "comp-sun", "glyph": "日", "decomposition_status": "verified_exact_glyph"}
            ], "stroke_plan": {"strokes": [
                {"stroke_id": "s1", "stroke_index": 1, "component_id": "comp-sun",
                 "component_sequence_index": 1, "source_refs": ["src:1"]},
                {"stroke_id": "s2", "stroke_index": 2},
            ]}}
        ]}]}]}}
        coverage = _annotate_stroke_component_membership(score)
        strokes = score["work"]["pages"][0]["lines"][0]["characters"][0]["stroke_plan"]["strokes"]
        self.assertEqual(strokes[0]["component_membership"]["status"], "ASSIGNED")
        self.assertEqual(strokes[0]["component_membership"]["component_id"], "comp-sun")
        self.assertEqual(strokes[0]["component_membership"]["component_sequence_index"], 1)
        self.assertEqual(strokes[0]["character_sequence_index"], 1)
        self.assertEqual(strokes[1]["component_membership"]["status"], "UNRESOLVED")
        self.assertTrue(strokes[1]["component_membership"]["review_required"])
        self.assertEqual(coverage["strokes_with_component_assignment"], 1)
        self.assertEqual(coverage["strokes_with_unresolved_component_membership"], 1)


class ReviewedCalligraphyEvidenceIntegrationTests(unittest.TestCase):
    def _plan(self, count):
        return {
            "plan_status": "complete",
            "authoring": {"author": "reviewed-evidence integration test", "origin": "human_authored"},
            "strokes": [{
                "stroke_id": f"template-{index}",
                "stroke_index": index,
                "stroke_type_concept_id": "cwsr.work.stroke.family.horizontal",
                "rhythm": {},
                "performance": {},
            } for index in range(1, count + 1)],
        }

    def test_reviewed_exact_glyph_component_map_assigns_both_sequence_scopes(self):
        request = AuthoringRequest(
            text="明", script_profile="kaishu", language="zh-Hans",
            stroke_plans={"明": self._plan(8)},
        )
        score, report = compose_score(
            request,
            knowledge_root=ROOT / "layer1_intelligence" / "knowledge",
            use_web_research=False,
        )
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertEqual(
            ["日", "月"], [component["glyph"] for component in character["components"]]
        )
        strokes = character["stroke_plan"]["strokes"]
        self.assertEqual(8, report["component_membership"]["strokes_with_component_assignment"])
        self.assertEqual(
            [1, 2, 3, 4, 1, 2, 3, 4],
            [stroke["component_membership"]["component_sequence_index"] for stroke in strokes],
        )
        self.assertEqual(list(range(1, 9)), [
            stroke["component_membership"]["character_sequence_index"] for stroke in strokes
        ])
        self.assertTrue(all(
            stroke["component_membership"]["status"] == "ASSIGNED"
            and not stroke["component_membership"]["review_required"]
            for stroke in strokes
        ))
        self.assertEqual(
            ["明"], report["reviewed_component_evidence"]["applied_glyphs"]
        )
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertEqual([], list(Draft202012Validator(schema).iter_errors(score)))

    def test_candidate_component_partition_never_assigns_membership(self):
        request = AuthoringRequest(
            text="床", script_profile="kaishu", language="zh-Hans",
            stroke_plans={"床": self._plan(7)},
        )
        score, report = compose_score(
            request,
            knowledge_root=ROOT / "layer1_intelligence" / "knowledge",
            use_web_research=False,
        )
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertEqual(0, report["reviewed_component_evidence"]["applied_occurrences"])
        self.assertTrue(all(
            stroke["component_membership"]["status"] == "UNRESOLVED"
            for stroke in character["stroke_plan"]["strokes"]
        ))

    def test_compound_constituents_require_exact_reviewed_evidence(self):
        from layer1_intelligence.knowledge.reviewed_calligraphy_evidence import (
            apply_reviewed_compound_stroke_evidence,
        )
        score = {"work": {"pages": [{"lines": [{"characters": [{
            "glyph": "永", "stroke_plan": {"strokes": [{
                "stroke_index": 1, "stroke_id": "s1",
            }]}
        }]}]}]}}
        record = {
            "glyph": "永", "script_profile": "kaishu", "character_form": "modern standardized simplified Chinese character", "stroke_index": 1,
            "review_status": "mapped_reviewed",
            "verification_status": "reviewed_exact_scope",
            "reviewer": "reviewer", "source_refs": ["gf-test"],
            "constituent_ids": ["segment-a", "segment-b"],
            "movement_continuity": "multiple_separate_movements",
            "constituent_unit_kind": "stroke_primitive",
            "lift_or_recontact_evidence": "The reviewed source explicitly identifies separate brush contacts.",
            "claims": [{
                "claim": "The source identifies two ordered stroke primitives.",
                "evidence_text": "Reviewed source evidence for two separate brush contacts.",
                "locator": "figure 2, stroke breakdown",
                "source_refs": ["gf-test"],
            }],
        }
        sources = [{"source_id": "gf-test", "url": "https://example.org/compound"}]
        mismatch = apply_reviewed_compound_stroke_evidence(
            score, [record], sources, script_profile="xingshu",
            character_form="modern standardized simplified Chinese character"
        )
        self.assertEqual(0, mismatch["reviewed_compound_sequences_applied"])
        match = apply_reviewed_compound_stroke_evidence(
            score, [record], sources, script_profile="kaishu",
            character_form="modern standardized simplified Chinese character"
        )
        self.assertEqual(1, match["reviewed_compound_sequences_applied"])
        stroke = score["work"]["pages"][0]["lines"][0]["characters"][0]["stroke_plan"]["strokes"][0]
        self.assertEqual(["segment-a", "segment-b"], stroke["compound_stroke_structure"]["constituent_stroke_ids"])
        self.assertFalse(stroke["compound_stroke_structure"]["review_required"])

    def test_continuous_compound_shape_is_recorded_as_trajectory_phases_not_strokes(self):
        from layer1_intelligence.knowledge.reviewed_calligraphy_evidence import (
            apply_reviewed_compound_stroke_evidence,
        )
        score = {"work": {"pages": [{"lines": [{"characters": [{
            "glyph": "永", "stroke_plan": {"strokes": [{
                "stroke_index": 1, "stroke_id": "s1",
            }]}
        }]}]}]}}
        record = {
            "glyph": "永", "script_profile": "kaishu",
            "character_form": "modern standardized simplified Chinese character",
            "stroke_index": 1, "review_status": "mapped_reviewed",
            "verification_status": "reviewed_exact_scope", "reviewer": "reviewer",
            "source_refs": ["gf-test"], "constituent_ids": ["phase-a", "phase-b"],
            "movement_continuity": "continuous_single_movement",
            "constituent_unit_kind": "trajectory_phase",
            "lift_or_recontact_evidence": "The source describes one uninterrupted movement with directional phases.",
            "claims": [{
                "claim": "The shape contains phases within one continuous movement.",
                "evidence_text": "Reviewed evidence describes one continuous movement.",
                "locator": "diagram 1",
                "source_refs": ["gf-test"],
            }],
        }
        result = apply_reviewed_compound_stroke_evidence(
            score, [record], [{"source_id": "gf-test", "url": "https://example.org/compound"}],
            script_profile="kaishu",
            character_form="modern standardized simplified Chinese character",
        )
        stroke = score["work"]["pages"][0]["lines"][0]["characters"][0]["stroke_plan"]["strokes"][0]
        self.assertEqual(1, result["reviewed_compound_audits_applied"])
        self.assertEqual(0, result["reviewed_compound_sequences_applied"])
        self.assertEqual("trajectory_phase", stroke["information"]["attributes"]["compound_stroke_audit"]["constituent_unit_kind"])
        self.assertNotIn("component_stroke_ids", stroke)
