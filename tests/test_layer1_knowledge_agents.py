# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.dialogue.store import DialogueStore
from layer1_intelligence.knowledge.extractor import KnowledgeExtractor
from layer1_intelligence.knowledge.retriever import EvidenceRetriever


class Layer1KnowledgeAgentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = DialogueStore(Path(self.tmp.name) / "knowledge.sqlite3")
        self.records = self.store.record_exchange(
            "A notation system is independent of its interpreter. "
            "The agent should preserve source provenance when extracting knowledge.",
            "A notation schema describes symbols and rules. "
            "Verified knowledge requires explicit review.",
            topics=["notation", "provenance"],
        )

    def test_extraction_preserves_source_and_unverified_status(self):
        extractor = KnowledgeExtractor(self.store, min_chars=30)
        candidates = extractor.extract_candidates(self.records)
        self.assertGreaterEqual(len(candidates), 2)
        for candidate in candidates:
            self.assertEqual(candidate["provenance"], "ai_inference")
            self.assertEqual(candidate["validation_status"], "unreviewed")
            self.assertEqual(len(candidate["source_record_ids"]), 1)

    def test_persistence_is_idempotent(self):
        extractor = KnowledgeExtractor(self.store, min_chars=30)
        candidates = extractor.extract_candidates(self.records)
        first = extractor.persist_candidates(candidates)
        second = extractor.persist_candidates(candidates)
        self.assertEqual(len(first), len(candidates))
        self.assertEqual(second, [])
        # Search each candidate by its own complete content. A shared query such as
        # "notation" is not expected to match candidates that do not contain it.
        found_ids = {
            item["knowledge_id"]
            for candidate in candidates
            for item in self.store.search_knowledge(candidate["content"])
        }
        self.assertEqual(found_ids, {candidate["knowledge_id"] for candidate in candidates})

    def test_retriever_returns_traceable_evidence(self):
        extractor = KnowledgeExtractor(self.store, min_chars=30)
        candidates = extractor.extract_candidates(self.records)
        extractor.persist_candidates(candidates)
        result = EvidenceRetriever(self.store).explain("notation interpreter", limit=5)
        self.assertTrue(result["evidence"])
        self.assertIn("not a newly verified conclusion", result["answer"])
        self.assertTrue(all(e["source_record_ids"] for e in result["evidence"]))

    def test_verified_only_excludes_unreviewed_knowledge(self):
        extractor = KnowledgeExtractor(self.store, min_chars=30)
        extractor.persist_candidates(extractor.extract_candidates(self.records))
        results = EvidenceRetriever(self.store).retrieve(
            "notation interpreter", verified_only=True, include_dialogue=False
        )
        self.assertEqual(results, [])


if __name__ == "__main__":
    unittest.main()
