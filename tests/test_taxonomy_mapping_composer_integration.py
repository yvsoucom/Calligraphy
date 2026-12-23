"""End-to-end regression tests for ranked reviewed knowledge in the generic composer."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    AuthoringRequest, compose_score,
)
from layer2_notation.notation_system.validation.taxonomy_loader import load_all_domain_taxonomies


def one_stroke_plan():
    concepts = load_all_domain_taxonomies()["WORK"]["concepts"]
    stroke_type = next(item["id"] for item in concepts if "stroke" in item.get("scope", []))
    return {
        "甲": {
            "plan_status": "complete",
            "authoring": {"origin": "human_authored", "author": "integration test"},
            "strokes": [{
                "stroke_id": "stroke-甲-1", "stroke_index": 1,
                "stroke_type_concept_id": stroke_type,
                "rhythm": {}, "performance": {},
            }],
        }
    }


class TaxonomyComposerIntegrationTests(unittest.TestCase):
    def test_composer_selects_and_applies_highest_ranked_accepted_finding(self):
        taxonomies = load_all_domain_taxonomies()
        work_concept = next(
            item for item in taxonomies["WORK"]["concepts"]
            if "whole_work" in item.get("scope", [])
            and item.get("status") not in {"REJECTED", "DEPRECATED", "RETIRED"}
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            record = {
                "knowledge_id": "integration-work-finding",
                "domain": "WORK",
                "scope": "whole_artwork",
                "coverage_level": "task_evidence",
                "coverage_complete": True,
                "applies_to": ["work-taxonomy-ranking-integration"],
                "review_status": "verified",
                "verification_status": "independently_verified",
                "claim": "The work-level composition is documented by the cited institutional source.",
                "source_ids": ["museum:catalogue"],
                "source_assessments": [{
                    "source_id": "museum:catalogue",
                    "category": "museum_library",
                    "trust_level": "high",
                    "authority_scope": "calligraphy work identity and composition",
                    "rationale": "Institutional catalogue directly addresses this work-level claim.",
                    "verification_basis": "Official collection record inspected.",
                    "independence_group": "museum-catalogue",
                    "verified_identity": True,
                    "registry_status": "verified",
                }],
                "taxonomy_annotation": {
                    "concept_id": work_concept["id"],
                    "value": "documented",
                },
            }
            (root / "accepted_work_high.json").write_text(
                json.dumps(record, ensure_ascii=False), encoding="utf-8"
            )
            lower_ranked = dict(record)
            lower_ranked.update({
                "knowledge_id": "integration-work-finding-low-rank",
                "claim": "A lower-ranked source offers a competing work-level interpretation.",
                "source_ids": ["general-site:article"],
                "source_assessments": [{
                    "source_id": "general-site:article",
                    "category": "general_website",
                    "trust_level": "low",
                    "authority_scope": "general calligraphy work composition",
                    "rationale": "General website with limited domain authority.",
                    "verification_basis": "Publisher identity not independently verified.",
                    "independence_group": "general-site",
                    "verified_identity": False,
                    "registry_status": "provisional",
                }],
                "taxonomy_annotation": {
                    "concept_id": work_concept["id"],
                    "value": "lower-ranked",
                },
            })
            (root / "accepted_work_low.json").write_text(
                json.dumps(lower_ranked, ensure_ascii=False), encoding="utf-8"
            )
            request = AuthoringRequest(
                text="甲",
                script_profile="kaishu",
                scenario="source_transcription",
                title="Taxonomy Ranking Integration",
                stroke_plans=one_stroke_plan(),
            )
            score, report = compose_score(request, knowledge_root=root)
            selection = report["accepted_finding_selection"]
            self.assertEqual(1, selection["selected_count"])
            self.assertEqual(["integration-work-finding"], selection["selected_finding_ids"])
            self.assertEqual("high", selection["selected_evidence_rankings"][0]["source_ranking"][0]["trust_level"])
            self.assertEqual(1, report["knowledge_findings_application"]["applied_count"])
            self.assertEqual(
                work_concept["id"],
                score["work"]["work_concept_annotations"][0]["concept_id"],
            )
            self.assertEqual("documented", score["work"]["work_concept_annotations"][0]["value"])
            self.assertEqual("1.2.1", score["schema_version"])


if __name__ == "__main__":
    unittest.main()
