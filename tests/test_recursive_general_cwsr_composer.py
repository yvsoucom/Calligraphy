"""Regression tests for generic recursive CWSR composition."""
from __future__ import annotations

from pathlib import Path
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
        for glyph in dict.fromkeys(ch for ch in text if not ch.isspace())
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
        self.assertEqual(
            ["line-1", "line-2", "line-3"],
            [line["line_id"] for page in pages for line in page["lines"]],
        )

        events = report["recursive_composition"]["node_events"]
        entered = [event for event in events if event["event"] == "enter" and event["node_type"] != "stroke"]
        self.assertEqual(
            ["whole_work", "page", "line", "character", "character",
             "character", "character", "line", "page", "line", "character",
             "character"],
            [event["node_type"] for event in entered],
        )
        self.assertEqual(
            ["work-recursive-arbitrary-text", "page-1", "line-1",
             "line-1-char-1", "line-1-char-2", "line-1-char-3",
             "line-1-char-4", "line-2", "page-2", "line-3",
             "line-3-char-1", "line-3-char-2"],
            [event["node_id"] for event in entered],
        )
        self.assertGreater(report["recursive_composition"]["node_count"], 12)
        self.assertEqual([2, 1], report["recursive_composition"]["page_line_counts"])
        self.assertTrue(report["recursive_composition"]["optional_strokes_included"])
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
        self.assertTrue(report["recursive_composition"]["optional_strokes_included"])
        self.assertTrue(all(event["parent_id"] == "line-1-char-1" for event in strokes))


if __name__ == "__main__":
    unittest.main()
