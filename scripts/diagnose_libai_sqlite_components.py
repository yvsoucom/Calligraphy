#!/usr/bin/env python3
"""Read-only audit of real Layer-1 SQLite migration preservation and Li Bai eligibility."""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data/layer1_intelligence/knowledge.sqlite3"
SCORE = ROOT / "layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_v1.2.1.json"
GF0013 = ROOT / "layer1_intelligence/knowledge/sources/calligraphy/foundations/gf0013_2009_independent_character_standard.json"
BASELINE_COMMIT = "76aec5fbd18c8a658f49e037574f3baa05428e95"
GLYPHS = list("床前光疑是地霜举望低思故")
PROFILE, LANGUAGE = "kaishu", "zh-Hans"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def connect_readonly(path: Path) -> sqlite3.Connection:
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def tables(db: sqlite3.Connection) -> list[str]:
    return [r[0] for r in db.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    )]


def table_inventory(db: sqlite3.Connection) -> dict:
    result = {}
    for table in tables(db):
        result[table] = {
            "row_count": db.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0],
            "columns": [r["name"] for r in db.execute(f'PRAGMA table_info("{table}")')],
        }
    return result


def migration_versions(db: sqlite3.Connection) -> list[int]:
    if "schema_migrations" not in tables(db):
        return []
    return [r[0] for r in db.execute("SELECT version FROM schema_migrations ORDER BY version")]


def compare_preservation(old: sqlite3.Connection, new: sqlite3.Connection) -> dict:
    old_tables, new_tables = set(tables(old)), set(tables(new))
    results = {}
    for table in sorted(old_tables):
        if table not in new_tables:
            results[table] = {"status": "table_missing", "baseline_rows": old.execute(
                f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]}
            continue
        old_info = list(old.execute(f'PRAGMA table_info("{table}")'))
        new_info = list(new.execute(f'PRAGMA table_info("{table}")'))
        old_cols = [r["name"] for r in old_info]
        new_cols = {r["name"] for r in new_info}
        common = [c for c in old_cols if c in new_cols]
        pk = [r["name"] for r in sorted(old_info, key=lambda x: x["pk"]) if r["pk"]]
        if pk and not all(c in new_cols for c in pk):
            results[table] = {"status": "primary_key_column_missing", "primary_key": pk}
            continue
        old_rows = [dict(r) for r in old.execute(
            f'SELECT {",".join(chr(34)+c+chr(34) for c in common)} FROM "{table}"')]
        new_rows = [dict(r) for r in new.execute(
            f'SELECT {",".join(chr(34)+c+chr(34) for c in common)} FROM "{table}"')]
        if pk:
            def key(row):
                return tuple(row[c] for c in pk)
            old_map = {key(r): r for r in old_rows}
            new_map = {key(r): r for r in new_rows}
            missing = [k for k in old_map if k not in new_map]
            substantive = [c for c in common if c != "updated_at"]
            changed = [k for k in old_map if k in new_map and any(
                old_map[k][c] != new_map[k][c] for c in substantive
            )]
            timestamp_drift = [k for k in old_map if k in new_map and
                               "updated_at" in common and old_map[k]["updated_at"] != new_map[k]["updated_at"]]
            changed_details = []
            for k in changed[:10]:
                columns = {
                    c: {"baseline": old_map[k][c], "current": new_map[k][c]}
                    for c in substantive if old_map[k][c] != new_map[k][c]
                }
                changed_details.append({"key": list(k), "changed_columns": columns})
            results[table] = {
                "status": "preserved" if not missing and not changed else "differences",
                "baseline_rows": len(old_rows), "current_rows": len(new_rows),
                "missing_baseline_rows": len(missing), "changed_common_column_rows": len(changed),
                "updated_at_drift_rows": len(timestamp_drift),
                "updated_at_drift_key_samples": [list(k) for k in timestamp_drift[:10]],
                "added_current_rows": max(0, len(new_rows) - len(old_rows)),
                "primary_key": pk,
                "missing_key_samples": [list(k) for k in missing[:10]],
                "changed_key_samples": [list(k) for k in changed[:10]],
                "changed_column_samples": changed_details,
            }
        else:
            substantive = [c for c in common if c != "updated_at"]
            old_counter = Counter(tuple(r[c] for c in substantive) for r in old_rows)
            new_counter = Counter(tuple(r[c] for c in substantive) for r in new_rows)
            missing = sum((old_counter - new_counter).values())
            results[table] = {
                "status": "preserved" if not missing else "differences",
                "baseline_rows": len(old_rows), "current_rows": len(new_rows),
                "missing_baseline_rows": missing, "primary_key": [],
            }
    return {
        "baseline_table_count": len(old_tables),
        "current_table_count": len(new_tables),
        "new_tables": sorted(new_tables - old_tables),
        "tables": results,
        "volatile_columns_reported_separately": ["updated_at"],
        "all_baseline_tables_present": all(x["status"] != "table_missing" for x in results.values()),
        "baseline_rows_preserved": all(
            x["status"] == "preserved" for x in results.values()
        ),
    }


