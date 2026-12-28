"""Regression tests for the first evidence-backed character knowledge seed."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
import json
import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.knowledge.import_character_knowledge_seed import import_seed
from layer1_intelligence.knowledge.knowledge_store import open_knowledge_database, get_character_knowledge


class CharacterKnowledgeSeedImportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.database = Path(self.tmp.name) / "knowledge.sqlite3"

    def tearDown(self):
        self.tmp.cleanup()

    def test_seed_imports_17_glyphs_with_source_provenance_and_unreviewed_claims(self):
        result = import_seed(self.database)
        self.assertEqual(17, result["characters"])
        self.assertEqual(19, result["sources"])
        self.assertEqual(17, result["documents_changed"])

        db = open_knowledge_database(self.database)
        try:
            glyphs = {row[0] for row in db.execute(
                "SELECT glyph FROM character_knowledge_documents"
            )}
            self.assertEqual(set("床前明月光疑是地上霜举头望低思故乡"), glyphs)
            self.assertEqual(19, db.execute("SELECT COUNT(*) FROM sources").fetchone()[0])
            self.assertEqual(19, db.execute("SELECT COUNT(*) FROM source_documents").fetchone()[0])
            self.assertEqual(21, db.execute(
                "SELECT COUNT(*) FROM claims WHERE created_by='seed-importer'"
            ).fetchone()[0])
            self.assertEqual(21, db.execute(
                "SELECT COUNT(*) FROM claim_evidence"
            ).fetchone()[0])
            self.assertEqual(0, db.execute(
                "SELECT COUNT(*) FROM claims WHERE created_by='seed-importer' AND status!='unreviewed'"
            ).fetchone()[0])
            self.assertEqual(17, db.execute(
                "SELECT COUNT(*) FROM knowledge_revisions WHERE entity_type='character_knowledge'"
            ).fetchone()[0])

            bed = get_character_knowledge(db, glyph="床")
            self.assertEqual("source_supported", bed["knowledge_status"])
            self.assertIn("well railing", " ".join(note["note"] for note in bed["knowledge"]["work_context"]["character_notes"]))
            self.assertEqual("unknown", bed["knowledge"]["script_forms"]["kaishu"]["status"])
            self.assertEqual([], bed["knowledge"]["structure"]["decompositions"])

            bright = get_character_knowledge(db, glyph="明")
            self.assertEqual(2, len(bright["knowledge"]["work_context"]["textual_variants"]))
            miss = get_character_knowledge(db, glyph="思")
            self.assertEqual(2, len(miss["knowledge"]["readings"]))
            self.assertEqual("yue-Hant", miss["knowledge"]["readings"][1]["language"])
            self.assertEqual("si3", miss["knowledge"]["readings"][1]["reading"])
            self.assertTrue(any(
                ref["source_id"] == "hk-edb-jingyesi-commentary-20250308"
                for ref in miss["knowledge"]["evidence_refs"]
            ))
            self.assertEqual([], db.execute("PRAGMA foreign_key_check").fetchall())
        finally:
            db.close()

    def test_seed_import_is_idempotent(self):
        first = import_seed(self.database)
        db = open_knowledge_database(self.database)
        try:
            before = {
                table: db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                for table in ("sources", "source_documents", "claims", "claim_evidence", "knowledge_revisions")
            }
        finally:
            db.close()

        second = import_seed(self.database)
        self.assertEqual(0, second["documents_changed"])
        db = open_knowledge_database(self.database)
        try:
            after = {
                table: db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                for table in before
            }
            self.assertEqual(before, after)
        finally:
            db.close()

    def test_seed_and_schema_files_have_mit_attribution_metadata(self):
        root = Path(__file__).resolve().parents[3]
        seed_path = root / "layer1_intelligence/knowledge/records/character_knowledge/libai_jingyesi_v1.0.0.json"
        schema_path = root / "layer1_intelligence/knowledge/schemas/character-knowledge-v1.0.0.schema.json"
        seed = json.loads(seed_path.read_text(encoding="utf-8"))
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertIn("Copyright (c) 2025-2026 Lican Huang", seed["$comment"])
        self.assertIn("SPDX-License-Identifier: MIT", schema["$comment"])


if __name__ == "__main__":
    unittest.main()
