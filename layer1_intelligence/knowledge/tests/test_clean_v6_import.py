from __future__ import annotations

import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from layer1_intelligence.knowledge.knowledge_store_clean_v6 import (
    initialize_clean_database, connect_clean_database, inspect_clean_database,
    review_source, review_document,
)
from layer1_intelligence.knowledge.knowledge_package_import import (
    import_package, preview_package,
)

ROOT = Path(__file__).resolve().parents[3]
PACKAGE_DIR = Path(__file__).resolve().parents[1] / "import_packages"
PACKAGE_FILES = (
    "gf0011_gf0012_scope_metadata_v1.json",
    "gf0013_independent_and_component_registries_v1.json",
    "gf0014_component_inventory_514_candidates_v1.json",
    "gf0014_structural_knowledge_v1.json",
)


def sample_package(batch_id: str = "test-batch") -> dict:
    return {
        "schema_version": "1.0.0",
        "batch_id": batch_id,
        "imported_by": "unit test",
        "sources": [{
            "source_id": "test-source",
            "title": "Test source",
            "url": "https://example.org/test",
            "publisher": "Test publisher",
            "source_type": "test",
            "license": None,
            "rights_status": "unknown",
            "trust_assessment": {
                "status": "trusted",
                "basis": "Must be retained but not applied.",
                "assessed_by": "test",
                "assessed_at": "2026-12-29T00:00:00Z",
                "scope": {"test": True},
            },
        }],
        "documents": [{
            "document_key": "test-document",
            "source_id": "test-source",
            "url": "https://example.org/test.pdf",
            "title": "Test PDF",
            "retrieved_at": "2026-12-29T00:00:00Z",
            "content_sha256": None,
            "excerpt": "test excerpt",
            "locator": "page 1",
            "metadata": {},
        }],
        "characters": [{
            "glyph": "木", "script_profile": "standardized_simplified",
            "language": "zh-Hans", "notes": "source-specific note",
            "document_key": "test-document",
        }, {
            "glyph": "林", "script_profile": "standardized_simplified",
            "language": "zh-Hans", "notes": "another source-specific note",
            "document_key": "test-document",
        }],
        "character_forms": [{
            "glyph": "木", "character_form_type": "independent",
            "evidence_status": "verified", "reviewer": "human reviewer",
            "rationale": "explicit reviewed positive list membership",
            "source_ids": ["test-source"],
        }],
        "component_registry_entries": [{
            "component_id": "TEST.COMP.MU", "glyph": "木",
            "script_profile": "kaishu", "label": "木", "role": "test",
            "registry_status": "candidate", "source_id": "test-source",
            "document_key": "test-document", "registry_version": "1",
            "metadata": {},
        }],
        "claims": [{
            "record_id": "test-claim-1", "subject_type": "character",
            "subject_id": "木", "predicate": "WORK:test",
            "claim_text": "A test claim.", "created_by": "unit test",
            "evidence": [{
                "document_key": "test-document", "relation": "supports",
                "evidence_text": "A test excerpt.", "locator": "page 1",
            }],
        }],
        "decompositions": [{
            "record_id": "test-decomp-1", "glyph": "林",
            "script_profile": "standardized_simplified",
            "method": "test_candidate_unverified",
            "notes": "Test-only candidate.",
            "parts": [{"glyph": "木"}, {"glyph": "木"}],
            "source_id": "test-source", "document_key": "test-document",
            "evidence_text": "林——木 + 木", "locator": "page 1",
        }],
    }


