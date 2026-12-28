#!/usr/bin/env python3
"""Conservatively restore overwritten GF0013 character notes from a historical DB snapshot."""
from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRENT_DB = ROOT / "data/layer1_intelligence/knowledge.sqlite3"
TARGET_GLYPHS = ("八", "刀", "木", "目", "月")
OCR_NOTE = "Entity referenced by an OCR-derived GF 0014 candidate; not independently verified."


def readonly(path: Path) -> sqlite3.Connection:
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline-db", type=Path, required=True)
    args = parser.parse_args()
    baseline = readonly(args.baseline_db)
    current = sqlite3.connect(CURRENT_DB, timeout=30)
    current.row_factory = sqlite3.Row
    current.execute("PRAGMA foreign_keys=ON")
    report = {"read_only": False, "baseline": str(args.baseline_db), "restored": [], "already_correct": []}
    try:
        expected = {}
        for glyph in TARGET_GLYPHS:
            row = baseline.execute("SELECT notes FROM characters WHERE glyph=?", (glyph,)).fetchone()
            if row is None or not row["notes"] or "GF 0013" not in row["notes"]:
                raise RuntimeError(f"Baseline does not contain the expected GF0013 note for {glyph!r}.")
            expected[glyph] = row["notes"]
        current.execute("BEGIN IMMEDIATE")
        for glyph, note in expected.items():
            row = current.execute("SELECT notes FROM characters WHERE glyph=?", (glyph,)).fetchone()
            if row is None:
                raise RuntimeError(f"Current database is missing character {glyph!r}.")
            if row["notes"] == note:
                report["already_correct"].append(glyph)
            elif row["notes"] == OCR_NOTE:
                current.execute("UPDATE characters SET notes=? WHERE glyph=?", (note, glyph))
                report["restored"].append(glyph)
            else:
                raise RuntimeError(
                    f"Refusing to overwrite unexpected note for {glyph!r}: {row['notes']!r}"
                )
        violations = current.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError(f"Foreign-key violations after reconciliation: {len(violations)}")
        current.commit()
    except Exception:
        current.rollback()
        raise
    finally:
        current.close()
        baseline.close()
    report["database_integrity"] = sqlite3.connect(CURRENT_DB).execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]
    report["database_sha256_note"] = "computed by the follow-up audit"
    (ROOT / "layer1_sqlite_reconciliation.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
