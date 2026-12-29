"""Direct initializer for the standalone clean-v6 Layer-1 knowledge database.

This module deliberately does not import knowledge_store.initialize_database and
does not replay historical migrations or copy rows from the production database.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3

SCHEMA_VERSION = 6
DEFAULT_DATABASE_PATH = (
    Path(__file__).resolve().parents[2]
    / "data" / "layer1_intelligence" / "knowledge_clean_v6.sqlite3"
)
DEFAULT_SCHEMA_PATH = Path(__file__).resolve().parent / "schema" / "knowledge-v6.sql"

CONCEPTS = (
    ("cwsr.work.character.structure.single_component", "WORK", "layer2_notation/notation_system/taxonomy/work/character_structure.json", "PROPOSED"),
    ("cwsr.work.character.structure.compound_character", "WORK", "layer2_notation/notation_system/taxonomy/work/character_structure.json", "SOURCE_SUPPORTED"),
    ("cwsr.work.character.component.unit", "WORK", "layer2_notation/notation_system/taxonomy/work/components.json", "PROPOSED"),
    ("cwsr.work.character.component.subcomponent", "WORK", "layer2_notation/notation_system/taxonomy/work/components.json", "PROPOSED"),
    ("cwsr.work.character.component.positional_allograph", "WORK", "layer2_notation/notation_system/taxonomy/work/components.json", "PROPOSED"),
    ("cwsr.work.character.component.historical_allograph", "WORK", "layer2_notation/notation_system/taxonomy/work/components.json", "PROPOSED"),
    ("cwsr.work.character.component.position", "WORK", "layer2_notation/notation_system/taxonomy/work/components.json", "PROPOSED"),
    ("cwsr.work.character.component.decomposition_tree", "WORK", "layer2_notation/notation_system/taxonomy/work/components.json", "SOURCE_SUPPORTED"),
    ("cwsr.work.character.structure.ids_topological_operator", "WORK", "layer2_notation/notation_system/taxonomy/work/character_structure.json", "SOURCE_SUPPORTED"),
    ("cwsr.work.character.structure.operand_order", "WORK", "layer2_notation/notation_system/taxonomy/work/character_structure.json", "SOURCE_SUPPORTED"),
)


def connect_clean_database(path: str | Path) -> sqlite3.Connection:
    db = sqlite3.connect(str(path), timeout=30)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA busy_timeout=30000")
    return db


def initialize_clean_database(
    path: str | Path = DEFAULT_DATABASE_PATH,
    schema_path: str | Path = DEFAULT_SCHEMA_PATH,
) -> Path:
    target = Path(path)
    if target.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing clean database: {target}"
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    schema = Path(schema_path).read_text(encoding="utf-8")
    db = sqlite3.connect(str(target))
    try:
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript(schema)
        now = datetime.now(timezone.utc).isoformat()
        db.executemany(
            """INSERT INTO notation_concept_refs
               (concept_id,domain,taxonomy_file,taxonomy_status)
               VALUES(?,?,?,?)""",
            CONCEPTS,
        )
        db.execute(
            "INSERT INTO schema_migrations(version,applied_at) VALUES(?,?)",
            (SCHEMA_VERSION, now),
        )
        db.commit()
        version_rows = db.execute(
            "SELECT version FROM schema_migrations ORDER BY version"
        ).fetchall()
        if [row[0] for row in version_rows] != [SCHEMA_VERSION]:
            raise RuntimeError("clean database must contain only schema version 6")
        integrity = db.execute("PRAGMA integrity_check").fetchone()[0]
        fk_errors = db.execute("PRAGMA foreign_key_check").fetchall()
        if integrity != "ok" or fk_errors:
            raise RuntimeError(
                f"new database validation failed: integrity={integrity!r}, "
                f"foreign_key_errors={len(fk_errors)}"
            )
    except Exception:
        db.rollback()
        db.close()
        target.unlink(missing_ok=True)
        raise
    db.close()
    return target



def _review_status(decision: str) -> str:
    mapping = {"approve": "approved", "reject": "rejected", "needs_review": "needs_review"}
    if decision not in mapping:
        raise ValueError("decision must be approve, reject or needs_review")
    return mapping[decision]


def review_source(
    db: sqlite3.Connection, *, source_id: str, decision: str,
    reviewer: str, rationale: str,
) -> None:
    """Record a human source-level decision without creating a trust assessment."""
    source_id = str(source_id).strip()
    reviewer = str(reviewer).strip()
    rationale = str(rationale).strip()
    if not source_id or not reviewer or not rationale:
        raise ValueError("source_id, reviewer and rationale are required")
    row = db.execute(
        "SELECT * FROM sources WHERE source_id=?", (source_id,)
    ).fetchone()
    if row is None:
        raise ValueError(f"unknown source_id: {source_id}")
    before = json.dumps(dict(row), ensure_ascii=False, sort_keys=True)
    status = _review_status(decision)
    reviewed_at = datetime.now(timezone.utc).isoformat()
    db.execute(
        """UPDATE sources SET review_status=?,reviewed_by=?,reviewed_at=?,
           review_rationale=?,updated_at=? WHERE source_id=?""",
        (status, reviewer, reviewed_at, rationale, reviewed_at, source_id),
    )
    after_row = db.execute(
        "SELECT * FROM sources WHERE source_id=?", (source_id,)
    ).fetchone()
    after = json.dumps(dict(after_row), ensure_ascii=False, sort_keys=True)
    db.execute(
        """INSERT INTO knowledge_revisions
           (entity_type,entity_id,operation,actor,before_json,after_json,created_at)
           VALUES('source',?,'human_review',?,?,?,?)""",
        (source_id, reviewer, before, after, reviewed_at),
    )


def review_document(
    db: sqlite3.Connection, *, document_id: int, decision: str,
    reviewer: str, rationale: str,
) -> None:
    """Record a human document-level decision independently of its source."""
    reviewer = str(reviewer).strip()
    rationale = str(rationale).strip()
    if not reviewer or not rationale:
        raise ValueError("reviewer and rationale are required")
    row = db.execute(
        "SELECT * FROM source_documents WHERE document_id=?", (document_id,)
    ).fetchone()
    if row is None:
        raise ValueError(f"unknown document_id: {document_id}")
    before = json.dumps(dict(row), ensure_ascii=False, sort_keys=True)
    status = _review_status(decision)
    reviewed_at = datetime.now(timezone.utc).isoformat()
    db.execute(
        """UPDATE source_documents SET review_status=?,reviewed_by=?,reviewed_at=?,
           review_rationale=? WHERE document_id=?""",
        (status, reviewer, reviewed_at, rationale, document_id),
    )
    after_row = db.execute(
        "SELECT * FROM source_documents WHERE document_id=?", (document_id,)
    ).fetchone()
    after = json.dumps(dict(after_row), ensure_ascii=False, sort_keys=True)
    db.execute(
        """INSERT INTO knowledge_revisions
           (entity_type,entity_id,operation,actor,before_json,after_json,created_at)
           VALUES('source_document',?,'human_review',?,?,?,?)""",
        (str(document_id), reviewer, before, after, reviewed_at),
    )

def inspect_clean_database(path: str | Path) -> dict:
    db = connect_clean_database(path)
    try:
        tables = [
            row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            )
        ]
        counts = {
            table: int(db.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0])
            for table in tables
        }
        return {
            "schema_versions": [
                row[0] for row in db.execute(
                    "SELECT version FROM schema_migrations ORDER BY version"
                )
            ],
            "table_count": len(tables),
            "tables": tables,
            "counts": counts,
            "integrity_check": db.execute("PRAGMA integrity_check").fetchone()[0],
            "foreign_key_violations": len(db.execute("PRAGMA foreign_key_check").fetchall()),
        }
    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=DEFAULT_DATABASE_PATH)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA_PATH)
    parser.add_argument("--inspect", action="store_true")
    args = parser.parse_args()
    if args.inspect:
        print(json.dumps(inspect_clean_database(args.database), ensure_ascii=False, indent=2))
    else:
        created = initialize_clean_database(args.database, args.schema)
        print(json.dumps({"created": str(created), **inspect_clean_database(created)},
                         ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