def normalized_integrity(db: sqlite3.Connection) -> dict:
    names = set(tables(db))
    result = {}
    if {"components", "component_entities", "component_forms"} <= names:
        result["legacy_component_rows"] = db.execute("SELECT COUNT(*) FROM components").fetchone()[0]
        result["legacy_component_entities_missing"] = db.execute("""
            SELECT COUNT(*) FROM components c
            LEFT JOIN component_entities e ON e.component_entity_id='legacy:'||c.component_id
            WHERE e.component_entity_id IS NULL
        """).fetchone()[0]
        result["legacy_component_forms_missing"] = db.execute("""
            SELECT COUNT(*) FROM components c
            LEFT JOIN component_forms f ON f.component_form_id='legacy-form:'||c.component_id
            WHERE f.component_form_id IS NULL
        """).fetchone()[0]
    if "component_registry_entries" in names:
        result["registry_rows"] = db.execute("SELECT COUNT(*) FROM component_registry_entries").fetchone()[0]
        cols = {r["name"] for r in db.execute("PRAGMA table_info(component_registry_entries)")}
        if {"component_entity_id", "component_form_id"} <= cols:
            result["registry_rows_missing_entity_or_form_link"] = db.execute("""
                SELECT COUNT(*) FROM component_registry_entries
                WHERE component_entity_id IS NULL OR component_form_id IS NULL
            """).fetchone()[0]
    if "character_decomposition_parts" in names:
        result["normalized_decomposition_part_rows"] = db.execute(
            "SELECT COUNT(*) FROM character_decomposition_parts").fetchone()[0]
        result["decompositions_without_normalized_parts"] = db.execute("""
            SELECT COUNT(*) FROM character_decompositions d
            WHERE NOT EXISTS (SELECT 1 FROM character_decomposition_parts p
                              WHERE p.decomposition_id=d.decomposition_id)
        """).fetchone()[0]
        result["decomposition_parts_missing_component_entity"] = db.execute("""
            SELECT COUNT(*) FROM character_decomposition_parts
            WHERE node_type='component' AND component_glyph IS NOT NULL
              AND component_entity_id IS NULL
        """).fetchone()[0]
    if "notation_concept_refs" in names:
        result["notation_concept_refs"] = db.execute("SELECT COUNT(*) FROM notation_concept_refs").fetchone()[0]
    return result


def valid_parts(parts):
    if not isinstance(parts, list):
        return []
    return [p for p in parts if isinstance(p, dict)
            and isinstance(p.get("sequence"), int) and not isinstance(p.get("sequence"), bool)
            and isinstance(p.get("glyph"), str) and len(p["glyph"]) == 1]


