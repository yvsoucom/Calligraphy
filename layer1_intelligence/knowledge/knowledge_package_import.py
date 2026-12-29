"""Candidate-first importer for standalone Layer-1 schema v6.

Source declarations and documents always enter as candidates. Package-supplied
trust assessments are retained verbatim in import provenance but are never
written to source_assessments or used to promote a source/document.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
from typing import Any

from .knowledge_store_clean_v6 import (
    DEFAULT_DATABASE_PATH, initialize_clean_database, connect_clean_database,
)

PACKAGE_SCHEMA_VERSIONS = {"1.0.0", "2.0.0"}
IDS_OPERATORS = frozenset("⿰⿱⿴⿵⿶⿷⿸⿹⿺⿻⿳⿲")
IMPORTER_NAME = "knowledge_package_import"
IMPORTER_VERSION = "0.1.0"


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def required(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} is required")
    return value.strip()


def validate_package(package: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(package, dict):
        raise ValueError("package root must be an object")
    version = package.get("schema_version")
    if version not in PACKAGE_SCHEMA_VERSIONS:
        raise ValueError(f"unsupported package schema_version: {version!r}")
    required(package.get("imported_by"), "imported_by")
    array_names = (
        "sources", "documents", "claims", "characters", "character_forms",
        "component_registry_entries", "decompositions",
    )
    data = {key: package.get(key, []) for key in array_names}
    if not all(isinstance(value, list) for value in data.values()):
        raise ValueError("all package record collections must be arrays")
    if not data["sources"] or not data["documents"]:
        raise ValueError("at least one source and document are required")

    source_ids = set()
    for source in data["sources"]:
        sid = required(source.get("source_id"), "source_id")
        if sid in source_ids:
            raise ValueError(f"duplicate source_id: {sid}")
        source_ids.add(sid)
        required(source.get("title"), f"{sid}.title")
        url = required(source.get("url"), f"{sid}.url")
        if not url.startswith(("https://", "http://")):
            raise ValueError(f"{sid}.url must be HTTP(S)")

    docs = {}
    for doc in data["documents"]:
        key = required(doc.get("document_key"), "document_key")
        if key in docs:
            raise ValueError(f"duplicate document_key: {key}")
        if doc.get("source_id") not in source_ids:
            raise ValueError(f"{key} refers to an undeclared source")
        url = required(doc.get("url"), f"{key}.url")
        if not url.startswith(("https://", "http://")):
            raise ValueError(f"{key}.url must be HTTP(S)")
        timestamp = required(doc.get("retrieved_at"), f"{key}.retrieved_at")
        datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        sha = doc.get("content_sha256")
        if sha is not None and (
            not isinstance(sha, str) or len(sha) != 64
            or any(ch not in "0123456789abcdefABCDEF" for ch in sha)
        ):
            raise ValueError(f"{key}.content_sha256 must be a SHA-256 hex digest")
        docs[key] = doc

    chars = set()
    for item in data["characters"]:
        glyph = required(item.get("glyph"), "character.glyph")
        if len(glyph) != 1:
            raise ValueError("character glyph must be exactly one Unicode code point")
        if glyph in chars:
            raise ValueError(f"duplicate character glyph: {glyph}")
        if item.get("document_key") not in docs:
            raise ValueError(f"character {glyph} references an unknown document")
        chars.add(glyph)

    for item in data["character_forms"]:
        glyph = required(item.get("glyph"), "character_form.glyph")
        if glyph not in chars:
            raise ValueError(f"character form {glyph} has no package character")
        if item.get("character_form_type") not in {"independent", "compound"}:
            raise ValueError(f"invalid character form class for {glyph}")
        if item.get("evidence_status") not in {"provisional", "verified"}:
            raise ValueError(f"invalid character form evidence status for {glyph}")
        srcs = item.get("source_ids")
        if not isinstance(srcs, list) or not srcs or any(x not in source_ids for x in srcs):
            raise ValueError(f"character form {glyph} must name declared source_ids")
        required(item.get("rationale"), f"{glyph}.rationale")

    component_ids = set()
    for item in data["component_registry_entries"]:
        cid = required(item.get("component_id"), "component_id")
        if cid in component_ids:
            raise ValueError(f"duplicate component_id: {cid}")
        component_ids.add(cid)
        required(item.get("glyph"), f"{cid}.glyph")
        required(item.get("script_profile"), f"{cid}.script_profile")
        required(item.get("registry_status"), f"{cid}.registry_status")
        required(item.get("registry_version"), f"{cid}.registry_version")
        if item.get("source_id") not in source_ids or item.get("document_key") not in docs:
            raise ValueError(f"{cid} has an invalid source/document reference")

    claim_ids = set()
    for claim in data["claims"]:
        rid = required(claim.get("record_id"), "claim.record_id")
        if rid in claim_ids:
            raise ValueError(f"duplicate claim record_id: {rid}")
        claim_ids.add(rid)
        for field in ("subject_type", "subject_id", "predicate", "claim_text"):
            required(claim.get(field), f"{rid}.{field}")
        evidence = claim.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            raise ValueError(f"{rid} must have evidence")
        for ev in evidence:
            if ev.get("document_key") not in docs:
                raise ValueError(f"{rid} evidence references an unknown document")
            if ev.get("relation") not in {"supports", "contradicts", "context"}:
                raise ValueError(f"{rid} evidence has invalid relation")
            required(ev.get("evidence_text"), f"{rid}.evidence_text")
            required(ev.get("locator"), f"{rid}.locator")

    decomposition_ids = set()
    for item in data["decompositions"]:
        rid = required(item.get("record_id"), "decomposition.record_id")
        if rid in decomposition_ids:
            raise ValueError(f"duplicate decomposition record_id: {rid}")
        decomposition_ids.add(rid)
        glyph = required(item.get("glyph"), f"{rid}.glyph")
        if len(glyph) != 1 or glyph not in chars:
            raise ValueError(f"{rid} must reference a package character")
        if item.get("source_id") not in source_ids or item.get("document_key") not in docs:
            raise ValueError(f"{rid} has invalid source/document reference")
        required(item.get("script_profile"), f"{rid}.script_profile")
        required(item.get("method"), f"{rid}.method")
        if version == "1.0.0":
            parts = item.get("parts")
            if not isinstance(parts, list) or not parts:
                raise ValueError(f"{rid}.parts must be a non-empty array")
            for part in parts:
                pg = required(part.get("glyph"), f"{rid}.part.glyph")
                if len(pg) != 1:
                    raise ValueError(f"{rid} component glyph must be one code point")
            required(item.get("evidence_text"), f"{rid}.evidence_text")
            required(item.get("locator"), f"{rid}.locator")
        else:
            tree = item.get("tree")
            if not isinstance(tree, list) or not tree:
                raise ValueError(f"{rid}.tree must be non-empty")
            required(item.get("raw_expression"), f"{rid}.raw_expression")
            def walk(nodes: list[dict[str, Any]]) -> None:
                for node in nodes:
                    kind = node.get("node_type")
                    if kind not in {"component", "operator", "unknown"}:
                        raise ValueError(f"{rid}: invalid IDS node type")
                    if kind == "component" and len(required(node.get("glyph"), "component glyph")) != 1:
                        raise ValueError(f"{rid}: component glyph must be one code point")
                    if kind == "operator":
                        op = required(node.get("operator_glyph"), "operator glyph")
                        if op not in IDS_OPERATORS or len(node.get("children", [])) < 2:
                            raise ValueError(f"{rid}: invalid IDS operator node")
                    children = node.get("children", [])
                    if not isinstance(children, list):
                        raise ValueError(f"{rid}: children must be an array")
                    walk(children)
            walk(tree)
            if not isinstance(item.get("evidence"), list) or not item["evidence"]:
                raise ValueError(f"{rid} requires evidence")
    data["schema_version"] = version
    return data


def preview_package(package: dict[str, Any]) -> dict[str, Any]:
    data = validate_package(package)
    return {
        "status": "valid_preview_only",
        "batch_id": package.get("batch_id"),
        "schema_version": package["schema_version"],
        "counts": {key: len(value) for key, value in data.items() if isinstance(value, list)},
        "source_lifecycle": "candidate",
        "document_lifecycle": "candidate",
        "automatic_source_assessments": 0,
    }


def _insert_mapping(
    db: sqlite3.Connection, *, batch_id: str, record_type: str,
    namespace: str, external_id: str, local_id: str, payload: Any,
    source_id: str | None = None, document_id: int | None = None,
) -> None:
    payload_sha = digest(payload)
    prior = db.execute(
        """SELECT payload_sha256,local_record_id FROM import_record_map
           WHERE record_type=? AND external_namespace=? AND external_record_id=?
           ORDER BY record_id LIMIT 1""",
        (record_type, namespace, external_id),
    ).fetchone()
    if prior and (prior["payload_sha256"] != payload_sha or prior["local_record_id"] != local_id):
        raise ValueError(
            f"changed-payload conflict for {record_type}:{namespace}:{external_id}; "
            "use a new external identity/version rather than overwriting provenance"
        )
    exists = db.execute(
        """SELECT 1 FROM import_record_map WHERE batch_id=? AND record_type=?
           AND external_namespace=? AND external_record_id=?""",
        (batch_id, record_type, namespace, external_id),
    ).fetchone()
    if exists:
        return
    db.execute(
        """INSERT INTO import_record_map
           (batch_id,record_type,external_namespace,external_record_id,local_record_id,
            source_id,document_id,payload_sha256,payload_json,created_at)
           VALUES(?,?,?,?,?,?,?,?,?,?)""",
        (batch_id, record_type, namespace, external_id, local_id, source_id,
         document_id, payload_sha, canonical(payload), now()),
    )


def _source(db: sqlite3.Connection, item: dict[str, Any]) -> str:
    sid = item["source_id"]
    existing = db.execute("SELECT url FROM sources WHERE source_id=?", (sid,)).fetchone()
    if existing:
        if existing["url"] != item["url"]:
            raise ValueError(f"source_id {sid} already has a different URL")
        return sid
    metadata = {
        "source_declaration": item,
        "supplied_trust_assessment": item.get("trust_assessment"),
        "trust_assessment_disposition": "retained_as_unreviewed_source_metadata_not_applied",
    }
    db.execute(
        """INSERT INTO sources
           (source_id,title,url,publisher,source_type,license,rights_status,rights_notes,
            review_status,metadata_json,created_at,updated_at)
           VALUES(?,?,?,?,?,?,?,?,'candidate',?,?,?)""",
        (sid, item["title"], item["url"], item.get("publisher"),
         item.get("source_type", "unspecified"), item.get("license"),
         item.get("rights_status", "unknown"), item.get("rights_notes"),
         canonical(metadata), now(), now()),
    )
    return sid


def _document(db: sqlite3.Connection, item: dict[str, Any]) -> int:
    sid = item["source_id"]
    metadata = canonical(item.get("metadata", {}))
    row = db.execute(
        """SELECT document_id,content_sha256,title,excerpt,locator,metadata_json
           FROM source_documents WHERE source_id=? AND url=? AND retrieved_at=?""",
        (sid, item["url"], item["retrieved_at"]),
    ).fetchone()
    expected = (
        item.get("content_sha256"), item.get("title"), item.get("excerpt"),
        item.get("locator"), metadata,
    )
    if row:
        actual = tuple(row[k] for k in
                       ("content_sha256", "title", "excerpt", "locator", "metadata_json"))
        if actual != expected:
            raise ValueError(
                f"document identity collision for {item['document_key']}; "
                "same source/url/retrieval timestamp has different payload"
            )
        return int(row["document_id"])
    cur = db.execute(
        """INSERT INTO source_documents
           (source_id,url,title,retrieved_at,content_sha256,excerpt,locator,metadata_json,review_status)
           VALUES(?,?,?,?,?,?,?,?, 'candidate')""",
        (sid, item["url"], item.get("title"), item["retrieved_at"],
         item.get("content_sha256"), item.get("excerpt"), item.get("locator"), metadata),
    )
    return int(cur.lastrowid)


def _character(db: sqlite3.Connection, item: dict[str, Any]) -> str:
    glyph = item["glyph"]
    row = db.execute("SELECT codepoint FROM characters WHERE glyph=?", (glyph,)).fetchone()
    codepoint = f"U+{ord(glyph):04X}"
    if row and row["codepoint"] != codepoint:
        raise ValueError(f"character identity mismatch for {glyph}")
    if not row:
        db.execute(
            """INSERT INTO characters(glyph,codepoint,script_profile,language,notes,created_at,updated_at)
               VALUES(?,?,?,?,?,?,?)""",
            (glyph, codepoint, item.get("script_profile"), item.get("language"),
             None, now(), now()),
        )
    # Source-specific notes stay in import_record_map.payload_json, never overwrite identity.
    return glyph


def _component_entity_form(
    db: sqlite3.Connection, *, source_id: str, glyph: str, script_profile: str,
    label: str | None = None, origin: str = "decomposition_candidate",
) -> tuple[str, str]:
    entity_hash = hashlib.sha256((source_id + "\0" + glyph).encode("utf-8")).hexdigest()[:20]
    form_hash = hashlib.sha256(
        (source_id + "\0" + script_profile + "\0" + glyph).encode("utf-8")
    ).hexdigest()[:20]
    entity_id = "source-component:" + entity_hash
    form_id = "source-component-form:" + form_hash
    timestamp = now()
    db.execute(
        """INSERT OR IGNORE INTO component_entities
           (component_entity_id,canonical_label,component_type,taxonomy_concept_id,source_id,
            identity_status,metadata_json,created_at,updated_at)
           VALUES(?,?,'component','cwsr.work.character.component.unit',?,'candidate',?,?,?)""",
        (entity_id, label or glyph, source_id,
         canonical({"origin": origin}), timestamp, timestamp),
    )
    db.execute(
        """INSERT OR IGNORE INTO component_forms
           (component_form_id,component_entity_id,glyph,script_profile,form_kind,form_status,
            metadata_json,created_at,updated_at)
           VALUES(?,?,?,?, 'source_component_form','candidate',?,?,?)""",
        (form_id, entity_id, glyph, script_profile,
         canonical({"source_id": source_id}), timestamp, timestamp),
    )
    return entity_id, form_id


def _registry_entry(
    db: sqlite3.Connection, item: dict[str, Any], document_id: int,
) -> str:
    cid = item["component_id"]
    entity_id = "registry:" + cid
    form_id = "registry-form:" + cid
    ts = now()
    db.execute(
        """INSERT OR IGNORE INTO component_entities
           (component_entity_id,canonical_label,component_type,taxonomy_concept_id,source_id,
            identity_status,metadata_json,created_at,updated_at)
           VALUES(?,?,'component','cwsr.work.character.component.unit',?,'candidate',?,?,?)""",
        (entity_id, item.get("label") or item["glyph"], item["source_id"],
         canonical({"source_component_id": cid}), ts, ts),
    )
    db.execute(
        """INSERT OR IGNORE INTO component_forms
           (component_form_id,component_entity_id,glyph,script_profile,form_kind,form_status,
            metadata_json,created_at,updated_at)
           VALUES(?,?,?,?, 'registry_form','candidate',?,?,?)""",
        (form_id, entity_id, item["glyph"], item["script_profile"],
         canonical(item.get("metadata", {})), ts, ts),
    )
    existing = db.execute(
        "SELECT source_id,document_id,glyph,script_profile FROM component_registry_entries WHERE component_id=?",
        (cid,),
    ).fetchone()
    expected = (item["source_id"], document_id, item["glyph"], item["script_profile"])
    if existing:
        actual = tuple(existing[k] for k in ("source_id", "document_id", "glyph", "script_profile"))
        if actual != expected:
            raise ValueError(f"component registry identity collision: {cid}")
    else:
        db.execute(
            """INSERT INTO component_registry_entries
               (component_id,glyph,script_profile,label,role,registry_status,source_id,document_id,
                registry_version,metadata_json,component_entity_id,component_form_id,created_at,updated_at)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (cid, item["glyph"], item["script_profile"], item.get("label"), item.get("role"),
             item["registry_status"], item["source_id"], document_id, item["registry_version"],
             canonical(item.get("metadata", {})), entity_id, form_id, ts, ts),
        )
    return cid


