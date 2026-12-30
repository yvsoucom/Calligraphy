"""Regression tests for generic recursive CWSR composition."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

from pathlib import Path
import unicodedata
import unittest

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    AuthoringRequest,
    compose_score,
)

ROOT = Path(__file__).resolve().parents[1]
EMPTY_KNOWLEDGE = Path("/__recursive_composer_empty_knowledge__")

def synthetic_stroke_plans(text: str) -> dict[str, dict]:
    from layer2_notation.notation_system.validation.taxonomy_loader import load_all_domain_taxonomies
    concepts = load_all_domain_taxonomies()["WORK"]["concepts"]
    stroke_type = next(item["id"] for item in concepts if "stroke" in item.get("scope", []))
    return {
        glyph: {
            "plan_status": "complete",
            "authoring": {"origin": "human_authored", "author": "synthetic test fixture"},
            "strokes": [{
                "stroke_id": "template-stroke", "stroke_index": 1,
                "stroke_type_concept_id": stroke_type, "rhythm": {}, "performance": {},
            }],
        }
        for glyph in dict.fromkeys(
            ch for ch in text
            if not ch.isspace() and not unicodedata.category(ch).startswith("P")
        )
    }



class RecursiveGeneralComposerTests(unittest.TestCase):
    def test_composes_multiple_pages_depth_first_and_preserves_source_text(self):
        source = "甲，乙！\n\n丙？"
        request = AuthoringRequest(
            text=source,
            script_profile="kaishu",
            scenario="quiet_studio",
            title="Recursive Arbitrary Text",
            composition={"page_line_counts": [2, 1]},
            stroke_plans=synthetic_stroke_plans(source),
        )
        score, report = compose_score(request, knowledge_root=EMPTY_KNOWLEDGE)

        self.assertEqual(source, score["work"]["text"])
        pages = score["work"]["pages"]
        self.assertEqual(["page-1", "page-2"], [page["page_id"] for page in pages])
        self.assertEqual([2, 1], [len(page["lines"]) for page in pages])
        self.assertEqual(["甲，乙！", "", "丙？"], [
            line["text"] for page in pages for line in page["lines"]
        ])
        first_line = pages[0]["lines"][0]
        text_units = first_line["information"]["attributes"]["cwsr_text_units"]
        self.assertEqual(
            [("甲", "character"), ("，", "punctuation"),
             ("乙", "character"), ("！", "punctuation")],
            [(unit["text"], unit["unit_type"]) for unit in text_units],
        )
        self.assertEqual(
            ["line-1-char-1", None, "line-1-char-2", None],
            [unit.get("character_id") for unit in text_units],
        )
        self.assertEqual(["甲", "乙"], [item["glyph"] for item in first_line["characters"]])
        self.assertEqual(
            ["line-1", "line-2", "line-3"],
            [line["line_id"] for page in pages for line in page["lines"]],
        )

        events = report["recursive_composition"]["node_events"]
        entered = [event for event in events if event["event"] == "enter" and event["node_type"] != "stroke"]
        self.assertEqual(
            ["whole_work", "page", "line", "character", "character",
             "line", "page", "line", "character"],
            [event["node_type"] for event in entered],
        )
        self.assertEqual(
            ["work-recursive-arbitrary-text", "page-1", "line-1",
             "line-1-char-1", "line-1-char-2", "line-2", "page-2", "line-3",
             "line-3-char-1"],
            [event["node_id"] for event in entered],
        )
        self.assertGreater(report["recursive_composition"]["node_count"], 8)
        self.assertEqual([2, 1], report["recursive_composition"]["page_line_counts"])
        self.assertTrue(report["recursive_composition"]["stroke_nodes_included"])
        self.assertIn("stroke", report["recursive_composition"]["canonical_hierarchy"])

        # The page returns only after all of its descendants; then the next page begins.
        page1_return = next(
            i for i, event in enumerate(events)
            if event["event"] == "return" and event["node_id"] == "page-1"
        )
        page2_enter = next(
            i for i, event in enumerate(events)
            if event["event"] == "enter" and event["node_id"] == "page-2"
        )
        self.assertLess(page1_return, page2_enter)

    def test_composer_authors_component_candidates_and_compound_groups(self):
        import json
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source_dir = root / "sources" / "calligraphy" / "foundations"
            source_dir.mkdir(parents=True)
            (source_dir / "character_decomposition_cjk_decomp_mit_2026.json").write_text(
                json.dumps({
                    "$comment": "Copyright (c) 2025-2026 Lican Huang. SPDX-License-Identifier: MIT.",
                    "record_id": "test-decomposition",
                    "source": {
                        "repository": "https://example.org/decomposition",
                        "original_compiler": "test source",
                        "source_revision": "abc123",
                        "license": "MIT",
                    },
                    "records": [{
                        "glyph": "甲",
                        "operator": "a",
                        "components": [{"glyph": "日"}, {"glyph": "月"}],
                        "source_line": "甲:a(日,月)",
                        "epistemic_status": "SOURCED_CANDIDATE",
                        "review_required": True,
                    }],
                }, ensure_ascii=False),
                encoding="utf-8",
            )
            plans = synthetic_stroke_plans("甲乙")
            for glyph in ("甲", "乙"):
                plans[glyph]["strokes"][0]["stroke_type_concept_id"] = (
                    "cwsr.work.stroke.family.compound"
                )
            plans["甲"]["strokes"][0]["component_stroke_ids"] = [
                "甲-segment-1", "甲-segment-2"
            ]
            score, report = compose_score(
                AuthoringRequest(text="甲乙", stroke_plans=plans),
                knowledge_root=root,
            )

        chars = score["work"]["pages"][0]["lines"][0]["characters"]
        component = chars[0]["information"]["attributes"]["character_component_structure"]
        self.assertEqual(component["status"], "SOURCE_DECOMPOSITION_CANDIDATE")
        self.assertTrue(component["review_required"])
        self.assertEqual([x["glyph"] for x in component["components"]], ["日", "月"])
        self.assertEqual(component["source_revision"], "abc123")
        self.assertTrue(any(
            item.get("provenance_id") == "prov-character-decomposition-cjk-decomp-mit-2026"
            for item in score["provenance"]
        ))

        compound = chars[0]["stroke_plan"]["strokes"][0]["compound_stroke_structure"]
        self.assertEqual(compound["status"], "CONSTITUENT_SEQUENCE_AUTHORED")
        self.assertEqual(
            compound["constituent_stroke_ids"],
            ["甲-segment-1", "甲-segment-2"],
        )
        self.assertTrue(compound["review_required"])

        unresolved = chars[1]["stroke_plan"]["strokes"][0]["compound_stroke_structure"]
        self.assertEqual(unresolved["status"], "UNRESOLVED_CONSTITUENT_SEQUENCE")
        self.assertEqual(unresolved["constituent_stroke_ids"], [])
        self.assertEqual(report["character_component_structure"]["candidate_occurrences"], 1)
        self.assertEqual(
            report["compound_stroke_structure"]["compound_stroke_records_without_constituent_sequence"],
            1,
        )

    def test_punctuation_cannot_receive_character_stroke_plans(self):
        request = AuthoringRequest(
            text="甲，乙",
            script_profile="kaishu",
            scenario="quiet_studio",
            stroke_plans={
                **synthetic_stroke_plans("甲乙"),
                "，": synthetic_stroke_plans("甲")["甲"],
            },
        )
        with self.assertRaisesRegex(ValueError, "punctuation is a typed text unit"):
            compose_score(request, knowledge_root=EMPTY_KNOWLEDGE)

    def test_unsupported_symbol_is_rejected_instead_of_silently_skipped(self):
        request = AuthoringRequest(
            text="甲🙂",
            script_profile="kaishu",
            scenario="quiet_studio",
            stroke_plans=synthetic_stroke_plans("甲"),
        )
        with self.assertRaisesRegex(ValueError, "Unsupported non-character symbol"):
            compose_score(request, knowledge_root=EMPTY_KNOWLEDGE)

    def test_page_partition_must_cover_every_source_line_exactly(self):
        request = AuthoringRequest(
            text="one\ntwo\nthree",
            script_profile="kaishu",
            scenario="quiet_studio",
            composition={"page_line_counts": [1, 1]},
        )
        with self.assertRaisesRegex(ValueError, "must sum to the number of source lines"):
            compose_score(request, knowledge_root=EMPTY_KNOWLEDGE)

    def test_page_partition_rejects_zero_or_non_integer_counts(self):
        for counts in ([2, 0], [1, True], [], "1,2"):
            request = AuthoringRequest(
                text="one\ntwo",
                script_profile="kaishu",
                scenario="quiet_studio",
                composition={"page_line_counts": counts},
            )
            with self.subTest(counts=counts):
                with self.assertRaisesRegex(ValueError, "positive integers"):
                    compose_score(request, knowledge_root=EMPTY_KNOWLEDGE)

    def test_character_stroke_branches_are_traced_only_when_present(self):
        request = AuthoringRequest(
            text="明",
            script_profile="kaishu",
            scenario="quiet_studio",
            stroke_plans=synthetic_stroke_plans("明"),
        )
        score, report = compose_score(request, knowledge_root=ROOT / "layer1_intelligence" / "knowledge")
        events = report["recursive_composition"]["node_events"]
        strokes = [
            event for event in events
            if event["node_type"] == "stroke" and event["event"] == "enter"
        ]
        self.assertEqual(
            len(score["work"]["pages"][0]["lines"][0]["characters"][0]["stroke_plan"]["strokes"]),
            len(strokes),
        )
        self.assertTrue(report["recursive_composition"]["stroke_nodes_included"])
        self.assertTrue(all(event["parent_id"] == "line-1-char-1" for event in strokes))


if __name__ == "__main__":
    unittest.main()
