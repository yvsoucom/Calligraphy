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
PACKAGE_SCHEMA_VERSION_V2 = "2.0.0"
IDS_OPERATORS = frozenset("⿰⿱⿴⿵⿶⿷⿸⿹⿺⿻⿳⿲")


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
    schema_version = package.get("schema_version")
    if schema_version not in {PACKAGE_SCHEMA_VERSION, PACKAGE_SCHEMA_VERSION_V2}:
        raise ValueError(
            f"schema_version must be {PACKAGE_SCHEMA_VERSION} or {PACKAGE_SCHEMA_VERSION_V2}"
        )
    is_v2 = schema_version == PACKAGE_SCHEMA_VERSION_V2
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

    decomposition_keys: set[tuple[str, str, str]] = set()
    for item in decompositions:
        if not isinstance(item, dict):
            raise ValueError("each decomposition must be an object")
        key = _required(item.get("record_id"), "decomposition.record_id")
        glyph = _required(item.get("glyph"), f"{key}.glyph")
        if len(glyph) != 1:
            raise ValueError(f"{key}.glyph must be exactly one Unicode code point")
        if glyph not in character_keys:
            raise ValueError(f"{key} must reference a character declared in this package")
        source_id, document_key = item.get("source_id"), item.get("document_key")
        if source_id not in source_ids_set:
            raise ValueError(f"{key} refers to an undeclared source_id")
        if document_key not in document_keys:
            raise ValueError(f"{key} refers to an unknown document_key")
        identity = (source_id, document_key, key)
        if identity in decomposition_keys:
            raise ValueError(f"duplicate decomposition source/document/record identity: {identity}")
        decomposition_keys.add(identity)
        _required(item.get("script_profile"), f"{key}.script_profile")
        _required(item.get("method"), f"{key}.method")
        if is_v2:
            _required(item.get("raw_expression"), f"{key}.raw_expression")
            tree = item.get("tree")
            if not isinstance(tree, list) or not tree:
                raise ValueError(f"{key}.tree must be a non-empty array")

            def validate_nodes(nodes: list[Any], path: str) -> None:
                if not nodes:
                    raise ValueError(f"{path} must not be empty")
                for index, node in enumerate(nodes, 1):
                    if not isinstance(node, dict):
                        raise ValueError(f"{path}[{index}] must be an object")
                    node_type = node.get("node_type")
                    if node_type not in {"component", "operator", "unknown"}:
                        raise ValueError(f"{path}[{index}] has invalid node_type")
                    if node_type == "component":
                        part_glyph = _required(node.get("glyph"), f"{path}[{index}].glyph")
                        if len(part_glyph) != 1:
                            raise ValueError(f"{path}[{index}].glyph must be one Unicode code point")
                    elif node_type == "operator":
                        operator = _required(node.get("operator_glyph"), f"{path}[{index}].operator_glyph")
                        if operator not in IDS_OPERATORS:
                            raise ValueError(f"{path}[{index}] has invalid IDS operator {operator!r}")
                        children = node.get("children")
                        if not isinstance(children, list) or len(children) < 2:
                            raise ValueError(f"{path}[{index}] IDS operator requires at least two children")
                    children = node.get("children", [])
                    if not isinstance(children, list):
                        raise ValueError(f"{path}[{index}].children must be an array")
                    if children:
                        validate_nodes(children, f"{path}[{index}].children")
                    if node.get("position") is not None:
                        _required(node.get("position"), f"{path}[{index}].position")
                    if node.get("raw_token") is not None:
                        _required(node.get("raw_token"), f"{path}[{index}].raw_token")

            validate_nodes(tree, f"{key}.tree")
            evidence = item.get("evidence")
            if not isinstance(evidence, list) or not evidence:
                raise ValueError(f"{key}.evidence must be a non-empty array")
            for index, evidence_item in enumerate(evidence, 1):
                if not isinstance(evidence_item, dict):
                    raise ValueError(f"{key}.evidence[{index}] must be an object")
                if evidence_item.get("document_key", document_key) not in document_keys:
                    raise ValueError(f"{key}.evidence[{index}] refers to an unknown document_key")
                if evidence_item.get("source_id", source_id) not in source_ids_set:
                    raise ValueError(f"{key}.evidence[{index}] refers to an undeclared source_id")
                if evidence_item.get("relation") not in {"supports", "contradicts", "context"}:
                    raise ValueError(f"{key}.evidence[{index}] has an invalid relation")
                _required(evidence_item.get("evidence_text"), f"{key}.evidence[{index}].evidence_text")
                _required(evidence_item.get("locator"), f"{key}.evidence[{index}].locator")
        else:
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
            "decompositions": decompositions, "schema_version": schema_version}




