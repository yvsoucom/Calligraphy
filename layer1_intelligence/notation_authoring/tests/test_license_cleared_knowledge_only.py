"""The MIT-only corpus must not silently depend on removed third-party datasets."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from layer1_intelligence.notation_authoring.character_knowledge_resolver import resolve_character_knowledge, _load_exact_glyph_records
from layer1_intelligence.notation_authoring.general_cwsr_composer import load_text_request, compose_score

ROOT = Path(__file__).resolve().parents[3]
KNOWLEDGE = ROOT / "layer1_intelligence" / "knowledge"
REQUEST = ROOT / "layer1_intelligence" / "notation_authoring" / "requests" / "libai_jingyesi_kaishu.txt"


class LicenseClearedKnowledgeTests(unittest.TestCase):
    def test_uncleared_resource_files_are_not_bundled(self):
        forbidden = [
            KNOWLEDGE / "sources/calligraphy/foundations/hanzi_writer_stroke_geometry_fallback.json",
            KNOWLEDGE / "sources/calligraphy/decomposition_datasets/li_bai_ids_crosscheck_v1.json",
        ]
        self.assertTrue(all(not path.exists() for path in forbidden))

    def test_GF0023_transcription_retains_source_and_rights_disclosure(self):
        transcription_path = (
            KNOWLEDGE / "sources/calligraphy/foundations/"
            "character_stroke_sequences_gf0023_2020.json"
        )
        metadata_path = (
            KNOWLEDGE / "sources/calligraphy/source_registry/"
            "gf0023_2020_dataset_metadata.json"
        )
        self.assertTrue(transcription_path.exists())
        transcription = json.loads(transcription_path.read_text(encoding="utf-8"))
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

        self.assertEqual("moe_gf0023_2020", transcription["scope"]["source_id"])
        self.assertEqual(19, len(transcription["records"]))
        self.assertTrue(all(
            record.get("source_id") == "moe_gf0023_2020"
            and record.get("source_locator")
            for record in transcription["records"]
        ))
        self.assertIn("Source-derived transcription", transcription["copyright"])
        self.assertIn("No license is asserted", transcription["copyright"])
        self.assertEqual("not_asserted", metadata["rights_and_reuse"]["license"])
        self.assertEqual(
            "not_verified",
            metadata["rights_and_reuse"]["redistribution_permission"],
        )
        self.assertTrue(metadata["local_dataset_status"]["local_copy_retained"])
        self.assertEqual(
            "attributed_research_transcription",
            metadata["local_dataset_status"]["disposition"],
        )
        distribution = metadata["derived_data_distribution_policy"]
        self.assertEqual(
            "approved_attributed_research_retention",
            distribution["project_policy"],
        )
        self.assertTrue(distribution["attribution_required"])
        self.assertFalse(distribution["source_document_reproduction"])
        self.assertFalse(distribution["license_asserted_for_source_derived_records"])
        self.assertEqual(
            "not_verified",
            distribution["source_document_redistribution_permission"],
        )
        self.assertEqual(8105, metadata["standard_scope"]["character_count"])
        self.assertIn(
            "not the complete 8,105-character standard",
            metadata["local_dataset_status"]["coverage_note"],
        )

    def test_exact_glyph_loader_rejects_non_mit_source_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry = root / "sources/calligraphy/source_registry/sources.json"
            registry.parent.mkdir(parents=True)
            registry.write_text(json.dumps({"sources": [
                {"id": "mit-source", "license": "MIT"},
                {"id": "sharealike-source", "license": "CC BY-SA 4.0"},
                {"id": "unknown-source", "license": "not established"},
            ]}), encoding="utf-8")
            records = root / "sources/calligraphy/records.json"
            records.write_text(json.dumps({"records": [
                {"glyph": "明", "script_profile": "kaishu", "source_id": "mit-source"},
                {"glyph": "明", "script_profile": "kaishu", "source_id": "sharealike-source"},
                {"glyph": "明", "script_profile": "kaishu", "source_id": "unknown-source"},
            ]}), encoding="utf-8")
            loaded = _load_exact_glyph_records("明", "kaishu", root)
            self.assertEqual(["mit-source"], [record["source_id"] for _, record in loaded])

    def test_removed_stroke_data_does_not_create_character_stroke_plans(self):
        for glyph in ("疑", "霜", "望"):
            score = {"provenance": [], "work": {"pages": [{"lines": [{"characters": [
                {"character_id": f"char-{ord(glyph):x}", "glyph": glyph}
            ]}]}]}}
            resolve_character_knowledge(
                score, SimpleNamespace(script_profile="kaishu"),
                knowledge_root=KNOWLEDGE, repo_root=ROOT,
            )
            character = score["work"]["pages"][0]["lines"][0]["characters"][0]
            self.assertNotIn("stroke_plan", character)
            self.assertNotIn(
                "source_stroke_segmentation",
                character.get("information", {}).get("attributes", {}),
            )
            provenance_ids = {x.get("provenance_id") for x in score["provenance"]}
            self.assertFalse(any(
                token in str(provenance_ids).lower()
                for token in ("hanzi-writer", "gf0023", "cns11643")
            ))

    def test_default_composer_does_not_consult_sqlite_or_cns11643(self):
        plan = {
            "plan_status": "complete",
            "authoring": {"author": "human test", "origin": "human_authored"},
            "strokes": [{
                "stroke_id": "wood-stroke-1", "stroke_index": 1,
                "stroke_type_concept_id": "cwsr.work.stroke.family.horizontal",
                "rhythm": {}, "performance": {},
            }],
        }
        request = load_text_request(REQUEST)
        request = type(request)(
            text="木", script_profile="kaishu", language="zh-Hans",
            stroke_plans={"木": plan},
        )
        self.assertFalse(request.use_cns11643)
        _, report = compose_score(request, use_web_research=False)
        self.assertEqual(report["sqlite_component_decompositions"]["status"], "disabled_noncanonical")

    def test_composer_fails_closed_without_license_cleared_or_human_stroke_plans(self):
        request = load_text_request(REQUEST)
        with self.assertRaisesRegex(ValueError, "determinate stroke type and sequence"):
            compose_score(request, use_web_research=False)


if __name__ == "__main__":
    unittest.main()
