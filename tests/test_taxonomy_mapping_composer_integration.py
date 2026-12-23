"""End-to-end regression tests for ranked reviewed knowledge in the generic composer."""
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
            (root / "accepted_work.json").write_text(
                json.dumps(record, ensure_ascii=False), encoding="utf-8"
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
            self.assertEqual(1, report["knowledge_findings_application"]["applied_count"])
            self.assertEqual(
                work_concept["id"],
                score["work"]["work_concept_annotations"][0]["concept_id"],
            )
            self.assertEqual([], report["semantic_validation"]["errors"])


if __name__ == "__main__":
    unittest.main()