def _decomposition_payload_sha256(
    item: dict[str, Any], documents_by_key: dict[str, dict[str, Any]],
) -> str:
    """Hash a record using stable source-document identity, not package-local aliases."""
    def document_identity(key: str) -> dict[str, Any]:
        document = documents_by_key[key]
        return {field: document.get(field) for field in
                ("source_id", "url", "retrieved_at", "content_sha256")}

    payload = {key: value for key, value in item.items() if key not in {"document_key", "evidence"}}
    payload["document_identity"] = document_identity(item["document_key"])
    if "evidence" in item:
        normalized_evidence = []
        for evidence in item["evidence"]:
            row = {key: value for key, value in evidence.items()
                   if key not in {"document_key", "source_id"}}
            row["source_id"] = evidence.get("source_id", item["source_id"])
            evidence_key = evidence.get("document_key", item["document_key"])
            row["document_identity"] = document_identity(evidence_key)
            normalized_evidence.append(row)
        payload["evidence"] = normalized_evidence
    return _sha256(payload)



def _prepare_decomposition_nodes(
    db: sqlite3.Connection, nodes: list[dict[str, Any]], *,
    source_id: str, script_profile: str,
) -> list[dict[str, Any]]:
    prepared: list[dict[str, Any]] = []
    for node in nodes:
        node_type = node.get("node_type", "component")
        result = {key: value for key, value in node.items()
                  if key not in {"children", "glyph", "operator_glyph", "node_type", "metadata"}}
        metadata = dict(node.get("metadata", {}))
        for extra_key, extra_value in node.items():
            if extra_key not in {"children", "glyph", "operator_glyph", "node_type",
                                 "metadata", "sequence", "role", "position", "raw_token"}:
                metadata[extra_key] = extra_value
        result["metadata"] = metadata
        result["node_type"] = node_type
        if node_type == "component":
            glyph = _required(node.get("glyph"), "component glyph")
            if len(glyph) != 1:
                raise ValueError("component glyph must be one Unicode code point")
            component_id = f"GF.COMP.U+{ord(glyph):04X}"
            existing = db.execute(
                "SELECT glyph FROM components WHERE component_id=?", (component_id,)
            ).fetchone()
            if existing and existing["glyph"] != glyph:
                raise ValueError(f"component identity collision for {component_id}")
            upsert_component(
                db, component_id=component_id, glyph=glyph,
                description="Compatibility mirror for an unreviewed source decomposition component",
                metadata={"source_id": source_id, "candidate_only": True},
            )
            entity_digest = hashlib.sha256((source_id + chr(0) + glyph).encode("utf-8")).hexdigest()[:20]
            form_digest = hashlib.sha256(
                (source_id + chr(0) + script_profile + chr(0) + glyph).encode("utf-8")
            ).hexdigest()[:20]
            entity_id, form_id = "source-component:" + entity_digest, "source-component-form:" + form_digest
            upsert_component_entity(
                db, component_entity_id=entity_id, canonical_label=glyph,
                source_id=source_id, identity_status="candidate",
                metadata={"origin": "trusted_decomposition_candidate", "script_profile": script_profile},
            )
            upsert_component_form(
                db, component_form_id=form_id, component_entity_id=entity_id,
                glyph=glyph, script_profile=script_profile,
                form_kind="decomposition_candidate_form", form_status="candidate",
                metadata={"source_id": source_id},
            )
            result.update({"glyph": glyph, "component_entity_id": entity_id, "component_form_id": form_id})
        elif node_type == "operator":
            result["operator_glyph"] = _required(node.get("operator_glyph"), "operator_glyph")
        children = node.get("children", [])
        if children:
            result["children"] = _prepare_decomposition_nodes(
                db, children, source_id=source_id, script_profile=script_profile
            )
        prepared.append(result)
    return prepared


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
                """SELECT title,url,publisher,source_type,license,rights_status,rights_notes
                   FROM sources WHERE source_id=?""", (sid,)
            ).fetchone()
            expected_source = (
                source["title"], source["url"], source.get("publisher"),
                source.get("source_type", "trusted_reference"), source.get("license"),
                source.get("rights_status", "unknown"), source.get("rights_notes"),
            )
            if existing_source:
                actual_source = tuple(existing_source[key] for key in
                    ("title", "url", "publisher", "source_type", "license", "rights_status", "rights_notes"))
                if actual_source != expected_source:
                    raise ValueError(f"source_id {sid} already exists with changed source metadata")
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

        counts["skipped_decompositions"] = 0
        for item in normalized["decompositions"]:
            source_id = item["source_id"]
            document_id = document_rows[item["document_key"]]
            external_record_id = item["record_id"]
            documents_by_key = {doc["document_key"]: doc for doc in normalized["documents"]}
            payload_sha = _decomposition_payload_sha256(item, documents_by_key)
            existing_identity = db.execute(
                """SELECT payload_sha256 FROM trusted_import_decomposition_records
                   WHERE source_id=? AND document_id=? AND external_record_id=?""",
                (source_id, document_id, external_record_id),
            ).fetchone()
            if existing_identity:
                if existing_identity["payload_sha256"] != payload_sha:
                    raise ValueError(
                        "decomposition identity already exists with changed payload: "
                        f"{source_id}/{document_id}/{external_record_id}"
                    )
                counts["skipped_decompositions"] += 1
                continue
            if normalized["schema_version"] == PACKAGE_SCHEMA_VERSION_V2:
                raw_nodes = item["tree"]
                notes = item.get("notes")
                evidence_items = item["evidence"]
            else:
                raw_nodes = [{**part, "node_type": part.get("node_type", "component")}
                             for part in item["parts"]]
                notes = item.get("notes")
                evidence_items = [{
                    "source_id": source_id, "document_key": item["document_key"],
                    "relation": item.get("relation", "supports"),
                    "evidence_text": item["evidence_text"], "locator": item["locator"],
                }]
            enriched_nodes = _prepare_decomposition_nodes(
                db, raw_nodes, source_id=source_id, script_profile=item["script_profile"]
            )
            decomposition_id = add_decomposition_candidate(
                db, glyph=item["glyph"], script_profile=item["script_profile"],
                parts=enriched_nodes, source_ids=[source_id], method=item["method"],
                notes=notes, created_by=normalized["imported_by"],
            )
            if normalized["schema_version"] == PACKAGE_SCHEMA_VERSION_V2:
                db.execute(
                    """UPDATE character_decompositions
                       SET raw_expression=?,script_scope_json=? WHERE decomposition_id=?""",
                    (item["raw_expression"], _canonical(item.get("script_scope", {})), decomposition_id),
                )
            for evidence in evidence_items:
                evidence_source = evidence.get("source_id", source_id)
                evidence_document_id = document_rows[evidence.get("document_key", item["document_key"])]
                add_decomposition_evidence(
                    db, decomposition_id=decomposition_id, source_id=evidence_source,
                    evidence_text=evidence["evidence_text"], locator=evidence["locator"],
                    relation=evidence.get("relation", "supports"),
                    document_id=evidence_document_id,
                )
                counts["decomposition_evidence"] += 1
            db.execute(
                """INSERT INTO trusted_import_decomposition_records
                   (batch_id,source_id,document_id,external_record_id,decomposition_id,
                    payload_sha256,created_at) VALUES(?,?,?,?,?,?,?)""",
                (batch_id, source_id, document_id, external_record_id,
                 decomposition_id, payload_sha, imported_at),
            )
            def node_counts(nodes):
                component_total, node_total = 0, 0
                for node in nodes:
                    child_components, child_nodes = node_counts(node.get("children", []))
                    component_total += (1 if node["node_type"] == "component" else 0) + child_components
                    node_total += 1 + child_nodes
                return component_total, node_total
            component_count, node_count = node_counts(enriched_nodes)
            counts["decompositions"] += 1
            counts["decomposition_parts"] += node_count
            counts["component_entities"] += component_count
            counts["component_forms"] += component_count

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



