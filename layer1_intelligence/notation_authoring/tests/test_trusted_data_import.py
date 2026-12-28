"""Regression tests for the trusted Layer-1 data importer."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import copy
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.knowledge.knowledge_store import open_knowledge_database
from layer1_intelligence.knowledge.trusted_data_import import import_trusted_package


def sample_package():
    return {
        "schema_version": "1.0.0",
        "batch_id": "fixture-trusted-batch-001",
        "imported_by": "test-curator",
        "sources": [{
            "source_id": "trusted-standard-example",
            "title": "Example Official Character Standard",
            "url": "https://example.org/standard",
            "publisher": "Example Standards Body",
            "source_type": "official_standard",
            "license": "review-required",
            "rights_status": "unknown",
            "trust_assessment": {
                "status": "trusted",
                "basis": "Published by the responsible standards institution.",
                "assessed_by": "test-reviewer",
                "assessed_at": "2026-12-28T00:00:00Z",
                "scope": {"jurisdiction": "example", "script": "standardized Han"},
            },
        }],
        "documents": [{
            "document_key": "standard-page-12",
            "source_id": "trusted-standard-example",
            "url": "https://example.org/standard/page/12",
            "title": "Standard, page 12",
            "retrieved_at": "2026-12-28T00:00:00Z",
            "content_sha256": "a" * 64,
            "excerpt": "A short source excerpt.",
            "locator": "p. 12, section 3",
            "metadata": {"edition": "2024"},
        }],
        "characters": [{
            "glyph": "明", "script_profile": "standardized_simplified",
            "language": "zh-Hans", "notes": "Test character.",
            "document_key": "standard-page-12"
        }],
        "character_forms": [{
            "glyph": "明", "character_form_type": "independent",
            "evidence_status": "verified",
            "rationale": "Exact positive-list match in the trusted standard.",
            "source_ids": ["trusted-standard-example"],
            "reviewer": "test-reviewer"
        }],
        "component_registry_entries": [{
            "component_id": "KAI.COMP.RI", "glyph": "日",
            "script_profile": "kaishu", "label": "sun",
            "role": "component candidate", "registry_status": "candidate",
            "source_id": "trusted-standard-example",
            "document_key": "standard-page-12", "registry_version": "test-1.0",
            "metadata": {"decomposition_status": "candidate"}
        }],
        "claims": [{
            "record_id": "claim-character-x",
            "subject_type": "character",
            "subject_id": "明",
            "predicate": "WORK:standard_form",
            "claim_text": "Example claim retained for review.",
            "evidence": [{
                "document_key": "standard-page-12",
                "relation": "supports",
                "evidence_text": "The source explicitly lists the form.",
                "locator": "p. 12, table 2, row 4",
            }],
        }],
    }


class TrustedDataImportTests(unittest.TestCase):
    def test_import_preserves_source_and_evidence_but_claim_stays_unreviewed(self):
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "knowledge.sqlite3"
            result = import_trusted_package(sample_package(), database_path=db_path)
            self.assertEqual(result["status"], "imported")
            self.assertEqual(result["claim_status"], "unreviewed")
            self.assertFalse(result["layer2_promotion"])
            self.assertEqual(result["counts"]["claim_evidence"], 1)
            self.assertEqual(result["counts"]["characters"], 1)
            self.assertEqual(result["counts"]["character_forms"], 1)
            self.assertEqual(result["counts"]["component_registry_entries"], 1)

            db = open_knowledge_database(db_path)
            try:
                source = db.execute("SELECT * FROM sources WHERE source_id=?",
                                    ("trusted-standard-example",)).fetchone()
                assessment = db.execute("SELECT * FROM source_assessments WHERE source_id=?",
                                        ("trusted-standard-example",)).fetchone()
                claim = db.execute("SELECT * FROM claims").fetchone()
                evidence = db.execute("SELECT * FROM claim_evidence").fetchone()
                self.assertEqual(source["url"], "https://example.org/standard")
                self.assertEqual(assessment["trust_status"], "trusted")
                self.assertEqual(assessment["assessed_by"], "test-reviewer")
                self.assertEqual(claim["status"], "unreviewed")
                self.assertEqual(claim["subject_id"], "明")
                self.assertEqual(evidence["locator"], "p. 12, table 2, row 4")
                character = db.execute("SELECT * FROM characters WHERE glyph='明'").fetchone()
                form = db.execute("SELECT * FROM character_form_assessments WHERE glyph='明'").fetchone()
                component = db.execute("SELECT * FROM component_registry_entries WHERE component_id='KAI.COMP.RI'").fetchone()
                self.assertEqual(character["language"], "zh-Hans")
                self.assertEqual(form["character_form_type"], "independent")
                self.assertEqual(form["evidence_status"], "verified")
                self.assertEqual(component["glyph"], "日")
                self.assertEqual(component["registry_status"], "candidate")
                self.assertIsNotNone(component["component_entity_id"])
                self.assertIsNotNone(component["component_form_id"])
                self.assertIsNotNone(evidence["document_id"])
                self.assertEqual(db.execute("SELECT COUNT(*) FROM trusted_import_batches").fetchone()[0], 1)
            finally:
                db.close()

    def test_candidate_decomposition_import_stays_unapproved_and_is_idempotent(self):
        package = sample_package()
        package["decompositions"] = [{
            "record_id": "candidate-ming-decomposition",
            "glyph": "明",
            "script_profile": "standardized_simplified",
            "method": "ocr_transcription_candidate_unverified",
            "notes": "Illustrative test only; not an approved decomposition.",
            "parts": [
                {"glyph": "日", "role": "structural_component"},
                {"glyph": "月", "role": "structural_component"},
            ],
            "source_id": "trusted-standard-example",
            "document_key": "standard-page-12",
            "evidence_text": "The source excerpt explicitly displays the proposed component relation.",
            "locator": "p. 12, table 2, row 4",
        }]
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "knowledge.sqlite3"
            result = import_trusted_package(package, database_path=db_path)
            self.assertEqual(result["counts"]["decompositions"], 1)
            self.assertEqual(result["counts"]["decomposition_evidence"], 1)
            self.assertFalse(result["layer2_promotion"])
            db = open_knowledge_database(db_path)
            try:
                row = db.execute("SELECT * FROM character_decompositions").fetchone()
                evidence = db.execute("SELECT * FROM decomposition_evidence").fetchone()
                self.assertEqual(row["status"], "candidate")
                self.assertEqual(row["method"], "ocr_transcription_candidate_unverified")
                self.assertEqual([x["glyph"] for x in __import__("json").loads(row["parts_json"])], ["日", "月"])
                normalized_parts = db.execute(
                    "SELECT * FROM character_decomposition_parts WHERE decomposition_id=? ORDER BY sequence",
                    (row["decomposition_id"],),
                ).fetchall()
                self.assertEqual(["日", "月"], [p["component_glyph"] for p in normalized_parts])
                self.assertTrue(all(p["component_entity_id"] and p["component_form_id"] for p in normalized_parts))
                self.assertTrue(all(p["taxonomy_concept_id"] == "cwsr.work.character.component.unit" for p in normalized_parts))
                self.assertEqual(evidence["locator"], "p. 12, table 2, row 4")
                self.assertEqual(db.execute("SELECT COUNT(*) FROM components").fetchone()[0], 2)
                self.assertEqual(3, db.execute("SELECT COUNT(*) FROM component_entities").fetchone()[0])
                self.assertEqual(3, db.execute("SELECT COUNT(*) FROM component_forms").fetchone()[0])
                self.assertEqual([], db.execute("PRAGMA foreign_key_check").fetchall())
            finally:
                db.close()
            repeated = import_trusted_package(package, database_path=db_path)
            self.assertEqual(repeated["status"], "already_imported")

    def test_candidate_decomposition_rejects_unknown_document(self):
        package = sample_package()
        package["decompositions"] = [{
            "record_id": "bad-decomposition", "glyph": "明",
            "script_profile": "standardized_simplified", "method": "test",
            "parts": [{"glyph": "日"}, {"glyph": "月"}],
            "source_id": "trusted-standard-example", "document_key": "missing",
            "evidence_text": "example", "locator": "p. 1",
        }]
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "unknown document_key"):
                import_trusted_package(package, database_path=Path(temp) / "knowledge.sqlite3")

    def test_identical_package_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "knowledge.sqlite3"
            package = sample_package()
            first = import_trusted_package(package, database_path=db_path)
            second = import_trusted_package(package, database_path=db_path)
            self.assertEqual(first["status"], "imported")
            self.assertEqual(second["status"], "already_imported")
            db = open_knowledge_database(db_path)
            try:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM claims").fetchone()[0], 1)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM claim_evidence").fetchone()[0], 1)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM component_registry_entries").fetchone()[0], 1)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM trusted_import_entity_records").fetchone()[0], 3)
            finally:
                db.close()

    def test_rejects_source_without_explicit_trusted_assessment(self):
        package = sample_package()
        package["sources"][0]["trust_assessment"]["status"] = "provisional"
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "status='trusted'"):
                import_trusted_package(package, database_path=Path(temp) / "db.sqlite3")

    def test_rejects_claim_without_evidence(self):
        package = sample_package()
        package["claims"][0]["evidence"] = []
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "at least one evidence"):
                import_trusted_package(package, database_path=Path(temp) / "db.sqlite3")

    def test_failed_import_rolls_back_all_rows(self):
        package = sample_package()
        package["claims"][0]["evidence"][0]["document_key"] = "missing-doc"
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "knowledge.sqlite3"
            with self.assertRaisesRegex(ValueError, "unknown document_key"):
                import_trusted_package(package, database_path=db_path)
            db = open_knowledge_database(db_path)
            try:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM sources").fetchone()[0], 0)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM source_assessments").fetchone()[0], 0)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM claims").fetchone()[0], 0)
            finally:
                db.close()

    def test_batch_id_collision_with_different_payload_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "knowledge.sqlite3"
            import_trusted_package(sample_package(), database_path=db_path)
            changed = copy.deepcopy(sample_package())
            changed["claims"][0]["claim_text"] = "Different claim text."
            with self.assertRaisesRegex(ValueError, "batch_id already exists"):
                import_trusted_package(changed, database_path=db_path)


    def _v2_package(self):
        package = sample_package()
        package["schema_version"] = "2.0.0"
        package["batch_id"] = "fixture-trusted-v2"
        package["decompositions"] = [{
            "record_id": "gf0014-row-001",
            "glyph": "明",
            "script_profile": "standardized_simplified",
            "method": "official_standard_transcription_candidate",
            "raw_expression": "⿰日月",
            "script_scope": {"script": "standardized_simplified", "region": "CN"},
            "tree": [{"node_type": "operator", "operator_glyph": "⿰", "raw_token": "⿰",
                      "children": [{"node_type": "component", "glyph": "日", "raw_token": "日"},
                                   {"node_type": "component", "glyph": "月", "raw_token": "月"}]}],
            "source_id": "trusted-standard-example",
            "document_key": "standard-page-12",
            "evidence": [{"relation": "supports",
                          "evidence_text": "The source explicitly records this structure.",
                          "locator": "p. 12, table 2, row 4"}],
        }]
        return package

    def test_v2_keeps_multiple_decomposition_records_for_one_glyph(self):
        package = self._v2_package()
        second = copy.deepcopy(package["decompositions"][0])
        second["record_id"] = "gf0014-row-002"
        second["raw_expression"] = "⿱日月"
        second["tree"][0]["operator_glyph"] = "⿱"
        package["decompositions"].append(second)
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "knowledge.sqlite3"
            result = import_trusted_package(package, database_path=db_path)
            self.assertEqual(result["counts"]["decompositions"], 2)
            db = open_knowledge_database(db_path)
            try:
                rows = db.execute(
                    "SELECT * FROM character_decompositions WHERE glyph='明' ORDER BY decomposition_id"
                ).fetchall()
                self.assertEqual(len(rows), 2)
                self.assertTrue(all(row["status"] == "candidate" for row in rows))
                self.assertEqual(rows[0]["raw_expression"], "⿰日月")
                self.assertEqual(
                    __import__("json").loads(rows[0]["script_scope_json"]),
                    {"region": "CN", "script": "standardized_simplified"},
                )
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM trusted_import_decomposition_records"
                ).fetchone()[0], 2)
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM decomposition_evidence WHERE document_id IS NOT NULL"
                ).fetchone()[0], 2)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM character_decomposition_parts").fetchone()[0], 6)
                self.assertEqual([], db.execute("PRAGMA foreign_key_check").fetchall())
            finally:
                db.close()



    def test_v2_document_key_alias_does_not_create_duplicate_assertion(self):
        package = self._v2_package()
        alias = copy.deepcopy(package["documents"][0])
        alias["document_key"] = "same-document-alias"
        package["documents"].append(alias)
        record_alias = copy.deepcopy(package["decompositions"][0])
        record_alias["document_key"] = "same-document-alias"
        package["decompositions"].append(record_alias)
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "knowledge.sqlite3"
            result = import_trusted_package(package, database_path=db_path)
            self.assertEqual(result["counts"]["decompositions"], 1)
            self.assertEqual(result["counts"]["skipped_decompositions"], 1)
            db = open_knowledge_database(db_path)
            try:
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM character_decompositions"
                ).fetchone()[0], 1)
            finally:
                db.close()

    def test_v2_source_metadata_change_is_a_conflict_not_an_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "knowledge.sqlite3"
            import_trusted_package(self._v2_package(), database_path=db_path)
            changed = self._v2_package()
            changed["batch_id"] = "changed-source-metadata"
            changed["sources"][0]["title"] = "Changed source title"
            with self.assertRaisesRegex(ValueError, "changed source metadata"):
                import_trusted_package(changed, database_path=db_path)

    def test_v2_preserves_independent_source_records_for_the_same_glyph(self):
        package = self._v2_package()
        second_source = copy.deepcopy(package["sources"][0])
        second_source["source_id"] = "trusted-standard-second"
        second_source["title"] = "Second Independent Standard"
        second_source["url"] = "https://example.org/second-standard"
        package["sources"].append(second_source)
        second_document = copy.deepcopy(package["documents"][0])
        second_document["document_key"] = "second-standard-page"
        second_document["source_id"] = "trusted-standard-second"
        second_document["url"] = "https://example.org/second-standard/page/12"
        package["documents"].append(second_document)
        second_record = copy.deepcopy(package["decompositions"][0])
        second_record["source_id"] = "trusted-standard-second"
        second_record["document_key"] = "second-standard-page"
        package["decompositions"].append(second_record)
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "knowledge.sqlite3"
            result = import_trusted_package(package, database_path=db_path)
            self.assertEqual(result["counts"]["decompositions"], 2)
            db = open_knowledge_database(db_path)
            try:
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM character_decompositions WHERE glyph='明'"
                ).fetchone()[0], 2)
                self.assertEqual(db.execute(
                    "SELECT COUNT(DISTINCT source_id) FROM trusted_import_decomposition_records"
                ).fetchone()[0], 2)
            finally:
                db.close()

    def test_v2_exact_identity_is_skipped_and_changed_payload_conflicts(self):
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "knowledge.sqlite3"
            package = self._v2_package()
            first = import_trusted_package(package, database_path=db_path)
            self.assertEqual(first["counts"]["decompositions"], 1)
            changed_batch = copy.deepcopy(package)
            changed_batch["batch_id"] = "fixture-trusted-v2-repeat"
            repeated = import_trusted_package(changed_batch, database_path=db_path)
            self.assertEqual(repeated["counts"]["decompositions"], 0)
            self.assertEqual(repeated["counts"]["skipped_decompositions"], 1)
            changed_payload = copy.deepcopy(package)
            changed_payload["batch_id"] = "fixture-trusted-v2-conflict"
            changed_payload["decompositions"][0]["raw_expression"] = "⿱日月"
            with self.assertRaisesRegex(ValueError, "changed payload"):
                import_trusted_package(changed_payload, database_path=db_path)

    def test_v2_new_document_version_is_a_distinct_identity(self):
        package = self._v2_package()
        new_document = copy.deepcopy(package["documents"][0])
        new_document["document_key"] = "standard-page-12-revision"
        new_document["retrieved_at"] = "2026-12-29T00:00:00Z"
        new_document["content_sha256"] = "b" * 64
        package["documents"].append(new_document)
        second = copy.deepcopy(package["decompositions"][0])
        second["document_key"] = "standard-page-12-revision"
        package["decompositions"].append(second)
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "knowledge.sqlite3"
            result = import_trusted_package(package, database_path=db_path)
            self.assertEqual(result["counts"]["decompositions"], 2)
            db = open_knowledge_database(db_path)
            try:
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM character_decompositions WHERE glyph='明'"
                ).fetchone()[0], 2)
            finally:
                db.close()

    def test_v2_unknown_nodes_are_preserved_and_invalid_ids_operator_rejected(self):
        package = self._v2_package()
        package["decompositions"][0]["tree"] = [
            {"node_type": "unknown", "raw_token": "unresolved-token",
             "children": [{"node_type": "component", "glyph": "日"}]}
        ]
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "knowledge.sqlite3"
            import_trusted_package(package, database_path=db_path)
            db = open_knowledge_database(db_path)
            try:
                nodes = db.execute(
                    "SELECT node_type,raw_token FROM character_decomposition_parts ORDER BY part_id"
                ).fetchall()
                self.assertEqual([row["node_type"] for row in nodes], ["unknown", "component"])
                self.assertEqual(nodes[0]["raw_token"], "unresolved-token")
            finally:
                db.close()
        invalid = self._v2_package()
        invalid["decompositions"][0]["tree"][0]["operator_glyph"] = "⿾"
        with self.assertRaisesRegex(ValueError, "invalid IDS operator"):
            import_trusted_package(invalid, database_path=Path(tempfile.gettempdir()) / "never-used-v2.sqlite3")

    def test_v2_preview_is_read_only(self):
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "knowledge.sqlite3"
            db = open_knowledge_database(db_path)
            try:
                before = db.execute("SELECT COUNT(*) FROM trusted_import_batches").fetchone()[0]
            finally:
                db.close()
            from layer1_intelligence.knowledge.trusted_data_import import preview_trusted_package
            report = preview_trusted_package(self._v2_package(), database_path=db_path)
            self.assertEqual(report["status"], "preview_ready")
            db = open_knowledge_database(db_path)
            try:
                after = db.execute("SELECT COUNT(*) FROM trusted_import_batches").fetchone()[0]
                self.assertEqual(before, after)
            finally:
                db.close()

    def test_v6_migration_preserves_existing_decomposition_rows(self):
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "knowledge.sqlite3"
            package = self._v2_package()
            import_trusted_package(package, database_path=db_path)
            db = open_knowledge_database(db_path)
            try:
                before = db.execute("SELECT decomposition_id,parts_json FROM character_decompositions").fetchall()
                db.execute("DROP TABLE trusted_import_decomposition_records")
                db.execute("ALTER TABLE character_decompositions DROP COLUMN raw_expression")
                db.execute("ALTER TABLE character_decompositions DROP COLUMN script_scope_json")
                db.execute("ALTER TABLE decomposition_evidence DROP COLUMN document_id")
                db.execute("DELETE FROM schema_migrations WHERE version=6")
                db.commit()
            finally:
                db.close()
            db = open_knowledge_database(db_path)
            try:
                after = db.execute("SELECT decomposition_id,parts_json FROM character_decompositions").fetchall()
                self.assertEqual([tuple(row) for row in before], [tuple(row) for row in after])
                self.assertEqual(6, db.execute(
                    "SELECT MAX(version) FROM schema_migrations"
                ).fetchone()[0])
                columns = {row["name"] for row in db.execute("PRAGMA table_info(character_decompositions)")}
                self.assertIn("raw_expression", columns)
                self.assertIn("script_scope_json", columns)
                evidence_columns = {row["name"] for row in db.execute("PRAGMA table_info(decomposition_evidence)")}
                self.assertIn("document_id", evidence_columns)
                self.assertIsNotNone(db.execute(
                    "SELECT 1 FROM sqlite_master WHERE type='table' AND name='trusted_import_decomposition_records'"
                ).fetchone())
            finally:
                db.close()



if __name__ == "__main__":
    unittest.main()