class CleanV6SchemaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp.name) / "clean.sqlite3"
        initialize_clean_database(self.db_path)

    def tearDown(self):
        self.temp.cleanup()

    def test_standalone_v6_has_no_historical_migration_replay(self):
        report = inspect_clean_database(self.db_path)
        self.assertEqual(report["schema_versions"], [6])
        self.assertEqual(report["table_count"], 24)
        self.assertIn("import_batches", report["tables"])
        self.assertNotIn("trusted_import_batches", report["tables"])
        self.assertNotIn("trusted_import_records", report["tables"])

    def test_initializer_refuses_to_overwrite(self):
        with self.assertRaises(FileExistsError):
            initialize_clean_database(self.db_path)

    def test_candidate_first_import_and_review_provenance(self):
        package = sample_package()
        preview = preview_package(package)
        self.assertEqual(preview["source_lifecycle"], "candidate")
        self.assertEqual(preview["automatic_source_assessments"], 0)

        result = import_package(package, database_path=self.db_path)
        self.assertEqual(result["status"], "imported")
        db = connect_clean_database(self.db_path)
        try:
            self.assertEqual(db.execute(
                "SELECT review_status FROM sources WHERE source_id='test-source'"
            ).fetchone()[0], "candidate")
            self.assertEqual(db.execute(
                "SELECT review_status FROM source_documents"
            ).fetchone()[0], "candidate")
            self.assertEqual(db.execute("SELECT COUNT(*) FROM source_assessments").fetchone()[0], 0)
            self.assertEqual(db.execute(
                "SELECT status FROM claims"
            ).fetchone()[0], "unreviewed")
            self.assertEqual(db.execute(
                "SELECT status FROM character_decompositions"
            ).fetchone()[0], "candidate")
            self.assertEqual(db.execute(
                "SELECT identity_status FROM component_entities"
            ).fetchone()[0], "candidate")
            self.assertEqual(db.execute(
                "SELECT form_status FROM component_forms"
            ).fetchone()[0], "candidate")
            form = db.execute(
                "SELECT evidence_status,reviewer FROM character_form_assessments"
            ).fetchone()
            self.assertEqual(tuple(form), ("verified", "human reviewer"))
            source_metadata = json.loads(db.execute(
                "SELECT metadata_json FROM sources WHERE source_id='test-source'"
            ).fetchone()[0])
            self.assertEqual(
                source_metadata["trust_assessment_disposition"],
                "retained_as_unreviewed_source_metadata_not_applied",
            )
        finally:
            db.close()

    def test_source_and_document_reviews_are_separate_human_decisions(self):
        import_package(sample_package(), database_path=self.db_path)
        db = connect_clean_database(self.db_path)
        try:
            document_id = db.execute(
                "SELECT document_id FROM source_documents"
            ).fetchone()[0]
            review_source(
                db, source_id="test-source", decision="approve",
                reviewer="human reviewer", rationale="Source scope checked.",
            )
            review_document(
                db, document_id=document_id, decision="reject",
                reviewer="human reviewer", rationale="This particular copy is incomplete.",
            )
            db.commit()
            self.assertEqual(db.execute(
                "SELECT review_status FROM sources"
            ).fetchone()[0], "approved")
            self.assertEqual(db.execute(
                "SELECT review_status FROM source_documents"
            ).fetchone()[0], "rejected")
            self.assertEqual(db.execute(
                "SELECT COUNT(*) FROM source_assessments"
            ).fetchone()[0], 0)
            self.assertEqual(db.execute(
                "SELECT COUNT(*) FROM knowledge_revisions WHERE operation='human_review'"
            ).fetchone()[0], 2)
        finally:
            db.close()

    def test_idempotent_package_reimport(self):
        package = sample_package()
        first = import_package(package, database_path=self.db_path)
        second = import_package(package, database_path=self.db_path)
        self.assertEqual(first["status"], "imported")
        self.assertEqual(second["status"], "already_imported")

    def test_changed_claim_payload_conflicts_across_batches(self):
        first = sample_package("first-batch")
        import_package(first, database_path=self.db_path)
        changed = sample_package("second-batch")
        changed["claims"][0]["claim_text"] = "Changed without a new external record identity."
        with self.assertRaisesRegex(ValueError, "changed-payload conflict"):
            import_package(changed, database_path=self.db_path)

    def test_transaction_rolls_back_on_source_url_collision(self):
        package = sample_package("rollback-batch")
        second = dict(package["sources"][0])
        second["source_id"] = "other-source"
        package["sources"].append(second)
        with self.assertRaises(sqlite3.IntegrityError):
            import_package(package, database_path=self.db_path)
        db = connect_clean_database(self.db_path)
        try:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM import_batches").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM sources").fetchone()[0], 0)
        finally:
            db.close()

    def test_import_mapping_trigger_rejects_wrong_target(self):
        db = connect_clean_database(self.db_path)
        try:
            db.execute(
                """INSERT INTO import_batches
                   VALUES('trigger-test', ?, '1.0.0','test','1','test','2026-12-29T00:00:00Z','{}')""",
                ("a" * 64,),
            )
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute(
                    """INSERT INTO import_record_map
                       (batch_id,record_type,external_namespace,external_record_id,
                        local_record_id,payload_sha256,payload_json,created_at)
                       VALUES('trigger-test','source','test','missing','missing',?,?,?)""",
                    ("b" * 64, "{}", "2026-12-29T00:00:00Z"),
                )
        finally:
            db.close()

    def test_all_four_original_packages_rebuild_expected_candidate_corpus(self):
        if not PACKAGE_DIR.is_dir():
            self.skipTest("repository package directory is unavailable")
        for name in PACKAGE_FILES:
            package_path = PACKAGE_DIR / name
            package = json.loads(package_path.read_text(encoding="utf-8"))
            import_package(package, database_path=self.db_path)
        db = connect_clean_database(self.db_path)
        try:
            expected = {
                "sources": 9, "source_documents": 11, "claims": 283,
                "characters": 259, "character_form_assessments": 256,
                "component_registry_entries": 908, "component_entities": 913,
                "component_forms": 913, "character_decompositions": 3,
                "character_decomposition_parts": 6, "decomposition_evidence": 3,
                "import_batches": 4,
            }
            for table, count in expected.items():
                actual = db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                self.assertEqual(actual, count, table)
            self.assertEqual(db.execute(
                "SELECT COUNT(*) FROM sources WHERE review_status!='candidate'"
            ).fetchone()[0], 0)
            self.assertEqual(db.execute(
                "SELECT COUNT(*) FROM source_documents WHERE review_status!='candidate'"
            ).fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM source_assessments").fetchone()[0], 0)
            self.assertEqual(db.execute(
                "SELECT COUNT(*) FROM claims WHERE status!='unreviewed'"
            ).fetchone()[0], 0)
            self.assertEqual(db.execute(
                "SELECT COUNT(*) FROM character_decompositions WHERE status!='candidate'"
            ).fetchone()[0], 0)
            self.assertEqual(db.execute(
                "SELECT COUNT(*) FROM character_form_assessments WHERE evidence_status='verified' AND reviewer IS NOT NULL"
            ).fetchone()[0], 256)
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(len(db.execute("PRAGMA foreign_key_check").fetchall()), 0)
        finally:
            db.close()


if __name__ == "__main__":
    unittest.main()
