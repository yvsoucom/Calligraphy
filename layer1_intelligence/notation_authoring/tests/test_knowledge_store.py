"""Tests for Layer-1 local SQLite knowledge storage."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.knowledge.knowledge_store import (
    add_claim, add_claim_evidence, add_decomposition_candidate, add_decomposition_evidence,
    ingest_web_research_report, initialize_database, open_knowledge_database, review_claim, review_decomposition,
    upsert_character, upsert_source, record_character_form_assessment, upsert_component,
    upsert_character_knowledge, get_character_knowledge,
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

    def test_character_knowledge_json_is_versioned_and_revisioned(self):
        upsert_character(self.db, glyph="明", script_profile="kaishu", language="zh-Hans")
        knowledge = {
            "identity": {"glyph": "明", "unicode": "U+660E"},
            "semantics": {"senses": [{"sense_id": "sense:明:1", "language": "zh", "gloss": "illustrative test gloss"}]},
            "readings": [],
            "structure": {"decompositions": []},
            "script_forms": {"kaishu": {"status": "candidate"}},
            "epistemic_status": {"overall": "candidate", "limitations": ["test fixture"]},
            "evidence_refs": [],
        }
        self.assertEqual(5, self.db.execute("SELECT MAX(version) FROM schema_migrations").fetchone()[0])
        upsert_character_knowledge(self.db, glyph="明", knowledge=knowledge,
                                   knowledge_schema_version="1.0.0",
                                   knowledge_status="candidate", actor="test")
        saved = get_character_knowledge(self.db, glyph="明")
        self.assertEqual("1.0.0", saved["knowledge_schema_version"])
        self.assertEqual("candidate", saved["knowledge_status"])
        self.assertEqual(knowledge, saved["knowledge"])
        self.assertEqual(1, self.db.execute(
            "SELECT COUNT(*) FROM knowledge_revisions WHERE entity_type='character_knowledge' AND entity_id='明'"
        ).fetchone()[0])

        reviewed = dict(knowledge)
        reviewed["epistemic_status"] = {"overall": "reviewed", "limitations": []}
        upsert_character_knowledge(self.db, glyph="明", knowledge=reviewed,
                                   knowledge_schema_version="1.0.0",
                                   knowledge_status="reviewed", actor="reviewer")
        self.assertEqual("reviewed", get_character_knowledge(self.db, glyph="明")["knowledge_status"])
        revisions = self.db.execute(
            "SELECT before_json,after_json FROM knowledge_revisions "
            "WHERE entity_type='character_knowledge' AND entity_id='明' ORDER BY revision_id"
        ).fetchall()
        self.assertEqual(2, len(revisions))
        self.assertIsNone(revisions[0]["before_json"])
        self.assertIsNotNone(revisions[1]["before_json"])
        self.assertEqual([], self.db.execute("PRAGMA foreign_key_check").fetchall())

    def test_character_knowledge_requires_existing_character_and_valid_status(self):
        with self.assertRaisesRegex(ValueError, "character must exist"):
            upsert_character_knowledge(self.db, glyph="明", knowledge={})
        upsert_character(self.db, glyph="明")
        with self.assertRaisesRegex(ValueError, "knowledge_status"):
            upsert_character_knowledge(self.db, glyph="明", knowledge={}, knowledge_status="approved")
        with self.assertRaisesRegex(ValueError, "JSON object"):
            upsert_character_knowledge(self.db, glyph="明", knowledge=[])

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

    def test_schema_v4_normalizes_decomposition_parts_and_taxonomy_foreign_keys(self):
        upsert_character(self.db, glyph="明", script_profile="kaishu")
        did = add_decomposition_candidate(self.db, glyph="明", script_profile="kaishu", parts=[
            {"node_type": "operator", "operator_glyph": "⿰", "children": [
                {"glyph": "日", "position": "left"}, {"glyph": "月", "position": "right"},
            ]},
        ])
        rows = self.db.execute("SELECT * FROM character_decomposition_parts WHERE decomposition_id=? ORDER BY part_id", (did,)).fetchall()
        self.assertEqual(["operator", "component", "component"], [r["node_type"] for r in rows])
        self.assertIsNone(rows[0]["parent_part_id"])
        self.assertEqual(rows[0]["part_id"], rows[1]["parent_part_id"])
        self.assertEqual(rows[0]["part_id"], rows[2]["parent_part_id"])
        self.assertEqual("cwsr.work.character.structure.ids_topological_operator", rows[0]["taxonomy_concept_id"])
        self.assertEqual("cwsr.work.character.component.unit", rows[1]["taxonomy_concept_id"])
        self.assertEqual([], self.db.execute("PRAGMA foreign_key_check").fetchall())
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO character_decomposition_parts(decomposition_id,sequence,node_type) VALUES(999999,1,'component')")

        other = add_decomposition_candidate(self.db, glyph="明", script_profile="xingshu",
            parts=[{"glyph": "日"}, {"glyph": "月"}])
        with self.assertRaisesRegex(sqlite3.IntegrityError, "same decomposition"):
            self.db.execute("""INSERT INTO character_decomposition_parts
                (decomposition_id,parent_part_id,sequence,node_type)
                VALUES(?,?,?,'component')""", (other, rows[0]["part_id"], 99))

    def test_character_form_assessment_references_layer2_taxonomy(self):
        upsert_source(self.db, source_id="dict", title="Dictionary", url="https://example.org/dict")
        record_character_form_assessment(self.db, glyph="木", character_form_type="independent",
            evidence_status="verified", rationale="Source-backed", source_ids=["dict"])
        row = self.db.execute("SELECT taxonomy_concept_id FROM character_form_assessments WHERE glyph='木'").fetchone()
        self.assertEqual("cwsr.work.character.structure.single_component", row[0])
        self.assertIsNotNone(self.db.execute("SELECT 1 FROM notation_concept_refs WHERE concept_id=?", (row[0],)).fetchone())

    def test_all_database_taxonomy_refs_resolve_to_layer2_manifest_files(self):
        root = Path(__file__).resolve().parents[3]
        refs = self.db.execute("SELECT concept_id,taxonomy_file FROM notation_concept_refs").fetchall()
        self.assertTrue(refs)
        cache = {}
        for ref in refs:
            taxonomy_path = root / ref["taxonomy_file"]
            self.assertTrue(taxonomy_path.is_file(), f"missing taxonomy file: {taxonomy_path}")
            if ref["taxonomy_file"] not in cache:
                cache[ref["taxonomy_file"]] = {
                    item["id"] for item in json.loads(taxonomy_path.read_text(encoding="utf-8"))["concepts"]
                }
            self.assertIn(ref["concept_id"], cache[ref["taxonomy_file"]],
                f"{ref['concept_id']} missing from {ref['taxonomy_file']}")

    def test_schema_v3_migration_preserves_records_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "legacy-v3.sqlite3"
            db = sqlite3.connect(path)
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            db.executescript("""
                CREATE TABLE schema_migrations(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL);
                INSERT INTO schema_migrations VALUES(1,'v1'),(2,'v2'),(3,'v3');
                CREATE TABLE sources(source_id TEXT PRIMARY KEY,title TEXT NOT NULL,url TEXT NOT NULL UNIQUE,
                    publisher TEXT,source_type TEXT NOT NULL DEFAULT 'unspecified',license TEXT,
                    rights_status TEXT NOT NULL DEFAULT 'unknown',rights_notes TEXT,
                    created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
                CREATE TABLE source_documents(document_id INTEGER PRIMARY KEY,source_id TEXT NOT NULL REFERENCES sources(source_id),
                    url TEXT NOT NULL,title TEXT,retrieved_at TEXT NOT NULL,content_sha256 TEXT,excerpt TEXT,locator TEXT,
                    metadata_json TEXT NOT NULL DEFAULT '{}',UNIQUE(source_id,url,retrieved_at));
                CREATE TABLE characters(glyph TEXT PRIMARY KEY CHECK(length(glyph)=1),codepoint TEXT NOT NULL,
                    script_profile TEXT,language TEXT,notes TEXT,created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
                CREATE TABLE components(component_id TEXT PRIMARY KEY,glyph TEXT NOT NULL UNIQUE CHECK(length(glyph)=1),
                    description TEXT,metadata_json TEXT NOT NULL DEFAULT '{}',created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
                CREATE TABLE character_form_assessments(assessment_id INTEGER PRIMARY KEY,
                    glyph TEXT NOT NULL REFERENCES characters(glyph),
                    character_form_type TEXT NOT NULL CHECK(character_form_type IN ('independent','compound')),
                    evidence_status TEXT NOT NULL CHECK(evidence_status IN ('provisional','verified')),
                    review_required INTEGER NOT NULL,rationale TEXT NOT NULL,source_ids_json TEXT NOT NULL DEFAULT '[]',
                    reviewer TEXT,created_at TEXT NOT NULL);
                CREATE TABLE character_decompositions(decomposition_id INTEGER PRIMARY KEY,
                    glyph TEXT NOT NULL REFERENCES characters(glyph),script_profile TEXT NOT NULL,
                    status TEXT NOT NULL,method TEXT NOT NULL,notes TEXT,parts_json TEXT NOT NULL,
                    source_ids_json TEXT NOT NULL DEFAULT '[]',created_by TEXT,created_at TEXT NOT NULL,
                    reviewed_by TEXT,reviewed_at TEXT,review_rationale TEXT);
                CREATE TABLE component_registry_entries(component_id TEXT PRIMARY KEY,glyph TEXT NOT NULL,
                    script_profile TEXT NOT NULL,label TEXT,role TEXT,registry_status TEXT NOT NULL,
                    source_id TEXT NOT NULL REFERENCES sources(source_id),
                    document_id INTEGER NOT NULL REFERENCES source_documents(document_id),
                    registry_version TEXT NOT NULL,metadata_json TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
                INSERT INTO sources VALUES('src','Source','https://example.org',NULL,'test',NULL,'unknown',NULL,'t0','t0');
                INSERT INTO source_documents(source_id,url,title,retrieved_at,metadata_json)
                    VALUES('src','https://example.org/doc','Doc','t0','{}');
                INSERT INTO characters VALUES('明','U+660E','kaishu','zh-Hans',NULL,'t0','t0');
                INSERT INTO components VALUES('old-wood','木','legacy component','{}','t0','t0');
                INSERT INTO character_form_assessments
                    (glyph,character_form_type,evidence_status,review_required,rationale,source_ids_json,created_at)
                    VALUES('明','compound','provisional',1,'legacy assessment','["src"]','t0');
                INSERT INTO character_decompositions
                    (glyph,script_profile,status,method,notes,parts_json,source_ids_json,created_at)
                    VALUES('明','kaishu','candidate','legacy-import',NULL,
                    '[{"glyph":"日","sequence":1},{"glyph":"月","sequence":2}]','["src"]','t0');
                INSERT INTO component_registry_entries
                    (component_id,glyph,script_profile,registry_status,source_id,document_id,
                     registry_version,metadata_json,created_at,updated_at)
                    VALUES('reg-wood','木','kaishu','candidate','src',1,'v1','{}','t0','t0');
            """)
            try:
                initialize_database(db)
                self.assertEqual(5, db.execute("SELECT MAX(version) FROM schema_migrations").fetchone()[0])
                self.assertEqual(1, db.execute("SELECT COUNT(*) FROM characters WHERE glyph='明'").fetchone()[0])
                self.assertEqual(1, db.execute("SELECT COUNT(*) FROM components WHERE component_id='old-wood'").fetchone()[0])
                self.assertEqual(1, db.execute("SELECT COUNT(*) FROM character_form_assessments WHERE glyph='明'").fetchone()[0])
                self.assertEqual(1, db.execute("SELECT COUNT(*) FROM character_decompositions").fetchone()[0])
                self.assertEqual(2, db.execute("SELECT COUNT(*) FROM character_decomposition_parts").fetchone()[0])
                registry = db.execute("SELECT component_entity_id,component_form_id FROM component_registry_entries WHERE component_id='reg-wood'").fetchone()
                self.assertTrue(registry["component_entity_id"])
                self.assertTrue(registry["component_form_id"])
                self.assertEqual([], db.execute("PRAGMA foreign_key_check").fetchall())
                self.assertEqual("ok", db.execute("PRAGMA integrity_check").fetchone()[0])
                initialize_database(db)
                self.assertEqual(2, db.execute("SELECT COUNT(*) FROM character_decomposition_parts").fetchone()[0])
                self.assertEqual(1, db.execute("SELECT COUNT(*) FROM component_entities WHERE component_entity_id='legacy:old-wood'").fetchone()[0])
            finally:
                db.close()

    def test_v4_migration_does_not_reclassify_later_legacy_compatibility_rows(self):
        upsert_component(self.db, component_id="late-legacy", glyph="木", metadata={"test": True})
        self.db.commit()
        before = self.db.execute("SELECT COUNT(*) FROM component_entities").fetchone()[0]
        second = open_knowledge_database(self.path)
        try:
            after = second.execute("SELECT COUNT(*) FROM component_entities").fetchone()[0]
            self.assertEqual(before, after)
        finally:
            second.close()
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