def libai_diagnostic(db: sqlite3.Connection) -> dict:
    score = json.loads(SCORE.read_text(encoding="utf-8"))
    occurrences = Counter()
    actual_components = 0
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for ch in line.get("characters", []):
                glyph = ch.get("glyph")
                if glyph in GLYPHS:
                    occurrences[glyph] += 1
                for comp in ch.get("components", []):
                    if any(str(ref).startswith("prov-layer1-sqlite-decomposition-")
                           for ref in comp.get("provenance_refs", [])):
                        actual_components += 1
    standard = json.loads(GF0013.read_text(encoding="utf-8")).get("official_list", {})
    independent = set(standard.get("characters", []))
    if standard.get("listed_character_count") != 256 or len(independent) != 256:
        raise RuntimeError("GF0013 positive list failed validation; refusing to infer suppression.")
    marks = ",".join("?" for _ in GLYPHS)
    rows = db.execute(f"""SELECT decomposition_id,glyph,script_profile,status,method,notes,
        parts_json,source_ids_json,created_by,created_at,reviewed_by,reviewed_at,review_rationale
        FROM character_decompositions WHERE glyph IN ({marks})
        ORDER BY glyph,script_profile,decomposition_id""", GLYPHS).fetchall()
    records = []
    projected_occurrences = projected_components = 0
    for row in rows:
        r = dict(row)
        parts = json.loads(r.pop("parts_json") or "[]")
        sources = json.loads(r.pop("source_ids_json") or "[]")
        valid = valid_parts(parts)
        reasons = []
        if r["status"] not in {"candidate", "needs_review"}:
            reasons.append(f"status_not_attachable:{r['status']}")
        if r["script_profile"] != PROFILE:
            reasons.append(f"script_profile_mismatch:{r['script_profile']!r}!={PROFILE!r}")
        if LANGUAGE in {"zh-Hans", "zh-CN"} and r["glyph"] in independent:
            reasons.append("suppressed_by_GF0013_independent_character_positive_list")
        if not valid:
            reasons.append("no_valid_component_parts")
        passes = not reasons
        n = occurrences[r["glyph"]] if passes else 0
        if passes:
            projected_occurrences += n
            projected_components += len(valid) * n
        records.append({**r, "parts": parts, "valid_parts": valid, "source_ids": sources,
                        "attachment_filters_pass": passes, "skip_reasons": reasons,
                        "score_occurrences": occurrences[r["glyph"]],
                        "projected_components_across_score": len(valid) * n})
    return {
        "score_id": score.get("score_id"), "script_profile": PROFILE, "language_scope": LANGUAGE,
        "glyphs_audited": GLYPHS, "matching_sqlite_records": records,
        "summary": {
            "matching_sqlite_records_all_profiles_and_statuses": len(records),
            "records_passing_all_attachment_filters": sum(x["attachment_filters_pass"] for x in records),
            "records_skipped": sum(not x["attachment_filters_pass"] for x in records),
            "score_occurrences_that_would_receive_sqlite_parts": projected_occurrences,
            "sqlite_derived_components_that_would_be_attached": projected_components,
            "sqlite_derived_components_already_in_canonical_score": actual_components,
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline-db", type=Path, required=True)
    args = parser.parse_args()
    before = sha256(DB)
    baseline_hash = sha256(args.baseline_db)
    current = connect_readonly(DB)
    baseline = connect_readonly(args.baseline_db)
    try:
        integrity = current.execute("PRAGMA integrity_check").fetchone()[0]
        quick = current.execute("PRAGMA quick_check").fetchone()[0]
        fk = [dict(r) for r in current.execute("PRAGMA foreign_key_check")]
        baseline_integrity = baseline.execute("PRAGMA integrity_check").fetchone()[0]
        preservation = compare_preservation(baseline, current)
        baseline_versions = migration_versions(baseline)
        current_versions = migration_versions(current)
        report = {
            "report_schema": "layer1_sqlite_migration_audit.v1",
            "read_only": True,
            "baseline_commit": BASELINE_COMMIT,
            "baseline_database_sha256": baseline_hash,
            "current_database_sha256_before": before,
            "current_database_sha256_after": None,
            "current_database_unchanged": None,
            "baseline_integrity_check": baseline_integrity,
            "current_integrity_check": integrity,
            "current_quick_check": quick,
            "current_foreign_key_violations": fk,
            "baseline_schema_versions": baseline_versions,
            "current_schema_versions": current_versions,
            "baseline_table_inventory": table_inventory(baseline),
            "current_table_inventory": table_inventory(current),
            "row_preservation_comparison": preservation,
            "normalized_relationship_audit": normalized_integrity(current),
            "libai_component_eligibility": libai_diagnostic(current),
        }
    finally:
        baseline.close()
        current.close()
    after = sha256(DB)
    report["current_database_sha256_after"] = after
    report["current_database_unchanged"] = before == after
    report["overall_integrity_pass"] = (
        integrity == "ok" and quick == "ok" and baseline_integrity == "ok"
        and baseline_versions == [1, 2, 3] and current_versions == [1, 2, 3, 4]
        and not fk and report["current_database_unchanged"]
    )
    report["baseline_row_preservation_pass"] = preservation["baseline_rows_preserved"]
    out = ROOT / "layer1_sqlite_migration_audit.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "baseline_commit": BASELINE_COMMIT,
        "baseline_schema_versions": report["baseline_schema_versions"],
        "current_schema_versions": report["current_schema_versions"],
        "overall_integrity_pass": report["overall_integrity_pass"],
        "baseline_row_preservation_pass": report["baseline_row_preservation_pass"],
        "preservation_tables": preservation["tables"],
        "normalized_relationship_audit": report["normalized_relationship_audit"],
        "libai_summary": report["libai_component_eligibility"]["summary"],
        "database_unchanged": report["current_database_unchanged"],
        "report": str(out),
    }, ensure_ascii=False, indent=2))
    if not report["overall_integrity_pass"] or not report["baseline_row_preservation_pass"]:
        raise SystemExit("Layer-1 real-data migration audit found integrity or preservation discrepancies.")


if __name__ == "__main__":
    main()