def _insert_part_tree(
    db: sqlite3.Connection, decomposition_id: int, nodes: list[dict[str, Any]],
    *, source_id: str, script_profile: str, parent_id: int | None = None,
) -> list[dict[str, Any]]:
    snapshot = []
    for seq, node in enumerate(nodes, 1):
        kind = node.get("node_type", "component")
        glyph = node.get("glyph") if kind == "component" else None
        operator = node.get("operator_glyph") if kind == "operator" else None
        entity_id = form_id = None
        if kind == "component" and glyph:
            entity_id, form_id = _component_entity_form(
                db, source_id=source_id, glyph=glyph, script_profile=script_profile,
            )
        taxonomy = (
            "cwsr.work.character.structure.ids_topological_operator" if kind == "operator"
            else "cwsr.work.character.component.unit" if kind == "component" else None
        )
        metadata = dict(node.get("metadata", {}))
        for key, value in node.items():
            if key not in {"node_type", "glyph", "operator_glyph", "children", "metadata",
                           "sequence", "role", "position", "raw_token"}:
                metadata[key] = value
        cur = db.execute(
            """INSERT INTO character_decomposition_parts
               (decomposition_id,parent_part_id,sequence,node_type,component_entity_id,
                component_form_id,taxonomy_concept_id,component_glyph,operator_glyph,role,
                position,raw_token,metadata_json)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (decomposition_id, parent_id, int(node.get("sequence", seq)), kind,
             entity_id, form_id, taxonomy, glyph, operator,
             node.get("role", "structural_component"), node.get("position"),
             node.get("raw_token"), canonical(metadata)),
        )
        part_id = int(cur.lastrowid)
        row = {
            "node_type": kind, "glyph": glyph, "operator_glyph": operator,
            "sequence": int(node.get("sequence", seq)), "role": node.get("role"),
            "position": node.get("position"), "raw_token": node.get("raw_token"),
            "metadata": metadata,
        }
        children = node.get("children", [])
        if children:
            row["children"] = _insert_part_tree(
                db, decomposition_id, children, source_id=source_id,
                script_profile=script_profile, parent_id=part_id,
            )
        snapshot.append(row)
    return snapshot


def _decomposition(
    db: sqlite3.Connection, item: dict[str, Any], document_ids: dict[str, int],
    version: str, batch_id: str,
) -> int:
    source_id = item["source_id"]
    document_id = document_ids[item["document_key"]]
    payload = dict(item)
    payload_sha = digest(payload)
    old = db.execute(
        """SELECT decomposition_id,payload_sha256 FROM import_decomposition_records
           WHERE source_id=? AND document_id=? AND external_record_id=?""",
        (source_id, document_id, item["record_id"]),
    ).fetchone()
    if old:
        if old["payload_sha256"] != payload_sha:
            raise ValueError(
                f"changed decomposition payload: {source_id}/{item['record_id']}"
            )
        return int(old["decomposition_id"])

    tree = item.get("tree") if version == "2.0.0" else [
        {"node_type": "component", **part} for part in item["parts"]
    ]
    raw_expression = item.get("raw_expression")
    ts = now()
    cur = db.execute(
        """INSERT INTO character_decompositions
           (glyph,script_profile,status,method,notes,parts_json,source_ids_json,created_by,
            created_at,raw_expression,script_scope_json)
           VALUES(?,?, 'candidate',?,?,?,?,?,?,?,?)""",
        (item["glyph"], item["script_profile"], item["method"], item.get("notes"),
         "[]", canonical([source_id]), "knowledge_package_import", ts,
         raw_expression, canonical(item.get("script_scope", {}))),
    )
    decomposition_id = int(cur.lastrowid)
    snapshot = _insert_part_tree(
        db, decomposition_id, tree, source_id=source_id,
        script_profile=item["script_profile"],
    )
    db.execute(
        "UPDATE character_decompositions SET parts_json=? WHERE decomposition_id=?",
        (canonical(snapshot), decomposition_id),
    )

    if version == "1.0.0":
        evidence_rows = [{
            "source_id": source_id, "document_key": item["document_key"],
            "relation": "supports", "evidence_text": item["evidence_text"],
            "locator": item["locator"],
        }]
    else:
        evidence_rows = item["evidence"]
    for ev in evidence_rows:
        ev_source = ev.get("source_id", source_id)
        ev_doc = document_ids[ev.get("document_key", item["document_key"])]
        db.execute(
            """INSERT INTO decomposition_evidence
               (decomposition_id,source_id,document_id,relation,evidence_text,locator,created_at)
               VALUES(?,?,?,?,?,?,?)""",
            (decomposition_id, ev_source, ev_doc, ev["relation"],
             ev["evidence_text"], ev["locator"], now()),
        )
    db.execute(
        """INSERT INTO import_decomposition_records
           (batch_id,source_id,document_id,external_record_id,decomposition_id,
            payload_sha256,payload_json,created_at)
           VALUES(?,?,?,?,?,?,?,?)""",
        (batch_id, source_id, document_id, item["record_id"], decomposition_id,
         payload_sha, canonical(payload), now()),
    )
    return decomposition_id


def import_package(
    package: dict[str, Any], *, database_path: str | Path = DEFAULT_DATABASE_PATH,
) -> dict[str, Any]:
    data = validate_package(package)
    package_sha = digest(package)
    batch_id = package.get("batch_id") or "package-" + package_sha[:24]
    imported_at = now()
    db = connect_clean_database(database_path)
    try:
        old = db.execute(
            "SELECT batch_id,counts_json FROM import_batches WHERE package_sha256=?",
            (package_sha,),
        ).fetchone()
        if old:
            return {"status": "already_imported", "batch_id": old["batch_id"],
                    "counts": json.loads(old["counts_json"])}
        collision = db.execute("SELECT package_sha256 FROM import_batches WHERE batch_id=?",
                               (batch_id,)).fetchone()
        if collision:
            raise ValueError("batch_id already exists with a different package payload")
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            """INSERT INTO import_batches
               (batch_id,package_sha256,package_schema_version,importer_name,importer_version,
                imported_by,imported_at,counts_json)
               VALUES(?,?,?,?,?,?,?,?)""",
            (batch_id, package_sha, package["schema_version"], IMPORTER_NAME,
             IMPORTER_VERSION, package["imported_by"], imported_at,
             canonical({key: len(value) for key, value in data.items()})),
        )
        source_declarations = {x["source_id"]: x for x in data["sources"]}
        source_ids = {}
        for item in data["sources"]:
            sid = _source(db, item)
            source_ids[sid] = sid
            _insert_mapping(
                db, batch_id=batch_id, record_type="source",
                namespace="package:" + batch_id, external_id=sid, local_id=sid,
                payload=item, source_id=sid,
            )

        document_ids = {}
        docs_by_key = {x["document_key"]: x for x in data["documents"]}
        for item in data["documents"]:
            did = _document(db, item)
            document_ids[item["document_key"]] = did
            _insert_mapping(
                db, batch_id=batch_id, record_type="document",
                namespace=item["source_id"], external_id=item["document_key"],
                local_id=str(did), payload=item, source_id=item["source_id"],
                document_id=did,
            )

        for item in data["characters"]:
            glyph = _character(db, item)
            doc = docs_by_key[item["document_key"]]
            _insert_mapping(
                db, batch_id=batch_id, record_type="character",
                namespace=doc["source_id"], external_id=glyph, local_id=glyph,
                payload=item, source_id=doc["source_id"],
                document_id=document_ids[item["document_key"]],
            )

        for item in data["character_forms"]:
            source_namespace = ",".join(sorted(item["source_ids"]))
            taxonomy = (
                "cwsr.work.character.structure.single_component"
                if item["character_form_type"] == "independent"
                else "cwsr.work.character.structure.compound_character"
            )
            cur = db.execute(
                """INSERT INTO character_form_assessments
                   (glyph,character_form_type,evidence_status,review_required,rationale,
                    source_ids_json,reviewer,created_at,taxonomy_concept_id)
                   VALUES(?,?,?,?,?,?,?,?,?)""",
                (item["glyph"], item["character_form_type"], item["evidence_status"],
                 int(item["evidence_status"] != "verified"), item["rationale"],
                 canonical(item["source_ids"]), item.get("reviewer"), now(), taxonomy),
            )
            assessment_id = str(cur.lastrowid)
            _insert_mapping(
                db, batch_id=batch_id, record_type="character_form",
                namespace=source_namespace, external_id=item["glyph"],
                local_id=assessment_id, payload=item,
                source_id=item["source_ids"][0],
            )

        for item in data["component_registry_entries"]:
            did = document_ids[item["document_key"]]
            cid = _registry_entry(db, item, did)
            _insert_mapping(
                db, batch_id=batch_id, record_type="component_registry_entry",
                namespace=item["source_id"], external_id=cid, local_id=cid,
                payload=item, source_id=item["source_id"], document_id=did,
            )

        for item in data["claims"]:
            evidence_docs = [docs_by_key[e["document_key"]] for e in item["evidence"]]
            claim_source = evidence_docs[0]["source_id"]
            cur = db.execute(
                """INSERT INTO claims
                   (subject_type,subject_id,predicate,claim_text,status,created_by,created_at,updated_at)
                   VALUES(?,?,?,?,'unreviewed',?,?,?)""",
                (item["subject_type"], item["subject_id"], item["predicate"],
                 item["claim_text"], item.get("created_by"), now(), now()),
            )
            claim_id = int(cur.lastrowid)
            for ev in item["evidence"]:
                doc_id = document_ids[ev["document_key"]]
                ev_source = docs_by_key[ev["document_key"]]["source_id"]
                db.execute(
                    """INSERT INTO claim_evidence
                       (claim_id,source_id,document_id,relation,evidence_text,locator,created_at)
                       VALUES(?,?,?,?,?,?,?)""",
                    (claim_id, ev_source, doc_id, ev["relation"],
                     ev["evidence_text"], ev["locator"], now()),
                )
            _insert_mapping(
                db, batch_id=batch_id, record_type="claim",
                namespace=claim_source, external_id=item["record_id"],
                local_id=str(claim_id), payload=item, source_id=claim_source,
            )

        for item in data["decompositions"]:
            _decomposition(db, item, document_ids, data["schema_version"], batch_id)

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
        }
        db.commit()
        return {"status": "imported", "batch_id": batch_id, "counts": counts}
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def import_package_file(path: str | Path, *, database_path: str | Path) -> dict[str, Any]:
    package = json.loads(Path(path).read_text(encoding="utf-8"))
    return import_package(package, database_path=database_path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--database", type=Path, default=DEFAULT_DATABASE_PATH)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    package = json.loads(args.package.read_text(encoding="utf-8"))
    result = preview_package(package) if args.preview else import_package(
        package, database_path=args.database
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
