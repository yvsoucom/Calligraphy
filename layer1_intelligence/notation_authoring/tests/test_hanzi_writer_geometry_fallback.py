"""Regression tests for geometry-free, source-supported stroke segmentation."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

import json
from pathlib import Path
from types import SimpleNamespace
import unittest

from jsonschema import Draft202012Validator

from layer1_intelligence.notation_authoring.character_knowledge_resolver import (
    resolve_character_knowledge,
)
from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    SCHEMA_PATH,
    compose_score,
    load_text_request,
)
from layer2_notation.notation_system.validation.score_semantic_validator import validate_score

REPO_ROOT = Path(__file__).resolve().parents[3]
KNOWLEDGE_ROOT = REPO_ROOT / "layer1_intelligence" / "knowledge"
SOURCE_SCORE = (
    REPO_ROOT / "layer2_notation" / "notation_instance" / "instances"
    / "libai_jingyesi_kaishu_v1.2.1.json"
)
REQUEST = (
    REPO_ROOT / "layer1_intelligence" / "notation_authoring" / "requests"
    / "libai_jingyesi_kaishu.txt"
)
EXECUTION_GEOMETRY_FIELDS = {
    "geometry_format", "geometry_path", "median_points", "coordinate_space",
}


def walk_dicts(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk_dicts(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_dicts(child)


def stroke_ids_in_source_order(score):
    return [
        item["stroke_id"] for item in walk_dicts(score)
        if isinstance(item.get("stroke_id"), str)
    ]


class HanziWriterSegmentationEvidenceTests(unittest.TestCase):
    def _resolve(self, glyph):
        score = {
            "provenance": [],
            "work": {
                "pages": [{
                    "lines": [{
                        "characters": [{
                            "character_id": f"char-{ord(glyph):x}",
                            "glyph": glyph,
                        }]
                    }]
                }]
            },
        }
        report = resolve_character_knowledge(
            score,
            SimpleNamespace(script_profile="kaishu"),
            knowledge_root=KNOWLEDGE_ROOT,
            repo_root=REPO_ROOT,
        )
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        return score, report, character

    def test_missing_glyphs_keep_only_source_segmentation_and_order(self):
        expected_counts = {"疑": 14, "霜": 17, "望": 11}
        for glyph, expected_count in expected_counts.items():
            with self.subTest(glyph=glyph):
                score, report, character = self._resolve(glyph)
                plan = character["stroke_plan"]
                self.assertEqual(plan["plan_status"], "complete")
                self.assertEqual(len(plan["strokes"]), expected_count)
                segmentation = character["information"]["attributes"]["source_stroke_segmentation"]
                self.assertEqual(segmentation["status"], "source_supported_segmentation_only")
                self.assertEqual(segmentation["stroke_count"], expected_count)
                self.assertEqual(
                    [item["stroke_index"] for item in plan["strokes"]],
                    list(range(1, expected_count + 1)),
                )
                self.assertEqual(
                    [item["stroke_id"] for item in plan["strokes"]],
                    [f"{character['character_id']}-stroke-{i}" for i in range(1, expected_count + 1)],
                )
                self.assertTrue(all(
                    item["stroke_type_concept_id"] == "cwsr.work.stroke.path_geometry"
                    and isinstance(item["rhythm"], dict)
                    and isinstance(item["performance"], dict)
                    for item in plan["strokes"]
                ))
                self.assertTrue(segmentation["source_record_url"])
                self.assertTrue(segmentation["source_blob_sha"])
                self.assertIn(
                    "prov-knowledge-hanzi-writer-data-arphic",
                    {item["provenance_id"] for item in score["provenance"]},
                )
                occurrence = next(item for item in report["occurrences"] if item["glyph"] == glyph)
                self.assertEqual(occurrence["knowledge_status"], "source_ordered_segmentation_only")
                self.assertTrue(occurrence["stroke_plan_added"])
                self.assertFalse(EXECUTION_GEOMETRY_FIELDS.intersection(
                    key for node in walk_dicts(score)
                    for key in node.keys()
                ))

    def test_non_kaishu_does_not_use_font_segmentation_fallback(self):
        score = {
            "provenance": [],
            "work": {
                "pages": [{
                    "lines": [{
                        "characters": [{"character_id": "char-x", "glyph": "疑"}]
                    }]
                }]
            },
        }
        report = resolve_character_knowledge(
            score,
            SimpleNamespace(script_profile="xingshu"),
            knowledge_root=KNOWLEDGE_ROOT,
            repo_root=REPO_ROOT,
        )
        character = score["work"]["pages"][0]["lines"][0]["characters"][0]
        self.assertNotIn("stroke_plan", character)
        self.assertNotIn("source_stroke_segmentation", character.get("information", {}).get("attributes", {}))
        occurrence = next(item for item in report["occurrences"] if item["glyph"] == "疑")
        self.assertEqual(occurrence["knowledge_status"], "no_exact_character_sequence")

    def test_general_composer_generates_geometry_free_candidate_with_all_source_stroke_ids(self):
        request = load_text_request(REQUEST)
        score, coverage = compose_score(request, use_web_research=False)
        original = json.loads(SOURCE_SCORE.read_text(encoding="utf-8"))

        self.assertEqual(stroke_ids_in_source_order(score), stroke_ids_in_source_order(original))
        self.assertEqual(len(stroke_ids_in_source_order(score)), 153)
        self.assertEqual(len(set(stroke_ids_in_source_order(score))), 153)
        self.assertFalse(EXECUTION_GEOMETRY_FIELDS.intersection(
            key for node in walk_dicts(score) for key in node.keys()
        ))
        self.assertEqual(coverage["source_segmented_characters"], 3)
        self.assertEqual(coverage["source_segmented_stroke_units"], 42)
        self.assertEqual(coverage["stroke_instances_composed"], 153)

        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertEqual(list(Draft202012Validator(schema).iter_errors(score)), [])
        self.assertEqual(validate_score(score, allow_proposed=True), [])

        characters = [
            character
            for page in score["work"]["pages"]
            for line in page["lines"]
            for character in line["characters"]
        ]
        self.assertTrue(all(isinstance(character.get("size"), dict) for character in characters))
        self.assertTrue(any(
            character.get("stroke_plan")
            for character in characters
        ))
        source_only = [
            character for character in characters
            if character.get("information", {}).get("attributes", {}).get("source_stroke_segmentation")
        ]
        self.assertEqual({item["glyph"] for item in source_only}, {"疑", "霜", "望"})
        self.assertTrue(all(
            isinstance(stroke.get("rhythm"), dict)
            and isinstance(stroke.get("performance"), dict)
            for character in characters
            for stroke in (character.get("stroke_plan") or {}).get("strokes", [])
        ))
        self.assertIn(
            "prov-knowledge-hanzi-writer-data-arphic",
            {item["provenance_id"] for item in score["provenance"]},
        )


if __name__ == "__main__":
    unittest.main()
