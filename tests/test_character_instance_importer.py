# Copyright (c) 2025-2026 Lican Huang.
# SPDX-License-Identifier: MIT

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from layer2_notation.notation_instance.import_character_instances import (
    build_character_instances,
    import_character_instances,
    validate_instances,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (
    ROOT / "layer1_intelligence" / "knowledge" / "sources" / "calligraphy"
    / "foundations" / "character_decomposition_cjk_decomp_mit_2026.json"
)


class CharacterInstanceImporterTests(unittest.TestCase):
    def setUp(self):
        self.source_document = {
            "source": {
                "title": "Fixture",
                "original_compiler": "Test",
                "repository": "https://example.org/cjk",
                "source_file": "fixture.txt",
                "source_revision": "0123456789abcdef",
                "license": "MIT",
                "source_policy": "Fixture source.",
                "quality_note": "Candidate only.",
            },
            "script_scope": "zh-Hans standard glyphs; Kaishu target profile",
            "limitations": ["No stroke order is supplied."],
            "records": [{
                "glyph": "明",
                "operator": "a",
                "components": [{"glyph": "日"}, {"glyph": "月"}],
                "source_line": "明:a(日,月)",
                "epistemic_status": "SOURCED_CANDIDATE",
                "review_required": True,
            }],
        }
        self.source_bytes = json.dumps(
            self.source_document, ensure_ascii=False
        ).encode("utf-8")

    def test_builds_separate_character_instance_and_preserves_source_expression(self):
        instances = build_character_instances(self.source_document, self.source_bytes)
        self.assertEqual(list(instances), ["u660e.json"])
        record = instances["u660e.json"]
        self.assertEqual(record["schema_id"], "cwsr.character")
        self.assertEqual(record["identity"]["glyph"], "明")
        self.assertEqual(record["epistemic_status"], "candidate")
        decomposition = record["forms"][0]["decompositions"][0]
        self.assertEqual(decomposition["raw_expression"], "明:a(日,月)")
        self.assertEqual(decomposition["tree"]["node_type"], "unknown")
        self.assertEqual(decomposition["tree"]["metadata"]["source_operator"], "a")
        self.assertEqual(
            decomposition["tree"]["metadata"]["source_components"],
            [{"glyph": "日"}, {"glyph": "月"}],
        )
        self.assertEqual(decomposition["status"], "candidate")
        self.assertNotIn("stroke_sequence", record)
        self.assertNotIn("rhythm", record)
        self.assertNotIn("performance", record)

    def test_source_reference_has_content_hash_and_license_provenance(self):
        record = next(iter(build_character_instances(
            self.source_document, self.source_bytes
        ).values()))
        source_ref = record["source_refs"][0]
        self.assertEqual(
            source_ref["content_sha256"], hashlib.sha256(self.source_bytes).hexdigest()
        )
        self.assertIn("MIT", source_ref["notes"])
        self.assertEqual(source_ref["source_id"], "cjk-decomp-0123456789ab")

    def test_rejects_non_mit_source(self):
        document = json.loads(json.dumps(self.source_document))
        document["source"]["license"] = "CC-BY-NC"
        with self.assertRaisesRegex(ValueError, "not explicitly MIT"):
            build_character_instances(document, self.source_bytes)

    def test_rejects_duplicate_glyphs(self):
        document = json.loads(json.dumps(self.source_document))
        document["records"].append(document["records"][0])
        with self.assertRaisesRegex(ValueError, "Duplicate exact glyph"):
            build_character_instances(document, self.source_bytes)

    def test_rejects_missing_source_revision(self):
        document = json.loads(json.dumps(self.source_document))
        document["source"].pop("source_revision")
        with self.assertRaisesRegex(ValueError, "revision and repository"):
            build_character_instances(document, self.source_bytes)

    def test_validates_against_layer2_character_schema(self):
        instances = build_character_instances(self.source_document, self.source_bytes)
        validate_instances(instances)

    def test_imports_all_reviewed_seed_records_to_separate_files(self):
        if not SOURCE.exists():
            self.skipTest("Repository source snapshot is not available in this checkout.")
        with tempfile.TemporaryDirectory() as temporary:
            result = import_character_instances(SOURCE, temporary)
            self.assertEqual(result["instance_count"], 17)
            self.assertEqual(result["written"], 17)
            files = sorted(Path(temporary).glob("*.json"))
            self.assertEqual(len(files), 17)
            first = json.loads(files[0].read_text(encoding="utf-8"))
            self.assertEqual(first["schema_id"], "cwsr.character")
            self.assertEqual(first["epistemic_status"], "candidate")

    def test_import_is_idempotent_and_refuses_unapproved_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            first = import_character_instances_from_fixture(temporary, self)
            self.assertEqual(first["written"], 1)
            second = import_character_instances_from_fixture(temporary, self)
            self.assertEqual(second["unchanged"], 1)
            path = Path(temporary) / "out" / "u660e.json"
            path.write_text("{}\n", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                import_character_instances_from_fixture(temporary, self)


def import_character_instances_from_fixture(temporary, case):
    from layer2_notation.notation_instance.import_character_instances import (
        import_character_instances,
    )
    source_path = Path(temporary) / "source.json"
    source_path.write_text(
        json.dumps(case.source_document, ensure_ascii=False), encoding="utf-8"
    )
    output = Path(temporary) / "out"
    return import_character_instances(source_path, output)


if __name__ == "__main__":
    unittest.main()