def preview_trusted_package(
    package: dict[str, Any], *, database_path: str | Path | None = None,
) -> dict[str, Any]:
    """Validate and compare a package against an existing schema-v6 database without writes."""
    normalized = validate_package(package)
    target = Path(database_path) if database_path is not None else DEFAULT_DATABASE_PATH
    uri = "file:" + target.resolve().as_posix() + "?mode=ro"
    db = sqlite3.connect(uri, uri=True)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA query_only=ON")
        version_row = db.execute("SELECT MAX(version) AS version FROM schema_migrations").fetchone()
        schema_version = version_row["version"] if version_row else None
        if schema_version is None or schema_version < 6:
            return {"status": "schema_upgrade_required", "database_schema_version": schema_version,
                    "required_schema_version": 6, "would_import_decompositions": len(normalized["decompositions"]),
                    "conflicts": []}
        conflicts, existing, new_records = [], 0, 0
        doc_ids: dict[str, int] = {}
        for source in normalized["sources"]:
            row = db.execute(
                """SELECT title,url,publisher,source_type,license,rights_status,rights_notes
                   FROM sources WHERE source_id=?""", (source["source_id"],)
            ).fetchone()
            expected_source = (
                source["title"], source["url"], source.get("publisher"),
                source.get("source_type", "trusted_reference"), source.get("license"),
                source.get("rights_status", "unknown"), source.get("rights_notes"),
            )
            if row and tuple(row[key] for key in
                ("title", "url", "publisher", "source_type", "license", "rights_status", "rights_notes")
            ) != expected_source:
                conflicts.append({"type": "source_identity", "source_id": source["source_id"]})
        for document in normalized["documents"]:
            row = db.execute(
                """SELECT document_id,content_sha256,title,excerpt,locator,metadata_json
                   FROM source_documents WHERE source_id=? AND url=? AND retrieved_at=?""",
                (document["source_id"], document["url"], document["retrieved_at"]),
            ).fetchone()
            if row:
                expected = (document.get("content_sha256"), document.get("title"),
                            document.get("excerpt"), document.get("locator"),
                            _canonical(document.get("metadata", {})))
                actual = tuple(row[k] for k in
                    ("content_sha256", "title", "excerpt", "locator", "metadata_json"))
                if actual != expected:
                    conflicts.append({"type": "document_provenance", "document_key": document["document_key"]})
                doc_ids[document["document_key"]] = int(row["document_id"])
        for item in normalized["decompositions"]:
            document_id = doc_ids.get(item["document_key"])
            if document_id is None:
                new_records += 1
                continue
            row = db.execute(
                """SELECT payload_sha256 FROM trusted_import_decomposition_records
                   WHERE source_id=? AND document_id=? AND external_record_id=?""",
                (item["source_id"], document_id, item["record_id"]),
            ).fetchone()
            if row:
                documents_by_key = {doc["document_key"]: doc for doc in normalized["documents"]}
                if row["payload_sha256"] != _decomposition_payload_sha256(item, documents_by_key):
                    conflicts.append({"type": "changed_record_payload", "source_id": item["source_id"],
                                      "document_id": document_id, "record_id": item["record_id"]})
                else:
                    existing += 1
            else:
                new_records += 1
        return {"status": "conflicts" if conflicts else "preview_ready",
                "database_schema_version": schema_version,
                "decompositions_already_present": existing,
                "decompositions_to_add": new_records,
                "conflicts": conflicts,
                "claim_status": "unreviewed", "layer2_promotion": False}
    finally:
        db.close()


def _main() -> None:
    parser = argparse.ArgumentParser(description="Import source-assessed Layer-1 knowledge as unreviewed claims.")
    parser.add_argument("input", type=Path, help="Trusted knowledge package JSON")
    parser.add_argument("--database", type=Path, default=DEFAULT_DATABASE_PATH)
    parser.add_argument("--preview", action="store_true",
                        help="Validate and compare without writing or migrating the database")
    args = parser.parse_args()
    if args.preview:
        with args.input.open("r", encoding="utf-8") as stream:
            result = preview_trusted_package(json.load(stream), database_path=args.database)
    else:
        result = import_trusted_json_file(args.input, database_path=args.database)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    _main()
