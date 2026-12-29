"""Preflight and build an isolated clean-v6 database from original packages."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

from .audit_clean_v6_sources import build_report
from .knowledge_store_clean_v6 import (
    DEFAULT_DATABASE_PATH, initialize_clean_database, inspect_clean_database,
    connect_clean_database,
)
from .knowledge_package_import import import_package_file

ROOT = Path(__file__).resolve().parents[2]
PACKAGE_ORDER = (
    "layer1_intelligence/knowledge/import_packages/gf0011_gf0012_scope_metadata_v1.json",
    "layer1_intelligence/knowledge/import_packages/gf0013_independent_and_component_registries_v1.json",
    "layer1_intelligence/knowledge/import_packages/gf0014_component_inventory_514_candidates_v1.json",
    "layer1_intelligence/knowledge/import_packages/gf0014_structural_knowledge_v1.json",
)
EXPECTED = {
    "sources": 9,
    "source_documents": 11,
    "claims": 283,
    "characters": 259,
    "character_forms": 256,
    "component_registry_entries": 908,
    "component_entities": 913,
    "component_forms": 913,
    "decompositions": 3,
    "decomposition_parts": 6,
    "decomposition_evidence": 3,
    "import_batches": 4,
}


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def validate_database(path: Path, production_sha_before: str | None) -> dict:
    snapshot = inspect_clean_database(path)
    db = connect_clean_database(path)
    try:
        counts = {
            "sources": db.execute("SELECT COUNT(*) FROM sources").fetchone()[0],
            "source_documents": db.execute("SELECT COUNT(*) FROM source_documents").fetchone()[0],
            "claims": db.execute("SELECT COUNT(*) FROM claims").fetchone()[0],
            "characters": db.execute("SELECT COUNT(*) FROM characters").fetchone()[0],
            "character_forms": db.execute("SELECT COUNT(*) FROM character_form_assessments").fetchone()[0],
            "component_registry_entries": db.execute("SELECT COUNT(*) FROM component_registry_entries").fetchone()[0],
            "component_entities": db.execute("SELECT COUNT(*) FROM component_entities").fetchone()[0],
            "component_forms": db.execute("SELECT COUNT(*) FROM component_forms").fetchone()[0],
            "decompositions": db.execute("SELECT COUNT(*) FROM character_decompositions").fetchone()[0],
            "decomposition_parts": db.execute("SELECT COUNT(*) FROM character_decomposition_parts").fetchone()[0],
            "decomposition_evidence": db.execute("SELECT COUNT(*) FROM decomposition_evidence").fetchone()[0],
            "import_batches": db.execute("SELECT COUNT(*) FROM import_batches").fetchone()[0],
        }
        mismatches = {
            key: {"expected": value, "actual": counts.get(key)}
            for key, value in EXPECTED.items() if counts.get(key) != value
        }
        lifecycle = {
            "non_candidate_sources": db.execute(
                "SELECT COUNT(*) FROM sources WHERE review_status!='candidate'"
            ).fetchone()[0],
            "non_candidate_documents": db.execute(
                "SELECT COUNT(*) FROM source_documents WHERE review_status!='candidate'"
            ).fetchone()[0],
            "source_assessments": db.execute("SELECT COUNT(*) FROM source_assessments").fetchone()[0],
            "reviewed_or_approved_claims": db.execute(
                "SELECT COUNT(*) FROM claims WHERE status!='unreviewed'"
            ).fetchone()[0],
            "non_candidate_decompositions": db.execute(
                "SELECT COUNT(*) FROM character_decompositions WHERE status!='candidate'"
            ).fetchone()[0],
            "non_candidate_component_entities": db.execute(
                "SELECT COUNT(*) FROM component_entities WHERE identity_status!='candidate'"
            ).fetchone()[0],
            "non_candidate_component_forms": db.execute(
                "SELECT COUNT(*) FROM component_forms WHERE form_status!='candidate'"
            ).fetchone()[0],
            "gf0013_verified_character_forms_with_reviewer": db.execute(
                """SELECT COUNT(*) FROM character_form_assessments
                   WHERE evidence_status='verified' AND reviewer IS NOT NULL AND reviewer!=''"""
            ).fetchone()[0],
        }
        lifecycle_errors = {
            key: value for key, value in lifecycle.items()
            if key != "gf0013_verified_character_forms_with_reviewer" and value != 0
        }
        if lifecycle["gf0013_verified_character_forms_with_reviewer"] != 256:
            lifecycle_errors["gf0013_verified_character_forms_with_reviewer"] = (
                lifecycle["gf0013_verified_character_forms_with_reviewer"]
            )
        production_db = ROOT / "data/layer1_intelligence/knowledge.sqlite3"
        production_sha_after = file_sha256(production_db) if production_db.is_file() else None
        production_unchanged = production_sha_before == production_sha_after
        result = {
            "schema": snapshot, "counts": counts, "expected_counts": EXPECTED,
            "count_mismatches": mismatches, "candidate_first_lifecycle": lifecycle,
            "lifecycle_errors": lifecycle_errors,
            "production_database_sha256_before": production_sha_before,
            "production_database_sha256_after": production_sha_after,
            "production_database_unchanged": production_unchanged,
        }
        if snapshot["schema_versions"] != [6]:
            raise RuntimeError("clean database must be initialized directly at schema version 6")
        if snapshot["integrity_check"] != "ok" or snapshot["foreign_key_violations"]:
            raise RuntimeError("SQLite integrity or foreign-key validation failed")
        if mismatches or lifecycle_errors or not production_unchanged:
            raise RuntimeError("clean-v6 validation gates failed: " + json.dumps(result, ensure_ascii=False))
        return result
    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true",
                        help="audit source files and package-document hashes without creating a database")
    parser.add_argument("--database", type=Path, default=DEFAULT_DATABASE_PATH)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    source_report = build_report()
    if source_report["package_document_hash_mismatches"]:
        raise RuntimeError("package document SHA-256 mismatch; refusing to build")
    if args.preflight:
        output = {"status": "preflight_complete_no_database_created", "source_audit": source_report}
    else:
        if source_report["source_file_not_located"]:
            raise RuntimeError("one or more package source files could not be located")
        production_sha = source_report["production_database"]["sha256_before_rebuild"]
        initialize_clean_database(args.database)
        imports = [
            import_package_file(ROOT / rel, database_path=args.database)
            for rel in PACKAGE_ORDER
        ]
        database_report = validate_database(args.database, production_sha)
        output = {
            "status": "clean_v6_isolated_build_validated",
            "database_path": str(args.database),
            "import_order": list(PACKAGE_ORDER),
            "package_imports": imports,
            "source_audit": source_report,
            "database_validation": database_report,
        }
    payload = json.dumps(output, ensure_ascii=False, indent=2) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(payload, encoding="utf-8")
    print(payload, end="")


if __name__ == "__main__":
    main()
