# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

import tempfile, unittest
from pathlib import Path
from layer1_intelligence.dialogue.store import DialogueStore

class DialogueStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.store=DialogueStore(Path(self.tmp.name)/"db.sqlite3")

    def test_record_and_search_exchange(self):
        records=self.store.record_exchange("Define notation taxonomy","Taxonomy organizes concepts",topics=["notation"])
        self.assertEqual([x["speaker"] for x in records],["human","assistant"])
        self.assertEqual(records[1]["in_reply_to"],records[0]["record_id"])
        self.assertEqual(len(self.store.search_dialogue("taxonomy")),2)

    def test_knowledge_provenance_and_verification(self):
        self.store.add_knowledge(title="Notation independence",content="Notation is implementation independent",
          category="principle",provenance="ai_inference",confidence=0.7)
        self.assertEqual(len(self.store.search_knowledge("Notation")),1)
        self.assertEqual(self.store.search_knowledge("Notation",include_unverified=False),[])
        self.store.add_knowledge(title="Verified rule",content="Reviewed rule",category="rule",
          provenance="human_corrected",validation_status="verified")
        self.assertEqual(len(self.store.search_knowledge("rule",include_unverified=False)),1)

    def test_jsonl_import_is_idempotent(self):
        self.store.record_exchange("hello human","hello assistant")
        path=Path(self.tmp.name)/"records.jsonl"
        self.assertEqual(self.store.export_jsonl(path),2)
        other=DialogueStore(Path(self.tmp.name)/"other.sqlite3")
        self.assertEqual(other.import_jsonl(path),2)
        self.assertEqual(other.import_jsonl(path),0)
        self.assertEqual(len(other.search_dialogue("hello")),2)

    def test_invalid_provenance_rejected(self):
        with self.assertRaises(ValueError):
            self.store.record_message(exchange_id="x",speaker="human",content="x",provenance="bad")

if __name__=="__main__": unittest.main()
