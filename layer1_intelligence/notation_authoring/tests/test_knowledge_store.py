"""Tests for Layer-1 local SQLite knowledge storage."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.knowledge.knowledge_store import (
    add_claim, add_claim_evidence, add_decomposition_candidate, add_decomposition_evidence,
    ingest_web_research_report, open_knowledge_database, review_claim, review_decomposition,
    upsert_character, upsert_source,
)


class KnowledgeStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"knowledge.sqlite3"
        self.db=open_knowledge_database(self.path)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def test_human_can_add_character_source_and_unreviewed_claim(self):
        upsert_character(self.db,glyph="明",script_profile="kaishu",language="zh-Hans")
        upsert_source(self.db,source_id="dict",title="Dictionary",url="https://example.org/dict")
        cid=add_claim(self.db,subject_type="character",subject_id="明",predicate="decomposition",claim_text="Candidate",created_by="human")
        self.assertEqual("明",self.db.execute("SELECT glyph FROM characters").fetchone()[0])
        self.assertEqual("unreviewed",self.db.execute("SELECT status FROM claims WHERE claim_id=?",(cid,)).fetchone()[0])

    def test_claim_approval_requires_supporting_evidence(self):
        cid=add_claim(self.db,subject_type="character",subject_id="明",predicate="form",claim_text="A claim")
        with self.assertRaisesRegex(ValueError,"supporting evidence"):
            review_claim(self.db,claim_id=cid,decision="approve",reviewer="human",rationale="Checked")

    def test_claim_can_be_approved_after_evidence_is_attached(self):
        upsert_source(self.db,source_id="dict",title="Dictionary",url="https://example.org/dict")
        cid=add_claim(self.db,subject_type="character",subject_id="明",predicate="form",claim_text="明 has a decomposition")
        add_claim_evidence(self.db,claim_id=cid,source_id="dict",relation="supports",evidence_text="Entry",locator="Entry 明")
        review_claim(self.db,claim_id=cid,decision="approve",reviewer="human",rationale="Exact entry checked")
        self.assertEqual("approved",self.db.execute("SELECT status FROM claims WHERE claim_id=?",(cid,)).fetchone()[0])

    def test_decomposition_requires_evidence_and_human_decision(self):
        upsert_source(self.db,source_id="dict",title="Dictionary",url="https://example.org/dict")
        did=add_decomposition_candidate(self.db,glyph="明",script_profile="kaishu",parts=[{"glyph":"日"},{"glyph":"月"}],source_ids=["dict"])
        with self.assertRaisesRegex(ValueError,"supporting source evidence"):
            review_decomposition(self.db,decomposition_id=did,decision="approve",reviewer="human",rationale="Review")
        add_decomposition_evidence(self.db,decomposition_id=did,source_id="dict",evidence_text="The entry decomposes 明",locator="Entry 明")
        review_decomposition(self.db,decomposition_id=did,decision="approve",reviewer="human",rationale="Exact glyph checked")
        self.assertEqual("approved",self.db.execute("SELECT status FROM character_decompositions WHERE decomposition_id=?",(did,)).fetchone()[0])

    def test_web_search_hits_are_stored_as_unreviewed_candidates(self):
        report={"discovery_status":"completed","search_request_count":1,"candidates":[{
          "candidate_id":"web-00001","task_id":"t1","target_task_ids":["t1"],"scope":"character","node_id":"U+660E","domain":"WORK",
          "source":{"title":"Entry 明","url":"https://example.org/ming","accessed_at":"2026-12-28T00:00:00+00:00"},
          "discovery":{"provider":"test","query":"明 parts","snippet":"Unreviewed snippet"},
          "rights":{"status":"unknown"}}],
          "inspected_sources":[{"source_url":"https://example.org/ming","text_excerpt":"Retrieved excerpt","text_sha256":"abc"}]}
        result=ingest_web_research_report(report,query_contexts={"t1":{"glyph":"明"}},database_path=self.path)
        self.assertEqual("stored",result["status"])
        row=self.db.execute("SELECT * FROM research_candidates").fetchone()
        self.assertEqual("discovered_unreviewed",row["review_status"])
        self.assertEqual("Unreviewed snippet",row["snippet"])
        self.assertEqual(1,self.db.execute("SELECT COUNT(*) FROM source_documents").fetchone()[0])

    def test_search_unavailable_is_persisted(self):
        result=ingest_web_research_report({"discovery_status":"search_unavailable","search_request_count":2,"candidates":[],"search_errors":[{"error":"No key"}]},database_path=self.path)
        self.assertEqual("stored",result["status"])
        row=self.db.execute("SELECT status,request_count FROM research_runs").fetchone()
        self.assertEqual(("search_unavailable",2),(row["status"],row["request_count"]))


if __name__=="__main__":
    unittest.main()
