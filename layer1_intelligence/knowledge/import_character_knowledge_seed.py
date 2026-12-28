"""Import the first evidence-backed character knowledge seed into Layer-1 SQLite."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sqlite3
from typing import Any

from jsonschema import Draft202012Validator

from layer1_intelligence.knowledge.knowledge_store import (
    add_claim,
    add_claim_evidence,
    get_character_knowledge,
    open_knowledge_database,
    upsert_character,
    upsert_character_knowledge,
    upsert_source,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SEED = ROOT / "layer1_intelligence" / "knowledge" / "records" / "character_knowledge" / "libai_jingyesi_v1.0.0.json"
CHARACTER_SCHEMA = ROOT / "layer1_intelligence" / "knowledge" / "schemas" / "character-knowledge-v1.0.0.schema.json"
SCRIPTS = ("kaishu", "xingshu", "caoshu", "lishu", "zhuanshu")


def _load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value


def _ensure_source_documents(db: sqlite3.Connection, sources: list[dict[str, Any]]) -> dict[str, int]:
    document_ids: dict[str, int] = {}
    for source in sources:
        existing_source = db.execute(
            "SELECT url FROM sources WHERE source_id=?", (source["source_id"],)
        ).fetchone()
        if existing_source is None:
            upsert_source(
                db,
                source_id=source["source_id"],
                title=source["title"],
                url=source["url"],
                publisher=source.get("publisher"),
                source_type=source.get("source_type", "unspecified"),
                license=source.get("license"),
                rights_status=source.get("rights_status", "unknown"),
                rights_notes=source.get("rights_notes"),
            )
        elif existing_source["url"] != source["url"]:
            raise ValueError(
                f"Source ID collision for {source['source_id']}: refusing to replace its URL"
            )
        db.execute(
            """INSERT OR IGNORE INTO source_documents
               (source_id,url,title,retrieved_at,content_sha256,excerpt,locator,metadata_json)
               VALUES(?,?,?,?,NULL,?,?,?)""",
            (
                source["source_id"],
                source["url"],
                source["title"],
                source["retrieved_at"],
                source.get("excerpt"),
                source.get("locator"),
                json.dumps(source.get("metadata", {}), ensure_ascii=False, sort_keys=True),
            ),
        )
        row = db.execute(
            """SELECT document_id FROM source_documents
               WHERE source_id=? AND url=? AND retrieved_at=?""",
            (source["source_id"], source["url"], source["retrieved_at"]),
        ).fetchone()
        if row is None:
            raise RuntimeError(f"Could not register source document: {source['source_id']}")
        document_ids[source["source_id"]] = int(row["document_id"])
    return document_ids


def _ensure_claim(
    db: sqlite3.Connection,
    *,
    subject_type: str,
    subject_id: str,
    predicate: str,
    claim_text: str,
    created_by: str,
    evidence: list[dict[str, Any]],
    document_ids: dict[str, int],
) -> int:
    row = db.execute(
        """SELECT claim_id FROM claims
           WHERE subject_type=? AND subject_id=? AND predicate=? AND claim_text=?
           ORDER BY claim_id LIMIT 1""",
        (subject_type, subject_id, predicate, claim_text),
    ).fetchone()
    claim_id = int(row["claim_id"]) if row else add_claim(
        db,
        subject_type=subject_type,
        subject_id=subject_id,
        predicate=predicate,
        claim_text=claim_text,
        created_by=created_by,
    )
    for item in evidence:
        source_id = item["source_id"]
        document_id = document_ids[source_id]
        existing = db.execute(
            """SELECT 1 FROM claim_evidence
               WHERE claim_id=? AND source_id=? AND document_id=?
                 AND relation=? AND locator=?""",
            (claim_id, source_id, document_id, item.get("relation", "supports"), item["locator"]),
        ).fetchone()
        if existing is None:
            add_claim_evidence(
                db,
                claim_id=claim_id,
                source_id=source_id,
                document_id=document_id,
                relation=item.get("relation", "supports"),
                evidence_text=item["evidence_text"],
                locator=item["locator"],
            )
    return claim_id


def import_seed(database_path: str | Path | None = None, seed_path: str | Path = DEFAULT_SEED) -> dict[str, int]:
    seed = _load_json(Path(seed_path))
    schema = _load_json(CHARACTER_SCHEMA)
    Draft202012Validator.check_schema(schema)

    if seed.get("package_schema_version") != "1.0.0":
        raise ValueError("Unsupported seed package schema version")
    if seed.get("knowledge_schema_version") != "1.0.0":
        raise ValueError("Unsupported character knowledge schema version")
    characters = seed.get("characters")
    if not isinstance(characters, list) or not characters:
        raise ValueError("Seed package must contain character records")
    glyphs = [item.get("glyph") for item in characters]
    if len(glyphs) != len(set(glyphs)):
        raise ValueError("Seed package contains duplicate glyph records")
    if len(glyphs) != seed.get("scope", {}).get("included_glyph_count"):
        raise ValueError("Seed glyph count does not match the declared scope")

    db = open_knowledge_database(database_path)
    try:
        document_ids = _ensure_source_documents(db, seed["sources"])
        source_by_id = {item["source_id"]: item for item in seed["sources"]}
        contextual = seed.get("work_context", {})
        inserted_claims = 0
        changed_documents = 0

        for item in characters:
            glyph = item["glyph"]
            character_exists = db.execute(
                "SELECT 1 FROM characters WHERE glyph=?", (glyph,)
            ).fetchone()
            if character_exists is None:
                upsert_character(
                    db,
                    glyph=glyph,
                    script_profile="kaishu",
                    language="zh-Hans",
                    notes="Included in the Li Bai 静夜思 poem-body character knowledge seed; see the versioned JSON package.",
                )
            dictionary_source_id = item["dictionary_source_id"]
            dictionary_source = source_by_id[dictionary_source_id]
            claim_ids: list[int] = []

            lexical_id = _ensure_claim(
                db,
                subject_type="character",
                subject_id=glyph,
                predicate="modern_mandarin_reading_and_core_sense",
                claim_text=item["claim_text"],
                created_by="seed-importer",
                evidence=[{
                    "source_id": dictionary_source_id,
                    "locator": item["dictionary_locator"],
                    "evidence_text": item["claim_evidence"],
                }],
                document_ids=document_ids,
            )
            claim_ids.append(lexical_id)
            inserted_claims += 1

            extra_claims: list[dict[str, Any]] = []
            if glyph == "床":
                extra_claims.append({
                    "predicate": "poem_specific_referent_uncertainty",
                    "claim_text": "The referent of 床 in 静夜思 is not conclusively resolved by the consulted commentary; sleeping furniture is described as the common interpretation, while several alternatives are recorded.",
                    "source_id": contextual["commentary_source_id"],
                    "locator": "PDF p.19, note 2",
                    "evidence_text": "The commentary lists sleeping furniture, a well platform, a well railing, a loan for 窗, and a folding stool as proposed interpretations.",
                })
            if glyph == "明":
                extra_claims.append({
                    "predicate": "poem_textual_variant",
                    "claim_text": "A modern compilation of 静夜思 records 看月光 as a variant reading for 明月光 in the first line.",
                    "source_id": contextual["work_source_id"],
                    "locator": "汇编版",
                    "evidence_text": "The compilation explicitly records 看 as a variant for 明 in the first line.",
                })
            if glyph == "望":
                extra_claims.append({
                    "predicate": "poem_textual_variant",
                    "claim_text": "A modern compilation of 静夜思 records 望山月 as a variant of 望明月 in the third line.",
                    "source_id": contextual["work_source_id"],
                    "locator": "各版本",
                    "evidence_text": "The compilation lists textual witnesses with 望山月 as well as 望明月.",
                })
            if glyph == "思":
                extra_claims.append({
                    "predicate": "title_occurrence_cantonese_reading",
                    "claim_text": "The Hong Kong Education Bureau commentary records a Cantonese literary reading si3 for 思 in the poem title 靜夜思; this is distinct from the modern Mandarin reading of the body occurrence.",
                    "source_id": contextual["commentary_source_id"],
                    "locator": "PDF p.19, note 1",
                    "evidence_text": "The commentary explicitly notes a Cantonese literary reading si3 for 思 in the title.",
                })

            for extra in extra_claims:
                cid = _ensure_claim(
                    db,
                    subject_type="character",
                    subject_id=glyph,
                    predicate=extra["predicate"],
                    claim_text=extra["claim_text"],
                    created_by="seed-importer",
                    evidence=[{
                        "source_id": extra["source_id"],
                        "locator": extra["locator"],
                        "evidence_text": extra["evidence_text"],
                    }],
                    document_ids=document_ids,
                )
                claim_ids.append(cid)
                inserted_claims += 1

            readings = [{
                "language": "cmn-Hans",
                "reading": item["pinyin"],
                "reading_type": "modern Mandarin Hanyu Pinyin",
                "claim_ids": [lexical_id],
            }]
            if glyph == "思":
                title_reading_claim = next(
                    cid for cid in claim_ids
                    if db.execute("SELECT predicate FROM claims WHERE claim_id=?", (cid,)).fetchone()["predicate"]
                    == "title_occurrence_cantonese_reading"
                )
                readings.append({
                    "language": "yue-Hant",
                    "reading": "si3",
                    "reading_type": "Cantonese literary reading notation cited by the Education Bureau commentary",
                    "claim_ids": [title_reading_claim],
                })

            knowledge = {
                "identity": {
                    "glyph": glyph,
                    "unicode": item["codepoint"],
                    "language": "zh-Hans",
                    "character_family": "CJK unified ideograph",
                },
                "semantics": {
                    "senses": [{
                        "sense_id": f"zh-Hans:{item['codepoint']}:core",
                        "language": "zh-Hans",
                        "gloss": item["gloss_en"],
                        "definition": item["gloss_zh"],
                        "usage_domain": "modern Mandarin lexical reference",
                        "claim_ids": claim_ids,
                    }],
                    "semantic_notes": "A concise lexical starting point, not an exhaustive semantic inventory. Phrase-level interpretation may select or shift the relevant sense.",
                },
                "readings": readings,
                "structure": {
                    "character_form": "not_assessed",
                    "decomposition_ids": [],
                    "decompositions": [],
                    "structural_notes": "No component decomposition or etymology is asserted in this semantic seed.",
                },
                "script_forms": {
                    script: {
                        "status": "unknown",
                        "notes": "No script-specific calligraphic form evidence is included in this semantic seed.",
                    }
                    for script in SCRIPTS
                },
                "epistemic_status": {
                    "overall": "source_supported",
                    "limitations": list(seed.get("limitations", [])),
                    "conflicts": [item["context_note"]] if item.get("context_note") else [],
                    "review_notes": "Source-backed import only. Claims remain unreviewed; human review is required before promotion or validation.",
                },
                "evidence_refs": [
                    {
                        "claim_id": cid,
                        "source_id": evidence_source,
                        "document_id": document_ids[evidence_source],
                        "locator": locator,
                    }
                    for cid, evidence_source, locator in [
                        (lexical_id, dictionary_source_id, item["dictionary_locator"]),
                        *[
                            (cid, extra["source_id"], extra["locator"])
                            for cid, extra in zip(claim_ids[1:], extra_claims)
                        ],
                    ]
                ],
                "work_context": {
                    "work_title": contextual.get("title", "静夜思"),
                    "author": seed["scope"]["author"],
                    "occurrence_phrase": item["phrase"],
                    "text_version": contextual.get("text_version"),
                    "interpretation_scope": "Occurrence context is specific to this poem and does not redefine the character's general meaning.",
                    "textual_variants": [
                        variant for variant in contextual.get("textual_variants", [])
                        if glyph in variant.get("base_phrase", "") or glyph in variant.get("variant_phrase", "")
                    ],
                    "character_notes": [
                        note for note in contextual.get("interpretive_notes", [])
                        if note.get("glyph") == glyph
                    ],
                },
            }
            errors = list(Draft202012Validator(schema).iter_errors(knowledge))
            if errors:
                raise ValueError(f"Knowledge schema validation failed for {glyph}: {errors[0].message}")

            existing = get_character_knowledge(db, glyph=glyph)
            if existing is None:
                upsert_character_knowledge(
                    db,
                    glyph=glyph,
                    knowledge=knowledge,
                    knowledge_schema_version=seed["knowledge_schema_version"],
                    knowledge_status=seed["knowledge_status"],
                    actor="seed-importer",
                )
                changed_documents += 1
            elif (
                existing["knowledge_schema_version"] != seed["knowledge_schema_version"]
                or existing["knowledge_status"] != seed["knowledge_status"]
                or existing["knowledge"] != knowledge
            ):
                raise ValueError(
                    f"Existing knowledge document for {glyph} differs from this seed; "
                    "refusing to overwrite existing knowledge. Review and merge explicitly."
                )

        db.commit()
        return {
            "characters": len(characters),
            "sources": len(seed["sources"]),
            "claims_seen": inserted_claims,
            "documents_changed": changed_documents,
        }
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Import a reviewed-source character knowledge seed.")
    parser.add_argument("--database", type=Path, help="SQLite database path; defaults to the tracked Layer-1 database.")
    parser.add_argument("--seed", type=Path, default=DEFAULT_SEED, help="Versioned JSON seed package.")
    args = parser.parse_args()
    result = import_seed(args.database, args.seed)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
