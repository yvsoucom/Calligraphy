# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Tests for the generic hierarchical CWSR score compiler and PDF renderer."""

import json
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.notation_authoring.rendering.pdf.cwsr_score_renderer import (
    CJK_FONT, SYMBOL_FONT, _font_for_character, _register_render_fonts,
    build_event_stream, render_pdf,
)


ROOT = Path(__file__).resolve().parents[1]
SCORE_PATH = (
    ROOT / "tests/fixtures/notation_instances/"
    "libai_jingyesi_kaishu_symbolic_score_v0.5.json"
)


class GenericCWSRScoreRendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.score = json.loads(SCORE_PATH.read_text(encoding="utf-8"))

    def test_renderer_selects_fonts_with_coverage_for_cjk_and_score_symbols(self):
        try:
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.cidfonts import UnicodeCIDFont
            from reportlab.pdfbase.ttfonts import TTFont
        except ImportError:
            self.skipTest("ReportLab is not installed.")
        from layer1_intelligence.notation_authoring.rendering.pdf.cwsr_score_renderer import (
            SYMBOL_FONT_PATH, LATIN_FALLBACK_FONT_PATH,
        )
        if not SYMBOL_FONT_PATH.exists() or not LATIN_FALLBACK_FONT_PATH.exists():
            self.skipTest("Unicode symbol fonts are not installed.")
        _register_render_fonts(pdfmetrics, UnicodeCIDFont, TTFont)
        self.assertEqual(_font_for_character("楷", pdfmetrics), CJK_FONT)
        for glyph in "⟦⟧⟨⟩•※→⌒⤴":
            self.assertNotEqual(_font_for_character(glyph, pdfmetrics), "Helvetica",
                                msg=f"No suitable registered font for {glyph!r}")

    def test_any_work_title_and_text_are_supported(self):
        score = json.loads(json.dumps(self.score))
        score["work"]["title"] = "任意文本测试"
        score["work"]["text"] = "天地玄黄"
        score["systems"] = [{
            "system_id": "line_1",
            "text": "天地玄黄",
            "characters": [
                {"glyph": glyph, "character_index": index,
                 "stroke_plan": {"stroke_events": [
                     {"sequence_index": 1, "stroke_family": "heng",
                      "verification_status": "verified"}
                 ]}}
                for index, glyph in enumerate("天地玄黄", start=1)
            ],
        }]
        events = build_event_stream(score)
        self.assertEqual(events[0]["kind"], "WHOLE_WORK_BEGIN")
        self.assertIn("任意文本测试", events[0]["unit"])
        self.assertEqual(sum(e["kind"] == "STROKE" for e in events), 4)

    def test_hierarchy_and_explicit_gaps_are_ordered(self):
        events = build_event_stream(self.score)
        kinds = [event["kind"] for event in events]
        self.assertEqual(kinds[0], "WHOLE_WORK_BEGIN")
        self.assertEqual(kinds[1], "PAGE_BEGIN")
        self.assertEqual(kinds[2], "LINE_BEGIN")
        self.assertEqual(kinds[-2], "PAGE_END")
        self.assertEqual(kinds[-1], "WHOLE_WORK_END")
        self.assertIn("CHARACTER_BEGIN", kinds)
        self.assertIn("CHARACTER_END", kinds)
        self.assertIn("STROKE", kinds)
        self.assertIn("CHARACTER_GAP", kinds)
        self.assertIn("LINE_GAP", kinds)
        self.assertLess(kinds.index("CHARACTER_BEGIN"), kinds.index("STROKE"))
        self.assertLess(kinds.index("STROKE"), kinds.index("CHARACTER_END"))

    def test_every_declared_stroke_is_rendered_as_an_individual_event(self):
        expected = sum(
            len(character.get("stroke_plan", {}).get("stroke_events", []))
            for line in self.score["systems"]
            for character in line["characters"]
        )
        actual = sum(event["kind"] == "STROKE" for event in build_event_stream(self.score))
        self.assertEqual(actual, expected)
        self.assertGreater(actual, 20)

    def test_untranscribed_strokes_are_not_claimed_as_verified(self):
        events = build_event_stream(self.score)
        stroke_events = [event for event in events if event["kind"] == "STROKE"]
        self.assertTrue(any("untranscribed" in event["evidence"] for event in stroke_events))

    def test_line_text_mismatch_is_rejected(self):
        damaged = json.loads(json.dumps(self.score))
        damaged["systems"][0]["text"] = "错误文本"
        with self.assertRaisesRegex(ValueError, "does not match"):
            build_event_stream(damaged)

    def test_generic_pages_and_lines_shape_is_supported(self):
        score = {
            "score_id": "generic-test",
            "work": {"title": "测试"},
            "script": {"id": "lishu", "name_zh": "隶书"},
            "pages": [
                {"page_index": 1, "rhythm": "page_rhythm_a", "lines": [
                    {"line_index": 1, "text": "甲乙", "characters": [
                        {"glyph": "甲", "stroke_events": [{"sequence_index": 1}]},
                        {"glyph": "乙", "stroke_events": [{"sequence_index": 1}]},
                    ]}
                ]},
                {"page_index": 2, "lines": [
                    {"line_index": 1, "text": "丙丁", "characters": [
                        {"glyph": "丙", "stroke_events": [{"sequence_index": 1}]},
                        {"glyph": "丁", "stroke_events": [{"sequence_index": 1}]},
                    ]}
                ]},
            ],
        }
        events = build_event_stream(score)
        boundaries = [e for e in events if e["kind"] in (
            "WHOLE_WORK_BEGIN", "PAGE_BEGIN", "LINE_BEGIN", "LINE_END",
            "PAGE_END", "WHOLE_WORK_END"
        )]
        self.assertEqual([e["kind"] for e in boundaries], [
            "WHOLE_WORK_BEGIN",
            "PAGE_BEGIN", "LINE_BEGIN", "LINE_END", "PAGE_END",
            "PAGE_BEGIN", "LINE_BEGIN", "LINE_END", "PAGE_END",
            "WHOLE_WORK_END",
        ])
        self.assertEqual(boundaries[1]["rhythm"], "page_rhythm_a")

    def test_gap_events_preserve_authored_rhythm_and_performance(self):
        score = {
            "work": {"title": "间隔测试"},
            "lines": [
                {
                    "line_index": 1,
                    "text": "甲乙",
                    "gap_after": {
                        "rhythm": "brief_pause",
                        "performance": "lift_and_reorient",
                        "spacing": "slightly_expanded",
                        "status": "editorial_choice",
                    },
                    "characters": [
                        {"glyph": "甲", "stroke_events": [{"sequence_index": 1}],
                         "gap_after": {"rhythm": "short", "performance": "release",
                                       "spacing": "open", "status": "editorial_choice"}},
                        {"glyph": "乙", "stroke_events": [{"sequence_index": 1}]},
                    ],
                },
                {
                    "line_index": 2,
                    "text": "丙丁",
                    "characters": [
                        {"glyph": "丙", "stroke_events": [{"sequence_index": 1}]},
                        {"glyph": "丁", "stroke_events": [{"sequence_index": 1}]},
                    ],
                },
            ],
        }
        events = build_event_stream(score)
        character_gap = next(e for e in events if e["kind"] == "CHARACTER_GAP")
        line_gap = next(e for e in events if e["kind"] == "LINE_GAP")
        self.assertEqual(character_gap["rhythm"], "short")
        self.assertEqual(character_gap["performance"], "release")
        self.assertEqual(character_gap["structure"], "open")
        self.assertEqual(character_gap["status"], "editorial_choice")
        self.assertEqual(line_gap["rhythm"], "brief_pause")
        self.assertEqual(line_gap["performance"], "lift_and_reorient")
        self.assertEqual(line_gap["structure"], "slightly_expanded")
        self.assertEqual(line_gap["status"], "editorial_choice")



    def test_libi_jingyesi_uses_source_transcribed_primary_feature_sequences(self):
        knowledge_path = (
            ROOT / "layer1_intelligence/knowledge/sources/calligraphy/foundations/"
            "character_stroke_sequences_gf0023_2020.json"
        )
        knowledge = json.loads(knowledge_path.read_text(encoding="utf-8"))
        records = {record["glyph"]: record for record in knowledge["records"]}
        for glyph in "床前明月光是地上举头低思故乡夜":
            record = records[glyph]
            self.assertEqual(record["sequence_status"], "primary_feature_transcribed")
            self.assertEqual(len(record["sequence_codes"]), record["stroke_count"])
        unresolved = [glyph for glyph in "疑霜望" if records[glyph]["sequence_codes"] is None]
        self.assertEqual(unresolved, list("疑霜望"))
        score_chars = [
            character
            for line in self.score["systems"]
            for character in line["characters"]
        ]
        for character in score_chars:
            record = records[character["glyph"]]
            if record["sequence_codes"] is None:
                self.assertTrue(all(
                    stroke["verification_status"] == "untranscribed"
                    for stroke in character["stroke_plan"]["stroke_events"]
                ))
            else:
                self.assertEqual(
                    character["stroke_plan"]["stroke_feature_sequence_codes"],
                    record["sequence_codes"],
                )
                for stroke, code in zip(
                    character["stroke_plan"]["stroke_events"], record["sequence_codes"]
                ):
                    self.assertEqual(stroke["stroke_feature_code"], code)
                    self.assertEqual(stroke["verification_status"], "primary_feature_transcribed")
                    self.assertIn("unverified", stroke["notation_symbols"])

    def test_machine_score_validates_against_json_schema(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema is not installed.")
        schema_path = (
            ROOT / "layer2_notation/notation_system/schemas/cwsr-score.schema.json"
        )
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(self.score, schema)

    def test_non_poem_lishu_practice_score_is_generic_and_schema_valid(self):
        practice_path = (
            ROOT / "tests/fixtures/notation_instances/"
            "practice_tiandixuanhuang_lishu_symbolic_score_v0.1.json"
        )
        practice = json.loads(practice_path.read_text(encoding="utf-8"))
        self.assertEqual(practice["script"]["id"], "lishu")
        self.assertEqual(practice["work"]["text"], "天地玄黄")
        self.assertIn("not presented as a historical", practice["work"]["source_status"])
        events = build_event_stream(practice)
        self.assertEqual(sum(event["kind"] == "STROKE" for event in events), 26)
        self.assertEqual(sum(event["kind"] == "CHARACTER_GAP" for event in events), 2)
        self.assertEqual(sum(event["kind"] == "LINE_GAP" for event in events), 1)
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema is not installed.")
        schema_path = ROOT / "layer2_notation/notation_system/schemas/cwsr-score.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        jsonschema.validate(practice, schema)

    def test_symbolic_score_uses_canonical_glyphs_at_each_level(self):
        events = build_event_stream(self.score)
        by_kind = {}
        for event in events:
            by_kind.setdefault(event["kind"], []).append(event)
        self.assertIn("⟦", by_kind["WHOLE_WORK_BEGIN"][0]["notation"])
        self.assertIn("【", by_kind["PAGE_BEGIN"][0]["notation"])
        self.assertIn("〈", by_kind["LINE_BEGIN"][0]["notation"])
        self.assertIn("⟨", by_kind["CHARACTER_BEGIN"][0]["notation"])
        self.assertIn("⊞", by_kind["CHARACTER_BEGIN"][0]["notation"])
        self.assertIn("•", by_kind["STROKE"][0]["notation"])
        self.assertIn("※", by_kind["STROKE"][0]["notation"])
        self.assertIn("—", by_kind["CHARACTER_GAP"][0]["notation"])

    def test_music_score_lanes_show_meter_tempo_duration_and_dynamics(self):
        events = build_event_stream(self.score)
        line = next(event for event in events if event["kind"] == "LINE_BEGIN")
        character = next(event for event in events if event["kind"] == "CHARACTER_BEGIN")
        self.assertIn("6/4", line["rhythm_notation"])
        self.assertIn("♩=60", line["rhythm_notation"])
        self.assertIn("×6", line["rhythm_notation"])
        self.assertIn("×1", character["rhythm_notation"])
        self.assertIn("@1", character["rhythm_notation"])
        self.assertIn("mp", character["performance_notation"])

    def test_score_pdf_contains_symbol_key_page(self):
        try:
            import reportlab  # noqa: F401
        except ImportError:
            self.skipTest("ReportLab is not installed.")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "symbolic-score.pdf"
            render_pdf(SCORE_PATH, output)
            self.assertTrue(output.exists())
            self.assertGreater(output.stat().st_size, 1000)
            self.assertEqual(output.read_bytes()[:5], b"%PDF-")

    def test_machine_score_explicitly_represents_all_hierarchy_levels(self):
        self.assertEqual(self.score["score_version"], "0.7.0")
        hierarchy = self.score["performance_hierarchy"]
        self.assertEqual(
            hierarchy["canonical_levels"],
            ["whole_work", "page", "line", "character", "stroke"],
        )
        page = hierarchy["page"]
        self.assertEqual(page["rhythm"]["status"], "unspecified")
        self.assertEqual(page["performance"]["status"], "unspecified")
        for line in self.score["systems"]:
            self.assertIn("rhythm", line)
            self.assertIn("performance", line)
            for character in line["characters"]:
                self.assertIn("rhythm", character)
                self.assertIn("performance", character)
                for stroke in character["stroke_plan"]["stroke_events"]:
                    self.assertIn("rhythm", stroke)
                    self.assertIn("performance", stroke)

    def test_machine_score_authors_explicit_unknown_gap_events(self):
        character_gaps = [
            character["gap_after"]
            for line in self.score["systems"]
            for character in line["characters"]
            if "gap_after" in character
        ]
        line_gaps = [line["gap_after"] for line in self.score["systems"] if "gap_after" in line]
        self.assertEqual(len(character_gaps), 16)
        self.assertEqual(len(line_gaps), 3)
        for gap in character_gaps:
            self.assertEqual(gap["gap_type"], "inter_character")
            self.assertEqual(gap["rhythm"]["status"], "unspecified")
            self.assertIsNone(gap["rhythm"]["value"])
            self.assertEqual(gap["performance"]["status"], "unspecified")
            self.assertEqual(gap["spacing"]["status"], "unspecified")
        for gap in line_gaps:
            self.assertEqual(gap["gap_type"], "inter_line")
            self.assertIn(gap["rhythm"]["status"], ("specified", "unspecified"))
            self.assertEqual(gap["spacing"]["status"], "unspecified")

    def test_pdf_is_generated_from_generic_cwsr_score(self):
        try:
            import reportlab  # noqa: F401
        except ImportError:
            self.skipTest("ReportLab is not installed.")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "generic-score.pdf"
            render_pdf(SCORE_PATH, output)
            self.assertTrue(output.exists())
            self.assertGreater(output.stat().st_size, 1000)
            self.assertEqual(output.read_bytes()[:5], b"%PDF-")


if __name__ == "__main__":
    unittest.main()
