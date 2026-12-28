"""Import curated, source-assessed Layer-1 knowledge packages into SQLite.

A trusted source assessment is not the same as an approved factual claim.
Every imported claim remains unreviewed until a separate reviewer decision.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
from typing import Any

from .knowledge_store import (
    DEFAULT_DATABASE_PATH,
    add_claim,
    add_claim_evidence,
    open_knowledge_database,
    upsert_source,
    upsert_character,
    record_character_form_assessment,
    add_decomposition_candidate,
    add_decomposition_evidence,
    upsert_component,
    upsert_component_entity,
    upsert_component_form,
)

PACKAGE_SCHEMA_VERSION = "1.0.0"


def _required(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} is required")
    return value.strip()


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha256(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _timestamp(value: Any, label: str) -> str:
    result = _required(value, label)
    try:
        datetime.fromisoformat(result.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{label} must be an ISO-8601 timestamp") from exc
    return result


def validate_package(package: dict[str, Any]) -> dict[str, Any]:
    """Validate the whole package before any records are written."""
    if not isinstance(package, dict):
        raise ValueError("package root must be a JSON object")
    if package.get("schema_version") != PACKAGE_SCHEMA_VERSION:
        raise ValueError(f"schema_version must be {PACKAGE_SCHEMA_VERSION}")
    imported_by = _required(package.get("imported_by"), "imported_by")
    sources = package.get("sources")
    documents = package.get("documents")
    claims = package.get("claims")
    characters = package.get("characters", [])
    character_forms = package.get("character_forms", [])
    component_entries = package.get("component_registry_entries", [])
    decompositions = package.get("decompositions", [])
    if not all(isinstance(x, list) for x in (sources, documents, claims, characters, character_forms, component_entries, decompositions)):
        raise ValueError("sources, documents, claims, characters, character_forms, component_registry_entries and decompositions must be arrays")
    if not sources or not documents or not claims:
        raise ValueError("trusted import requires at least one source, document and claim")

    source_ids: set[str] = set()
    for source in sources:
        if not isinstance(source, dict):
            raise ValueError("each source must be an object")
        sid = _required(source.get("source_id"), "source_id")
        if sid in source_ids:
            raise ValueError(f"duplicate source_id: {sid}")
        source_ids.add(sid)
        _required(source.get("title"), f"{sid}.title")
        url = _required(source.get("url"), f"{sid}.url")
        if not url.startswith(("https://", "http://")):
            raise ValueError(f"{sid}.url must use HTTP or HTTPS")
        assessment = source.get("trust_assessment")
        if not isinstance(assessment, dict) or assessment.get("status") != "trusted":
            raise ValueError(f"{sid} must carry an explicit trust_assessment.status='trusted'")
        _required(assessment.get("basis"), f"{sid}.trust_assessment.basis")
        _required(assessment.get("assessed_by"), f"{sid}.trust_assessment.assessed_by")
        _timestamp(assessment.get("assessed_at"), f"{sid}.trust_assessment.assessed_at")
        scope = assessment.get("scope")
        if not isinstance(scope, (dict, list)) or not scope:
            raise ValueError(f"{sid}.trust_assessment.scope must be a non-empty object or array")

    document_keys: set[str] = set()
    for document in documents:
        if not isinstance(document, dict):
            raise ValueError("each document must be an object")
        key = _required(document.get("document_key"), "document_key")
        if key in document_keys:
            raise ValueError(f"duplicate document_key: {key}")
        document_keys.add(key)
        if document.get("source_id") not in source_ids:
            raise ValueError(f"{key} refers to a source not declared in this package")
        url = _required(document.get("url"), f"{key}.url")
        if not url.startswith(("https://", "http://")):
            raise ValueError(f"{key}.url must use HTTP or HTTPS")
        _timestamp(document.get("retrieved_at"), f"{key}.retrieved_at")
        digest = document.get("content_sha256")
        if digest is not None and (not isinstance(digest, str) or len(digest) != 64
                                   or any(c not in "0123456789abcdefABCDEF" for c in digest)):
            raise ValueError(f"{key}.content_sha256 must be a 64-character SHA-256 hex digest")
        if not isinstance(document.get("metadata", {}), dict):
            raise ValueError(f"{key}.metadata must be an object")

    source_ids_set = source_ids
    character_keys: set[str] = set()
    for item in characters:
        if not isinstance(item, dict):
            raise ValueError("each character must be an object")
        glyph = _required(item.get("glyph"), "character.glyph")
        if len(glyph) != 1:
            raise ValueError("character.glyph must be exactly one Unicode code point")
        if glyph in character_keys:
            raise ValueError(f"duplicate character glyph: {glyph}")
        character_keys.add(glyph)
        if item.get("document_key") not in document_keys:
            raise ValueError(f"character {glyph} refers to an unknown document_key")

    form_keys: set[str] = set()
    for item in character_forms:
        if not isinstance(item, dict):
            raise ValueError("each character_form must be an object")
        glyph = _required(item.get("glyph"), "character_form.glyph")
        if glyph not in character_keys:
            raise ValueError(f"character_form {glyph} must reference a character in this package")
        if item.get("character_form_type") not in {"independent", "compound"}:
            raise ValueError(f"character_form {glyph} has invalid binary class")
        if item.get("evidence_status") not in {"provisional", "verified"}:
            raise ValueError(f"character_form {glyph} has invalid evidence_status")
        source_ids = item.get("source_ids")
        if not isinstance(source_ids, list) or not source_ids or any(s not in source_ids_set for s in source_ids):
            raise ValueError(f"character_form {glyph} must reference declared sources")
        if glyph in form_keys:
            raise ValueError(f"duplicate character_form glyph: {glyph}")
        form_keys.add(glyph)
        _required(item.get("rationale"), f"character_form {glyph}.rationale")

    component_keys: set[str] = set()
    for item in component_entries:
        if not isinstance(item, dict):
            raise ValueError("each component_registry_entry must be an object")
        cid = _required(item.get("component_id"), "component_registry_entry.component_id")
        if cid in component_keys:
            raise ValueError(f"duplicate component_id: {cid}")
        component_keys.add(cid)
        _required(item.get("glyph"), f"{cid}.glyph")
        _required(item.get("script_profile"), f"{cid}.script_profile")
        _required(item.get("registry_status"), f"{cid}.registry_status")
        if item.get("source_id") not in source_ids_set:
            raise ValueError(f"{cid} refers to an undeclared source_id")
        if item.get("document_key") not in document_keys:
            raise ValueError(f"{cid} refers to an unknown document_key")
        _required(item.get("registry_version"), f"{cid}.registry_version")

    decomposition_keys: set[str] = set()
    for item in decompositions:
        if not isinstance(item, dict):
            raise ValueError("each decomposition must be an object")
        key = _required(item.get("record_id"), "decomposition.record_id")
        if key in decomposition_keys:
            raise ValueError(f"duplicate decomposition record_id: {key}")
        decomposition_keys.add(key)
        glyph = _required(item.get("glyph"), f"{key}.glyph")
        if len(glyph) != 1:
            raise ValueError(f"{key}.glyph must be exactly one Unicode code point")
        if glyph not in character_keys:
            raise ValueError(f"{key} must reference a character declared in this package")
        _required(item.get("script_profile"), f"{key}.script_profile")
        _required(item.get("method"), f"{key}.method")
        parts = item.get("parts")
        if not isinstance(parts, list) or not parts:
            raise ValueError(f"{key}.parts must be a non-empty array")
        for part in parts:
            if not isinstance(part, dict):
                raise ValueError(f"{key}.parts entries must be objects")
            part_glyph = _required(part.get("glyph"), f"{key}.part.glyph")
            if len(part_glyph) != 1:
                raise ValueError(f"{key}.part.glyph must be exactly one Unicode code point")
            if part.get("position") is not None:
                _required(part.get("position"), f"{key}.part.position")
        if item.get("source_id") not in source_ids_set:
            raise ValueError(f"{key} refers to an undeclared source_id")
        if item.get("document_key") not in document_keys:
            raise ValueError(f"{key} refers to an unknown document_key")
        _required(item.get("evidence_text"), f"{key}.evidence_text")
        _required(item.get("locator"), f"{key}.locator")

    claim_keys: set[str] = set()
    for claim in claims:
        if not isinstance(claim, dict):
            raise ValueError("each claim must be an object")
        key = _required(claim.get("record_id"), "claim.record_id")
        if key in claim_keys:
            raise ValueError(f"duplicate claim record_id: {key}")
        claim_keys.add(key)
        for field in ("subject_type", "subject_id", "predicate", "claim_text"):
            _required(claim.get(field), f"{key}.{field}")
        evidence = claim.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            raise ValueError(f"{key} must include at least one evidence record")
        for item in evidence:
            if not isinstance(item, dict):
                raise ValueError(f"{key} evidence entries must be objects")
            if item.get("document_key") not in document_keys:
                raise ValueError(f"{key} evidence refers to an unknown document_key")
            if item.get("relation") not in {"supports", "contradicts", "context"}:
                raise ValueError(f"{key} evidence relation must be supports, contradicts or context")
            _required(item.get("evidence_text"), f"{key}.evidence_text")
            _required(item.get("locator"), f"{key}.locator")

    return {"imported_by": imported_by, "sources": sources,
            "documents": documents, "claims": claims,
            "characters": characters, "character_forms": character_forms,
            "component_registry_entries": component_entries,
            "decompositions": decompositions}


def import_trusted_package(
    package: dict[str, Any], *, database_path: str | Path | None = None,
) -> dict[str, Any]:
    """Import source-assessed records atomically; claims always remain unreviewed."""
    normalized = validate_package(package)
    package_sha = _sha256(package)
    batch_id = str(package.get("batch_id") or f"trusted-{package_sha[:24]}")
    imported_at = datetime.now(timezone.utc).isoformat()
    db = open_knowledge_database(database_path)
    try:
        existing = db.execute(
            "SELECT batch_id,counts_json FROM trusted_import_batches WHERE package_sha256=?",
            (package_sha,),
        ).fetchone()
        if existing:
            return {"status": "already_imported", "batch_id": existing["batch_id"],
                    "counts": json.loads(existing["counts_json"])}
        collision = db.execute(
            "SELECT package_sha256 FROM trusted_import_batches WHERE batch_id=?", (batch_id,)
        ).fetchone()
        if collision:
            raise ValueError("batch_id already exists with a different package payload")

        db.execute("BEGIN IMMEDIATE")
        source_rows: dict[str, int] = {}
        document_rows: dict[str, int] = {}
        for source in normalized["sources"]:
            sid = source["source_id"]
            existing_source = db.execute(
                "SELECT url FROM sources WHERE source_id=?", (sid,)
            ).fetchone()
            if existing_source and existing_source["url"] != source["url"]:
                raise ValueError(f"source_id {sid} already exists with a different canonical URL")
            upsert_source(
                db, source_id=sid, title=source["title"], url=source["url"],
                publisher=source.get("publisher"), source_type=source.get("source_type", "trusted_reference"),
                license=source.get("license"), rights_status=source.get("rights_status", "unknown"),
                rights_notes=source.get("rights_notes"),
            )
            assessment = source["trust_assessment"]
            db.execute(
                """INSERT INTO source_assessments
                   (source_id,trust_status,assessment_basis,assessed_by,assessed_at,scope_json,metadata_json)
                   VALUES(?,?,?,?,?,?,?)""",
                (sid, "trusted", assessment["basis"], assessment["assessed_by"],
                 assessment["assessed_at"], _canonical(assessment.get("scope", {})),
                 _canonical(assessment.get("metadata", {}))),
            )
            source_rows[sid] = sid

        for document in normalized["documents"]:
            key = document["document_key"]
            sid = document["source_id"]
            existing_doc = db.execute(
                """SELECT document_id,content_sha256,title,excerpt,locator,metadata_json
                   FROM source_documents WHERE source_id=? AND url=? AND retrieved_at=?""",
                (sid, document["url"], document["retrieved_at"]),
            ).fetchone()
            digest = document.get("content_sha256")
            if existing_doc:
                expected_metadata = _canonical(document.get("metadata", {}))
                if (existing_doc["content_sha256"] != digest
                        or existing_doc["title"] != document.get("title")
                        or existing_doc["excerpt"] != document.get("excerpt")
                        or existing_doc["locator"] != document.get("locator")
                        or existing_doc["metadata_json"] != expected_metadata):
                    raise ValueError(f"{key} collides with an existing document having different provenance")
                doc_id = int(existing_doc["document_id"])
            else:
                cur = db.execute(
                    """INSERT INTO source_documents
                       (source_id,url,title,retrieved_at,content_sha256,excerpt,locator,metadata_json)
                       VALUES(?,?,?,?,?,?,?,?)""",
                    (sid, document["url"], document.get("title"), document["retrieved_at"],
                     digest, document.get("excerpt"), document.get("locator"),
                     _canonical(document.get("metadata", {}))),
                )
                doc_id = int(cur.lastrowid)
            document_rows[key] = doc_id

        counts = {"sources": len(source_rows), "documents": len(document_rows),
                  "claims": len(normalized["claims"]), "claim_evidence": 0,
                  "characters": 0, "character_forms": 0,
                  "component_registry_entries": 0, "component_entities": 0, "component_forms": 0,
                  "decompositions": 0, "decomposition_parts": 0, "decomposition_evidence": 0}
        db.execute(
            "INSERT INTO trusted_import_batches VALUES(?,?,?,?,?)",
            (batch_id, package_sha, normalized["imported_by"], imported_at, _canonical(counts)),
        )
        for source in normalized["sources"]:
            db.execute(
                """INSERT INTO trusted_import_records
                   (batch_id,record_type,external_id,local_id,payload_sha256)
                   VALUES(?,?,?,?,?)""",
                (batch_id, "source", source["source_id"], source["source_id"], _sha256(source)),
            )
        for document in normalized["documents"]:
            db.execute(
                """INSERT INTO trusted_import_records
                   (batch_id,record_type,external_id,local_id,payload_sha256)
                   VALUES(?,?,?,?,?)""",
                (batch_id, "document", document["document_key"],
                 str(document_rows[document["document_key"]]), _sha256(document)),
            )
        for character in normalized["characters"]:
            glyph = character["glyph"]
            upsert_character(
                db, glyph=glyph, script_profile=character.get("script_profile"),
                language=character.get("language"), notes=character.get("notes"),
            )
            db.execute(
                """INSERT INTO trusted_import_entity_records
                   (batch_id,record_type,external_id,local_id,payload_sha256)
                   VALUES(?,?,?,?,?)""",
                (batch_id, "character", glyph, glyph, _sha256(character)),
            )
            counts["characters"] += 1

        for form in normalized["character_forms"]:
            glyph = form["glyph"]
            record_character_form_assessment(
                db, glyph=glyph, character_form_type=form["character_form_type"],
                evidence_status=form["evidence_status"], rationale=form["rationale"],
                source_ids=form["source_ids"], reviewer=form.get("reviewer"),
            )
            db.execute(
                """INSERT INTO trusted_import_entity_records
                   (batch_id,record_type,external_id,local_id,payload_sha256)
                   VALUES(?,?,?,?,?)""",
                (batch_id, "character_form", glyph, glyph, _sha256(form)),
            )
            counts["character_forms"] += 1

        for component in normalized["component_registry_entries"]:
            cid = component["component_id"]
            doc_id = document_rows[component["document_key"]]
            now = imported_at
            existing_component = db.execute(
                "SELECT glyph,script_profile,source_id,document_id,registry_version FROM component_registry_entries WHERE component_id=?",
                (cid,),
            ).fetchone()
            expected = (component["glyph"], component["script_profile"],
                        component["source_id"], doc_id, component["registry_version"])
            if existing_component:
                actual = tuple(existing_component[k] for k in
                               ("glyph", "script_profile", "source_id", "document_id", "registry_version"))
                if actual != expected:
                    raise ValueError(f"component_id {cid} already exists with different registry identity")
            else:
                db.execute(
                    """INSERT INTO component_registry_entries
                       (component_id,glyph,script_profile,label,role,registry_status,
                        source_id,document_id,registry_version,metadata_json,created_at,updated_at)
                       VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (cid, component["glyph"], component["script_profile"],
                     component.get("label"), component.get("role"),
                     component["registry_status"], component["source_id"], doc_id,
                     component["registry_version"], _canonical(component.get("metadata", {})),
                     now, now),
                )
            registry_entity_id = 'registry:' + cid
            registry_form_id = 'registry-form:' + cid
            upsert_component_entity(
                db, component_entity_id=registry_entity_id, canonical_label=component['glyph'],
                source_id=component['source_id'], identity_status='candidate',
                metadata={'registry_component_id': cid, 'registry_version': component['registry_version']},
            )
            upsert_component_form(
                db, component_form_id=registry_form_id, component_entity_id=registry_entity_id,
                glyph=component['glyph'], script_profile=component['script_profile'],
                form_kind='registry_form', form_status=component['registry_status'],
                metadata={'source_id': component['source_id'], 'document_id': doc_id},
            )
            db.execute('UPDATE component_registry_entries SET component_entity_id=?,component_form_id=? WHERE component_id=?',
                       (registry_entity_id, registry_form_id, cid))
            db.execute(
                """INSERT INTO trusted_import_entity_records
                   (batch_id,record_type,external_id,local_id,payload_sha256)
                   VALUES(?,?,?,?,?)""",
                (batch_id, "component_registry_entry", cid, cid, _sha256(component)),
            )
            counts["component_registry_entries"] += 1
            counts["component_entities"] += 1
            counts["component_forms"] += 1

        for item in normalized["decompositions"]:
            source_id = item["source_id"]
            enriched_parts = []
            for part in item["parts"]:
                part_glyph = part["glyph"]
                # Keep the old components table as a compatibility mirror.
                component_id = f"GF.COMP.U+{ord(part_glyph):04X}"
                existing_part = db.execute("SELECT glyph FROM components WHERE component_id=?", (component_id,)).fetchone()
                if existing_part and existing_part["glyph"] != part_glyph:
                    raise ValueError(f"component identity collision for {component_id}")
                upsert_component(db, component_id=component_id, glyph=part_glyph,
                    description="Legacy compatibility mirror for a source-backed candidate component",
                    metadata={"source_id": source_id, "candidate_only": True})
                entity_digest = hashlib.sha256((source_id + chr(0) + part_glyph).encode("utf-8")).hexdigest()[:20]
                form_digest = hashlib.sha256((source_id + chr(0) + item["script_profile"] + chr(0) + part_glyph).encode("utf-8")).hexdigest()[:20]
                entity_id = "source-component:" + entity_digest
                form_id = "source-component-form:" + form_digest
                upsert_component_entity(db, component_entity_id=entity_id, canonical_label=part_glyph,
                    source_id=source_id, identity_status="candidate",
                    metadata={"origin": "trusted_decomposition_candidate", "script_profile": item["script_profile"]})
                upsert_component_form(db, component_form_id=form_id, component_entity_id=entity_id,
                    glyph=part_glyph, script_profile=item["script_profile"],
                    form_kind="decomposition_candidate_form", form_status="candidate",
                    metadata={"source_id": source_id})
                enriched_parts.append({**part, "component_entity_id": entity_id, "component_form_id": form_id})
            decomposition_id = add_decomposition_candidate(db, glyph=item["glyph"],
                script_profile=item["script_profile"], parts=enriched_parts, source_ids=[source_id],
                method=item["method"], notes=item.get("notes"), created_by=normalized["imported_by"])
            add_decomposition_evidence(db, decomposition_id=decomposition_id, source_id=source_id,
                evidence_text=item["evidence_text"], locator=item["locator"],
                relation=item.get("relation", "supports"))
            counts["decompositions"] += 1
            counts["decomposition_parts"] += len(enriched_parts)
            counts["component_entities"] += len({p["component_entity_id"] for p in enriched_parts})
            counts["component_forms"] += len(enriched_parts)
            counts["decomposition_evidence"] += 1
        for claim in normalized["claims"]:
            claim_id = add_claim(
                db, subject_type=claim["subject_type"], subject_id=claim["subject_id"],
                predicate=claim["predicate"], claim_text=claim["claim_text"],
                created_by=claim.get("created_by") or normalized["imported_by"],
            )
            counts["claim_evidence"] += len(claim["evidence"])
            for evidence in claim["evidence"]:
                add_claim_evidence(
                    db, claim_id=claim_id, document_id=document_rows[evidence["document_key"]],
                    relation=evidence["relation"], evidence_text=evidence["evidence_text"],
                    locator=evidence["locator"],
                )
            db.execute(
                """INSERT INTO trusted_import_records
                   (batch_id,record_type,external_id,local_id,payload_sha256)
                   VALUES(?,?,?,?,?)""",
                (batch_id, "claim", claim["record_id"], str(claim_id), _sha256(claim)),
            )
        db.execute("UPDATE trusted_import_batches SET counts_json=? WHERE batch_id=?",
                   (_canonical(counts), batch_id))
        db.commit()
        return {"status": "imported", "batch_id": batch_id, "counts": counts,
                "claim_status": "unreviewed", "layer2_promotion": False}
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def import_trusted_json_file(path: str | Path, *, database_path: str | Path | None = None) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as stream:
        package = json.load(stream)
    return import_trusted_package(package, database_path=database_path)


def _main() -> None:
    parser = argparse.ArgumentParser(description="Import source-assessed Layer-1 knowledge as unreviewed claims.")
    parser.add_argument("input", type=Path, help="Trusted knowledge package JSON")
    parser.add_argument("--database", type=Path, default=DEFAULT_DATABASE_PATH)
    args = parser.parse_args()
    result = import_trusted_json_file(args.input, database_path=args.database)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    _main()
