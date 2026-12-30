# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Regression tests for the calligrapher-organized Layer-1 reference corpus."""

from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator
from referencing import Registry, Resource


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CORPUS_ROOT = (
    REPOSITORY_ROOT
    / "layer1_intelligence"
    / "knowledge"
    / "sources"
    / "calligraphy"
)


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class CalligraphyReferenceCorpusTests(unittest.TestCase):
    def test_calligrapher_catalogue_matches_calligrapher_records(self) -> None:
        catalogue = read_json(CORPUS_ROOT / "catalogues" / "calligrapher_catalogue.json")
        catalogue_ids = {item["id"] for item in catalogue["calligraphers"]}
        directory_ids = {
            path.name for path in (CORPUS_ROOT / "calligraphers").iterdir()
            if path.is_dir()
        }
        self.assertEqual(catalogue_ids, directory_ids)

        for item in catalogue["calligraphers"]:
            record = read_json(
                CORPUS_ROOT / "calligraphers" / item["id"] / "calligrapher.json"
            )
            self.assertEqual(record["id"], item["id"])
            self.assertEqual(set(record["works"]), set(item["work_ids"]))

    def test_every_registered_work_has_a_matching_work_record(self) -> None:
        for calligrapher_dir in (CORPUS_ROOT / "calligraphers").iterdir():
            if not calligrapher_dir.is_dir():
                continue
            calligrapher = read_json(calligrapher_dir / "calligrapher.json")
            for work_id in calligrapher["works"]:
                work_dir = calligrapher_dir / "works" / work_id
                self.assertTrue(work_dir.is_dir(), str(work_dir))
                work = read_json(work_dir / "work.json")
                self.assertEqual(work["id"], work_id)
                self.assertEqual(work["calligrapher_id"], calligrapher["id"])

    def test_calligrapher_and_work_names_use_portable_representations(self) -> None:
        catalogue = read_json(CORPUS_ROOT / "catalogues" / "calligrapher_catalogue.json")
        for item in catalogue["calligraphers"]:
            reps = item["name_representations"]
            self.assertTrue(any(rep["value"] == item["name_zh"] and rep["language"] == "zh" for rep in reps))
            self.assertTrue(any(rep["value"] == item["name_latin"] and rep["representation_kind"] == "transliteration" for rep in reps))
            record = read_json(CORPUS_ROOT / "calligraphers" / item["id"] / "calligrapher.json")
            self.assertEqual([x["value"] for x in record["name_representations"]], [x["value"] for x in reps])
            for work_id in item["work_ids"]:
                work = read_json(CORPUS_ROOT / "calligraphers" / item["id"] / "works" / work_id / "work.json")
                self.assertTrue(work["title_representations"])
                creator = work["creator_entity_ref"]
                self.assertEqual(creator["entity_id"], item["id"])
                self.assertEqual(creator["labels"], {"zh": item["name_zh"], "en": item["name_latin"]})

    def test_calligrapher_and_work_records_validate_against_reusable_entity_schemas(self) -> None:
        schema_root = CORPUS_ROOT / "schemas"
        core = read_json(REPOSITORY_ROOT / "layer2_notation" / "notation_system" / "schemas" / "shared" / "semantics" / "cwsr-semantic-core.schema.json")
        calligrapher_schema = read_json(schema_root / "calligrapher.schema.json")
        work_schema = read_json(schema_root / "work.schema.json")
        catalogue_schema = read_json(schema_root / "calligrapher-catalogue.schema.json")
        registry = Registry().with_resources([
            (core["$id"], Resource.from_contents(core)),
        ])
        catalogue = read_json(CORPUS_ROOT / "catalogues" / "calligrapher_catalogue.json")
        Draft202012Validator(catalogue_schema, registry=registry).validate(catalogue)
        for person in catalogue["calligraphers"]:
            calligrapher = read_json(CORPUS_ROOT / "calligraphers" / person["id"] / "calligrapher.json")
            Draft202012Validator(calligrapher_schema, registry=registry).validate(calligrapher)
            for work_id in person["work_ids"]:
                work = read_json(CORPUS_ROOT / "calligraphers" / person["id"] / "works" / work_id / "work.json")
                Draft202012Validator(work_schema, registry=registry).validate(work)

    def test_yan_corpus_asset_paths_and_hashes(self) -> None:
        yan_dir = CORPUS_ROOT / "calligraphers" / "yan_zhenqing"
        corpus = read_json(yan_dir / "corpus.json")
        report = read_json(yan_dir / "download_report.json")

        for record in corpus["works"]:
            local_asset = record.get("local_asset")
            if not local_asset:
                continue
            asset_path = yan_dir / local_asset["path"]
            self.assertTrue(asset_path.is_file(), str(asset_path))
            expected = local_asset.get("sha256")
            if expected:
                actual = hashlib.sha256(asset_path.read_bytes()).hexdigest()
                self.assertEqual(actual, expected, record["id"])

        for record in report["records"]:
            if record.get("status") not in {"downloaded", "already_present_verified"}:
                continue
            asset_path = yan_dir / record["local_path"]
            self.assertTrue(asset_path.is_file(), str(asset_path))
            expected = record.get("sha256")
            if expected:
                actual = hashlib.sha256(asset_path.read_bytes()).hexdigest()
                self.assertEqual(actual, expected, record["work_id"])

    def test_work_level_original_assets_are_not_missing(self) -> None:
        for work_json in CORPUS_ROOT.glob("calligraphers/*/works/*/work.json"):
            work = read_json(work_json)
            relative_asset = work.get("existing_asset")
            if relative_asset:
                asset_path = work_json.parent / relative_asset
                self.assertTrue(asset_path.is_file(), str(asset_path))


if __name__ == "__main__":
    unittest.main()
