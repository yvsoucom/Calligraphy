"""Tests for local-first CWSR knowledge-gap detection and web discovery."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
import unittest

from layer1_intelligence.knowledge.knowledge_discovery import (
    assess_local_knowledge_coverage,
    assess_source_reliability,
    attach_source_assessment,
    attach_reviewed_claim,
    build_web_search_queries,
    classify_unresolved_gap,
    collect_web_candidates,
    execute_web_discovery,
    load_reviewed_knowledge,
)


class TestKnowledgeDiscovery(unittest.TestCase):
    def setUp(self):
        self.plan = {
            "tasks": [{
                "task_id": "analyze-character-c1", "scope": "character",
                "node_id": "c1", "required_domains": ["WORK", "RHYTHM", "PERFORMANCE"],
                "source_candidates": [{"source_ref": "unreviewed.json"}],
            }]
        }

    def test_unreviewed_candidates_do_not_count_as_local_coverage(self):
        result = assess_local_knowledge_coverage(self.plan, [{
            "domain": "WORK", "scope": "character",
            "review_status": "discovered_unreviewed", "knowledge_id": "lead-1",
        }])
        self.assertEqual(0, result["covered_count"])
        self.assertEqual(3, result["gap_count"])

    def test_matching_reviewed_record_covers_only_its_domain(self):
        result = assess_local_knowledge_coverage(self.plan, [{
            "domain": "WORK", "scope": "character",
            "review_status": "verified", "knowledge_id": "work-1",
            "applies_to": ["c1"],
        }])
        self.assertEqual(1, result["covered_count"])
        self.assertEqual({"RHYTHM", "PERFORMANCE"}, {g["domain"] for g in result["gaps"]})

    def test_framework_only_knowledge_is_context_not_task_coverage(self):
        result = assess_local_knowledge_coverage(self.plan, [{
            "domain": "PERFORMANCE", "scope": "cross_scope",
            "coverage_level": "framework_only",
            "review_status": "reviewed", "knowledge_id": "brush-principles",
        }])
        self.assertEqual(0, result["covered_count"])
        performance_gap = next(g for g in result["gaps"] if g["domain"] == "PERFORMANCE")
        self.assertEqual(["brush-principles"], performance_gap["local_context_only_ids"])


    def test_partial_task_evidence_does_not_close_domain_gap(self):
        result = assess_local_knowledge_coverage(self.plan, [{
            "domain": "WORK", "scope": "character",
            "coverage_level": "task_evidence", "coverage_complete": False,
            "review_status": "reviewed", "knowledge_id": "partial-work-fact",
        }])
        self.assertEqual(0, result["covered_count"])
        work_gap = next(g for g in result["gaps"] if g["domain"] == "WORK")
        self.assertEqual(["partial-work-fact"], work_gap["local_partial_evidence_ids"])


    def test_queries_are_domain_specific(self):
        gaps = [{"task_id": "t1", "scope": "character", "node_id": "c1", "domain": "PERFORMANCE"}]
        queries = build_web_search_queries(gaps, title="静夜思", script_profile="kaishu")
        self.assertEqual(1, len(queries))
        self.assertIn("historical evidence", queries[0]["query"])
        self.assertEqual("t1", queries[0]["task_id"])

    def test_search_hits_are_unreviewed_and_rights_unknown_by_default(self):
        requests = [{"task_id": "t1", "scope": "line", "node_id": "l1",
                     "domain": "RHYTHM", "query": "calligraphy rhythm"}]
        result = collect_web_candidates(requests, lambda q: [{
            "title": "Example source", "url": "https://example.org/item",
            "snippet": "Search snippet only",
        }], accessed_at="2026-12-23T00:00:00Z")
        candidate = result["candidates"][0]
        self.assertEqual("discovered_unreviewed", candidate["review_status"])
        self.assertEqual("unknown", candidate["rights"]["status"])
        self.assertFalse(candidate["rights"]["download_reuse_allowed"])
        self.assertEqual([], candidate["evidence_claims"])

    def test_invalid_urls_are_discarded_and_provider_errors_recorded(self):
        requests = [
            {"task_id": "t1", "query": "invalid", "scope": "line", "node_id": "l1", "domain": "WORK"},
            {"task_id": "t2", "query": "error", "scope": "line", "node_id": "l2", "domain": "WORK"},
        ]
        def provider(query):
            if query == "error":
                raise RuntimeError("offline")
            return [{"title": "bad", "url": "javascript:alert(1)"}]
        result = collect_web_candidates(requests, provider)
        self.assertEqual(0, result["candidate_count"])
        self.assertEqual(1, len(result["errors"]))

    def test_source_reliability_assessment_is_scoped_and_never_promotes_claims(self):
        source = {"url": "https://example.org/standard", "title": "Example standard"}
        assessment = assess_source_reliability(
            source,
            dimension_scores={
                "institutional_authority": 5,
                "claim_specificity": 4,
                "method_transparency": 5,
                "editorial_review": 4,
                "independence_and_stability": 5,
            },
            rationale="Official standard with a direct entry and stable publication.",
            reviewer="test reviewer",
            purpose="Modern standardized stroke order",
            assessed_at="2026-12-28T00:00:00Z",
        )
        self.assertEqual(4.6, assessment["overall_score"])
        self.assertEqual("none", assessment["promotion_effect"])
        self.assertIn("not the truth", assessment["limitation"])

    def test_attaching_source_rating_does_not_promote_search_candidate(self):
        candidate = {
            "candidate_id": "web-1",
            "source": {"url": "https://example.org/source"},
            "review_status": "discovered_unreviewed",
            "verification_status": "unverified",
            "promotion_blocked_until_review": True,
        }
        assessment = assess_source_reliability(
            candidate["source"],
            dimension_scores={
                "institutional_authority": 5, "claim_specificity": 5,
                "method_transparency": 4, "editorial_review": 5,
                "independence_and_stability": 4,
            },
            rationale="Official source directly covers the target standard.",
            reviewer="test reviewer", purpose="standard character stroke order",
        )
        updated = attach_source_assessment(candidate, assessment)
        self.assertEqual("discovered_unreviewed", updated["review_status"])
        self.assertEqual("unverified", updated["verification_status"])
        self.assertTrue(updated["promotion_blocked_until_review"])
        self.assertEqual(4.6, updated["source"]["reliability_assessment"]["overall_score"])

    def test_source_reliability_requires_all_dimensions_and_valid_scores(self):
        with self.assertRaises(ValueError):
            assess_source_reliability(
                {"url": "https://example.org"},
                dimension_scores={"institutional_authority": 5},
                rationale="x", reviewer="y", purpose="z",
            )
        scores = {
            "institutional_authority": 5, "claim_specificity": 5,
            "method_transparency": 5, "editorial_review": 5,
            "independence_and_stability": 6,
        }
        with self.assertRaises(ValueError):
            assess_source_reliability(
                {"url": "https://example.org"}, dimension_scores=scores,
                rationale="x", reviewer="y", purpose="z",
            )

    def test_verified_claim_requires_corroboration_and_rights_clearance(self):
        candidate = {"candidate_id": "web-1", "rights": {"status": "unknown"}}
        with self.assertRaises(ValueError):
            attach_reviewed_claim(candidate, claim="x", evidence_text="y",
                                  locator="p. 2", reviewer="reviewer",
                                  review_status="verified")
        with self.assertRaises(ValueError):
            attach_reviewed_claim(candidate, claim="x", evidence_text="y",
                                  locator="p. 2", reviewer="reviewer",
                                  review_status="verified", rights_status="blocked",
                                  corroborating_sources=["https://example.org/other"])

    def test_reviewed_claim_keeps_provenance_and_does_not_auto_verify(self):
        candidate = {"candidate_id": "web-1", "rights": {"status": "unknown"}}
        record = attach_reviewed_claim(candidate, claim="visible structure",
                                       evidence_text="The source describes structure.",
                                       locator="section 3", reviewer="human",
                                       corroborating_sources=["https://example.org/second"])
        self.assertEqual("reviewed", record["review_status"])
        self.assertEqual("unverified", record["verification_status"])
        self.assertTrue(record["promotion_blocked_until_review"])

    def test_unresolved_gap_states_preserve_unknown_or_conflict(self):
        gap = {"task_id": "t1"}
        self.assertEqual("unknown_after_search", classify_unresolved_gap(gap)["gap_status"])
        self.assertEqual("conflicting", classify_unresolved_gap(
            gap, reason="conflicting_sources")["gap_status"])
        self.assertEqual("blocked_by_rights", classify_unresolved_gap(
            gap, reason="rights_restricted")["gap_status"])


    def test_same_scope_domain_queries_are_grouped_without_losing_task_targets(self):
        gaps = [
            {"task_id": "t1", "scope": "character", "node_id": "c1", "domain": "WORK", "scope_content": "永"},
            {"task_id": "t2", "scope": "character", "node_id": "c2", "domain": "WORK", "scope_content": "年"},
        ]
        queries = build_web_search_queries(gaps, title="静夜思", script_profile="kaishu")
        self.assertEqual(1, len(queries))
        self.assertEqual(["t1", "t2"], queries[0]["target_task_ids"])
        self.assertIn("永", queries[0]["query"])
        self.assertIn("年", queries[0]["query"])

    def test_execute_web_discovery_reuses_provider_and_reader_contracts(self):
        from layer1_intelligence.notation_system_develop.research_models import SourceRecord

        class Provider:
            def search(self, query):
                return [SourceRecord(title="Museum record", uri="https://museum.example/item",
                                     publisher="Museum", evidence_scope="Catalogue entry")]

        class Reader:
            def read(self, source):
                return "Public catalogue text describing a calligraphy work."

        requests = [{"task_id": "t1", "target_task_ids": ["t1"], "scope": "work",
                     "node_id": "work-1", "domain": "WORK", "query": "calligraphy catalogue"}]
        result = execute_web_discovery(requests, provider=Provider(), reader=Reader(), read_limit=1)
        self.assertEqual(1, result["candidate_count"])
        self.assertEqual(1, result["inspected_source_count"])
        self.assertEqual("retrieved_unreviewed", result["inspected_sources"][0]["retrieval_status"])
        self.assertEqual("discovered_unreviewed", result["candidates"][0]["review_status"])
        self.assertIn("not an accepted factual claim", result["inspected_sources"][0]["warning"])


    def test_curated_duobao_evidence_loads_with_scope_and_epistemic_limits(self):
        from pathlib import Path
        root = Path(__file__).resolve().parents[1] / (
            "layer1_intelligence/knowledge/sources/calligraphy/external_research"
        )
        records = load_reviewed_knowledge(root)
        work_record = next(r for r in records if r["knowledge_id"] == "ext-work-duobao-smithsonian-f1976-26")
        self.assertEqual("whole_artwork", work_record["scope"])
        self.assertEqual(["work-duobao-pagoda-stele"], work_record["applies_to"])
        framework = next(r for r in records if r["knowledge_id"] == "ext-rhythm-calligraphy-flow-and-tempo-met")
        self.assertEqual("framework_only", framework["coverage_level"])
        self.assertIn("not measured durations", framework["limitations"])


if __name__ == "__main__":
    unittest.main()
