"""Local SQLite working knowledge store for Layer 1.
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
from typing import Any, Iterable

DEFAULT_DATABASE_PATH = Path(__file__).resolve().parents[2] / "data" / "layer1_intelligence" / "knowledge.sqlite3"
SCHEMA_VERSION = 3


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def _required(value: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} is required")
    return value.strip()


def connect_database(path: str | Path | None = None) -> sqlite3.Connection:
    target = Path(path) if path is not None else DEFAULT_DATABASE_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(target), timeout=30)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA busy_timeout=30000")
    db.execute("PRAGMA journal_mode=WAL")
    return db


def initialize_database(db: sqlite3.Connection) -> None:
    """Apply additive schema migrations; never delete existing knowledge."""
    db.executescript("""
    CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS sources(
      source_id TEXT PRIMARY KEY, title TEXT NOT NULL, url TEXT NOT NULL UNIQUE,
      publisher TEXT, source_type TEXT NOT NULL DEFAULT 'unspecified', license TEXT,
      rights_status TEXT NOT NULL DEFAULT 'unknown', rights_notes TEXT,
      created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS source_documents(
      document_id INTEGER PRIMARY KEY, source_id TEXT NOT NULL REFERENCES sources(source_id),
      url TEXT NOT NULL, title TEXT, retrieved_at TEXT NOT NULL, content_sha256 TEXT,
      excerpt TEXT, locator TEXT, metadata_json TEXT NOT NULL DEFAULT '{}',
      UNIQUE(source_id,url,retrieved_at));
    CREATE TABLE IF NOT EXISTS characters(
      glyph TEXT PRIMARY KEY CHECK(length(glyph)=1), codepoint TEXT NOT NULL,
      script_profile TEXT, language TEXT, notes TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS components(
      component_id TEXT PRIMARY KEY, glyph TEXT NOT NULL UNIQUE CHECK(length(glyph)=1),
      description TEXT, metadata_json TEXT NOT NULL DEFAULT '{}',
      created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS character_form_assessments(
      assessment_id INTEGER PRIMARY KEY, glyph TEXT NOT NULL REFERENCES characters(glyph),
      character_form_type TEXT NOT NULL CHECK(character_form_type IN ('independent','compound')),
      evidence_status TEXT NOT NULL CHECK(evidence_status IN ('provisional','verified')),
      review_required INTEGER NOT NULL CHECK(review_required IN (0,1)),
      rationale TEXT NOT NULL, source_ids_json TEXT NOT NULL DEFAULT '[]',
      reviewer TEXT, created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS character_decompositions(
      decomposition_id INTEGER PRIMARY KEY, glyph TEXT NOT NULL REFERENCES characters(glyph),
      script_profile TEXT NOT NULL,
      status TEXT NOT NULL CHECK(status IN ('candidate','approved','rejected','needs_review')),
      method TEXT NOT NULL, notes TEXT, parts_json TEXT NOT NULL,
      source_ids_json TEXT NOT NULL DEFAULT '[]', created_by TEXT, created_at TEXT NOT NULL,
      reviewed_by TEXT, reviewed_at TEXT, review_rationale TEXT);
    CREATE TABLE IF NOT EXISTS decomposition_evidence(
      evidence_id INTEGER PRIMARY KEY, decomposition_id INTEGER NOT NULL REFERENCES character_decompositions(decomposition_id),
      source_id TEXT NOT NULL REFERENCES sources(source_id),
      relation TEXT NOT NULL CHECK(relation IN ('supports','contradicts','context')),
      evidence_text TEXT NOT NULL, locator TEXT NOT NULL, created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS research_runs(
      run_id INTEGER PRIMARY KEY, provider TEXT, status TEXT NOT NULL,
      started_at TEXT NOT NULL, finished_at TEXT NOT NULL, request_count INTEGER NOT NULL DEFAULT 0,
      candidate_count INTEGER NOT NULL DEFAULT 0, metadata_json TEXT NOT NULL DEFAULT '{}');
    CREATE TABLE IF NOT EXISTS research_candidates(
      candidate_row_id INTEGER PRIMARY KEY, run_id INTEGER NOT NULL REFERENCES research_runs(run_id),
      external_candidate_id TEXT, source_id TEXT NOT NULL REFERENCES sources(source_id),
      task_id TEXT, target_task_ids_json TEXT NOT NULL DEFAULT '[]', scope TEXT, node_id TEXT,
      domain TEXT, query_text TEXT, snippet TEXT,
      review_status TEXT NOT NULL DEFAULT 'discovered_unreviewed'
        CHECK(review_status IN ('discovered_unreviewed','reviewed','rejected')),
      candidate_json TEXT NOT NULL, created_at TEXT NOT NULL,
      UNIQUE(run_id,external_candidate_id,source_id));
    CREATE TABLE IF NOT EXISTS claims(
      claim_id INTEGER PRIMARY KEY, subject_type TEXT NOT NULL, subject_id TEXT NOT NULL,
      predicate TEXT NOT NULL, claim_text TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'unreviewed'
        CHECK(status IN ('unreviewed','approved','rejected','needs_review')),
      created_by TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS claim_evidence(
      evidence_id INTEGER PRIMARY KEY, claim_id INTEGER NOT NULL REFERENCES claims(claim_id),
      source_id TEXT REFERENCES sources(source_id), document_id INTEGER REFERENCES source_documents(document_id),
      relation TEXT NOT NULL CHECK(relation IN ('supports','contradicts','context')),
      evidence_text TEXT NOT NULL, locator TEXT NOT NULL, created_at TEXT NOT NULL,
      CHECK(source_id IS NOT NULL OR document_id IS NOT NULL));
    CREATE TABLE IF NOT EXISTS review_decisions(
      decision_id INTEGER PRIMARY KEY, target_type TEXT NOT NULL CHECK(target_type IN ('claim','decomposition')),
      target_id INTEGER NOT NULL, decision TEXT NOT NULL CHECK(decision IN ('approve','reject','needs_review')),
      reviewer TEXT NOT NULL, rationale TEXT NOT NULL, decided_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS knowledge_revisions(
      revision_id INTEGER PRIMARY KEY, entity_type TEXT NOT NULL, entity_id TEXT NOT NULL,
      operation TEXT NOT NULL, actor TEXT, before_json TEXT, after_json TEXT, created_at TEXT NOT NULL);
    CREATE INDEX IF NOT EXISTS idx_research_candidates_status ON research_candidates(review_status);
    CREATE INDEX IF NOT EXISTS idx_research_candidates_node ON research_candidates(node_id);
    CREATE INDEX IF NOT EXISTS idx_claims_status ON claims(status);
    CREATE INDEX IF NOT EXISTS idx_decompositions_scope ON character_decompositions(glyph,script_profile);
    CREATE TABLE IF NOT EXISTS source_assessments(
      assessment_id INTEGER PRIMARY KEY, source_id TEXT NOT NULL REFERENCES sources(source_id),
      trust_status TEXT NOT NULL CHECK(trust_status IN ('trusted','provisional','rejected')),
      assessment_basis TEXT NOT NULL, assessed_by TEXT NOT NULL, assessed_at TEXT NOT NULL,
      scope_json TEXT NOT NULL DEFAULT '{}', metadata_json TEXT NOT NULL DEFAULT '{}');
    CREATE INDEX IF NOT EXISTS idx_source_assessments_source ON source_assessments(source_id,assessed_at);
    CREATE TABLE IF NOT EXISTS trusted_import_batches(
      batch_id TEXT PRIMARY KEY, package_sha256 TEXT NOT NULL UNIQUE,
      imported_by TEXT NOT NULL, imported_at TEXT NOT NULL, counts_json TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS trusted_import_records(
      record_id INTEGER PRIMARY KEY, batch_id TEXT NOT NULL REFERENCES trusted_import_batches(batch_id),
      record_type TEXT NOT NULL CHECK(record_type IN ('source','document','claim')),
      external_id TEXT NOT NULL, local_id TEXT NOT NULL, payload_sha256 TEXT NOT NULL,
      UNIQUE(batch_id,record_type,external_id));
    CREATE TABLE IF NOT EXISTS component_registry_entries(
      component_id TEXT PRIMARY KEY, glyph TEXT NOT NULL, script_profile TEXT NOT NULL,
      label TEXT, role TEXT, registry_status TEXT NOT NULL,
      source_id TEXT NOT NULL REFERENCES sources(source_id),
      document_id INTEGER NOT NULL REFERENCES source_documents(document_id),
      registry_version TEXT NOT NULL, metadata_json TEXT NOT NULL DEFAULT '{}',
      created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE INDEX IF NOT EXISTS idx_component_registry_glyph
      ON component_registry_entries(glyph,script_profile);
    CREATE TABLE IF NOT EXISTS trusted_import_entity_records(
      record_id INTEGER PRIMARY KEY, batch_id TEXT NOT NULL REFERENCES trusted_import_batches(batch_id),
      record_type TEXT NOT NULL CHECK(record_type IN ('character','character_form','component_registry_entry')),
      external_id TEXT NOT NULL, local_id TEXT NOT NULL, payload_sha256 TEXT NOT NULL,
      UNIQUE(batch_id,record_type,external_id));
    """)
    if db.execute("SELECT 1 FROM schema_migrations WHERE version=?", (SCHEMA_VERSION,)).fetchone() is None:
        db.execute("INSERT INTO schema_migrations VALUES(?,?)", (SCHEMA_VERSION,_now()))
    db.commit()


def open_knowledge_database(path: str | Path | None = None) -> sqlite3.Connection:
    db = connect_database(path)
    initialize_database(db)
    return db


def upsert_source(db: sqlite3.Connection, *, source_id: str, title: str, url: str,
                  publisher: str | None = None, source_type: str = "unspecified",
                  license: str | None = None, rights_status: str = "unknown",
                  rights_notes: str | None = None) -> None:
    source_id,title,url = (_required(source_id,"source_id"),_required(title,"title"),_required(url,"url"))
    if not url.startswith(("http://","https://")):
        raise ValueError("source URL must use HTTP or HTTPS")
    now = _now()
    db.execute("""INSERT INTO sources VALUES(?,?,?,?,?,?,?,?,?,?)
      ON CONFLICT(source_id) DO UPDATE SET title=excluded.title,url=excluded.url,
      publisher=excluded.publisher,source_type=excluded.source_type,license=excluded.license,
      rights_status=excluded.rights_status,rights_notes=excluded.rights_notes,updated_at=excluded.updated_at""",
      (source_id,title,url,publisher,source_type,license,rights_status,rights_notes,now,now))


def upsert_character(db: sqlite3.Connection, *, glyph: str, script_profile: str | None = None,
                     language: str | None = None, notes: str | None = None) -> None:
    glyph = _required(glyph,"glyph")
    if len(glyph) != 1:
        raise ValueError("glyph must be exactly one Unicode code point")
    now = _now()
    db.execute("""INSERT INTO characters VALUES(?,?,?,?,?,?,?)
      ON CONFLICT(glyph) DO UPDATE SET codepoint=excluded.codepoint,
      script_profile=COALESCE(excluded.script_profile,characters.script_profile),
      language=COALESCE(excluded.language,characters.language),
      notes=COALESCE(excluded.notes,characters.notes),updated_at=excluded.updated_at""",
      (glyph,f"U+{ord(glyph):04X}",script_profile,language,notes,now,now))


def upsert_component(db: sqlite3.Connection, *, component_id: str, glyph: str,
                     description: str | None = None, metadata: dict[str,Any] | None = None) -> None:
    if len(_required(glyph,"glyph")) != 1:
        raise ValueError("component glyph must be one Unicode code point")
    now = _now()
    db.execute("""INSERT INTO components VALUES(?,?,?,?,?,?)
      ON CONFLICT(component_id) DO UPDATE SET glyph=excluded.glyph,
      description=excluded.description,metadata_json=excluded.metadata_json,updated_at=excluded.updated_at""",
      (_required(component_id,"component_id"),glyph,description,_json(metadata or {}),now,now))


def add_claim(db: sqlite3.Connection, *, subject_type: str, subject_id: str,
              predicate: str, claim_text: str, created_by: str | None = None) -> int:
    vals = [_required(v,k) for v,k in ((subject_type,"subject_type"),(subject_id,"subject_id"),
            (predicate,"predicate"),(claim_text,"claim_text"))]
    now = _now()
    cur = db.execute("INSERT INTO claims(subject_type,subject_id,predicate,claim_text,created_by,created_at,updated_at) VALUES(?,?,?,?,?,?,?)",
                     (*vals,created_by,now,now))
    return int(cur.lastrowid)


def add_claim_evidence(db: sqlite3.Connection, *, claim_id: int, relation: str,
                       evidence_text: str, locator: str, source_id: str | None = None,
                       document_id: int | None = None) -> int:
    if source_id is None and document_id is None:
        raise ValueError("source_id or document_id is required")
    cur = db.execute("INSERT INTO claim_evidence(claim_id,source_id,document_id,relation,evidence_text,locator,created_at) VALUES(?,?,?,?,?,?,?)",
                     (claim_id,source_id,document_id,relation,_required(evidence_text,"evidence_text"),
                      _required(locator,"locator"),_now()))
    return int(cur.lastrowid)


def review_claim(db: sqlite3.Connection, *, claim_id: int, decision: str,
                 reviewer: str, rationale: str) -> None:
    if db.execute("SELECT 1 FROM claims WHERE claim_id=?",(claim_id,)).fetchone() is None:
        raise ValueError(f"unknown claim_id: {claim_id}")
    if decision == "approve" and db.execute(
        "SELECT COUNT(*) FROM claim_evidence WHERE claim_id=? AND relation='supports'",(claim_id,)).fetchone()[0] < 1:
        raise ValueError("a claim needs supporting evidence before approval")
    status = {"approve":"approved","reject":"rejected","needs_review":"needs_review"}.get(decision)
    if status is None:
        raise ValueError("invalid review decision")
    now = _now()
    db.execute("UPDATE claims SET status=?,updated_at=? WHERE claim_id=?",(status,now,claim_id))
    db.execute("INSERT INTO review_decisions(target_type,target_id,decision,reviewer,rationale,decided_at) VALUES('claim',?,?,?,?,?)",
               (claim_id,decision,_required(reviewer,"reviewer"),_required(rationale,"rationale"),now))


def add_decomposition_candidate(db: sqlite3.Connection, *, glyph: str, script_profile: str,
                                parts: Iterable[dict[str,Any]], source_ids: Iterable[str] = (),
                                method: str = "human_or_machine_entry", notes: str | None = None,
                                created_by: str | None = None) -> int:
    upsert_character(db,glyph=glyph,script_profile=script_profile)
    normalized=[]
    for i,p in enumerate(parts,1):
        g=_required(str(p.get("glyph","")),"component glyph")
        if len(g)!=1: raise ValueError("component glyph must be one Unicode code point")
        normalized.append({"sequence":i,"glyph":g,"role":p.get("role","structural_component"),
                           "position":p.get("position"),"parent_sequence":p.get("parent_sequence")})
    if not normalized: raise ValueError("decomposition requires at least one part")
    src=list(dict.fromkeys(source_ids))
    for sid in src:
        if db.execute("SELECT 1 FROM sources WHERE source_id=?",(sid,)).fetchone() is None:
            raise ValueError(f"unknown source_id: {sid}")
    cur=db.execute("""INSERT INTO character_decompositions
      (glyph,script_profile,status,method,notes,parts_json,source_ids_json,created_by,created_at)
      VALUES(?,?,'candidate',?,?,?,?,?,?)""",
      (glyph,script_profile,method,notes,_json(normalized),_json(src),created_by,_now()))
    return int(cur.lastrowid)


def add_decomposition_evidence(db: sqlite3.Connection, *, decomposition_id: int, source_id: str,
                               evidence_text: str, locator: str, relation: str = "supports") -> int:
    cur=db.execute("""INSERT INTO decomposition_evidence
      (decomposition_id,source_id,relation,evidence_text,locator,created_at) VALUES(?,?,?,?,?,?)""",
      (decomposition_id,source_id,relation,_required(evidence_text,"evidence_text"),
       _required(locator,"locator"),_now()))
    return int(cur.lastrowid)


def review_decomposition(db: sqlite3.Connection, *, decomposition_id: int, decision: str,
                         reviewer: str, rationale: str) -> None:
    if db.execute("SELECT 1 FROM character_decompositions WHERE decomposition_id=?",
                  (decomposition_id,)).fetchone() is None:
        raise ValueError(f"unknown decomposition_id: {decomposition_id}")
    if decision=="approve" and db.execute(
        "SELECT COUNT(*) FROM decomposition_evidence WHERE decomposition_id=? AND relation='supports'",
        (decomposition_id,)).fetchone()[0] < 1:
        raise ValueError("decomposition needs supporting source evidence before approval")
    status={"approve":"approved","reject":"rejected","needs_review":"needs_review"}.get(decision)
    if status is None: raise ValueError("invalid review decision")
    now=_now()
    db.execute("""UPDATE character_decompositions SET status=?,reviewed_by=?,reviewed_at=?,
      review_rationale=? WHERE decomposition_id=?""",
      (status,_required(reviewer,"reviewer"),now,_required(rationale,"rationale"),decomposition_id))
    db.execute("INSERT INTO review_decisions(target_type,target_id,decision,reviewer,rationale,decided_at) VALUES('decomposition',?,?,?,?,?)",
               (decomposition_id,decision,reviewer,rationale,now))


def record_character_form_assessment(db: sqlite3.Connection, *, glyph: str,
                                     character_form_type: str, evidence_status: str,
                                     rationale: str, source_ids: Iterable[str] = (),
                                     reviewer: str | None = None) -> int:
    upsert_character(db,glyph=glyph)
    if character_form_type not in {"independent","compound"} or evidence_status not in {"provisional","verified"}:
        raise ValueError("invalid character form or evidence status")
    src=list(dict.fromkeys(source_ids))
    for sid in src:
        if db.execute("SELECT 1 FROM sources WHERE source_id=?",(sid,)).fetchone() is None:
            raise ValueError(f"unknown source_id: {sid}")
    if evidence_status=="verified" and not src:
        raise ValueError("verified assessment requires registered source evidence")
    cur=db.execute("""INSERT INTO character_form_assessments
      (glyph,character_form_type,evidence_status,review_required,rationale,source_ids_json,reviewer,created_at)
      VALUES(?,?,?,?,?,?,?,?)""",
      (glyph,character_form_type,evidence_status,int(evidence_status!="verified"),
       _required(rationale,"rationale"),_json(src),reviewer,_now()))
    return int(cur.lastrowid)


def ingest_web_research_report(report: dict[str,Any], *, query_contexts: dict[str,Any] | None = None,
                               database_path: str | Path | None = None) -> dict[str,Any]:
    """Persist search runs and candidates as unreviewed records, never approved claims."""
    db=open_knowledge_database(database_path)
    inserted=0
    try:
        candidates=report.get("candidates",[])
        providers=sorted({str(c.get("discovery",{}).get("provider") or "unknown")
                          for c in candidates if isinstance(c,dict)})
        started=_now()
        cur=db.execute("""INSERT INTO research_runs(provider,status,started_at,finished_at,
          request_count,candidate_count,metadata_json) VALUES(?,?,?,?,?,?,?)""",
          (", ".join(providers) or None,str(report.get("discovery_status","unknown")),started,_now(),
           int(report.get("search_request_count",0)),len(candidates),
           _json({"query_contexts":query_contexts or {},
                  "search_errors":report.get("search_errors",report.get("errors",[])),
                  "inspection_errors":report.get("inspection_errors",[])})))
        run_id=int(cur.lastrowid)
        inspected={x.get("source_url"):x for x in report.get("inspected_sources",[]) if isinstance(x,dict)}
        for c in candidates:
            s=c.get("source",{}); url=s.get("url")
            if not isinstance(url,str) or not url.startswith(("http://","https://")): continue
            sid="web-"+hashlib.sha256(url.encode("utf-8")).hexdigest()[:20]
            rights=c.get("rights",{})
            upsert_source(db,source_id=sid,title=s.get("title") or url,url=url,
              publisher=s.get("institution") or s.get("creator"),source_type="web_discovery",
              license=rights.get("license"),rights_status=rights.get("status","unknown"),
              rights_notes=rights.get("terms_url"))
            page=inspected.get(url,{})
            retrieved=s.get("accessed_at") or _now()
            db.execute("""INSERT OR IGNORE INTO source_documents
              (source_id,url,title,retrieved_at,content_sha256,excerpt,locator,metadata_json)
              VALUES(?,?,?,?,?,?,?,?)""",
              (sid,url,s.get("title"),retrieved,page.get("text_sha256"),
               page.get("text_excerpt") or c.get("discovery",{}).get("snippet"),s.get("locator"),
               _json({"rights":rights,"language":s.get("language"),"publication_date":s.get("publication_date")})))
            d=c.get("discovery",{})
            db.execute("""INSERT OR IGNORE INTO research_candidates
              (run_id,external_candidate_id,source_id,task_id,target_task_ids_json,scope,node_id,
               domain,query_text,snippet,candidate_json,created_at)
              VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
              (run_id,c.get("candidate_id"),sid,c.get("task_id"),_json(c.get("target_task_ids",[])),
               c.get("scope"),c.get("node_id"),c.get("domain"),d.get("query"),d.get("snippet"),_json(c),_now()))
            inserted+=1
        db.commit()
        return {"status":"stored","run_id":run_id,"candidate_rows":inserted}
    except Exception as exc:
        db.rollback()
        return {"status":"storage_unavailable","candidate_rows":0,"error":str(exc)}
    finally:
        db.close()


def search_knowledge(db: sqlite3.Connection, query: str, *, limit: int = 50) -> dict[str,list[dict[str,Any]]]:
    term="%"+_required(query,"query")+"%"
    return {
      "characters":[dict(r) for r in db.execute("SELECT * FROM characters WHERE glyph LIKE ? OR notes LIKE ? LIMIT ?",(term,term,limit))],
      "sources":[dict(r) for r in db.execute("SELECT * FROM sources WHERE title LIKE ? OR url LIKE ? OR publisher LIKE ? LIMIT ?",(term,term,term,limit))],
      "claims":[dict(r) for r in db.execute("SELECT * FROM claims WHERE claim_text LIKE ? OR subject_id LIKE ? LIMIT ?",(term,term,limit))],
      "candidates":[dict(r) for r in db.execute("SELECT * FROM research_candidates WHERE snippet LIKE ? OR node_id LIKE ? LIMIT ?",(term,term,limit))],
    }


def _main() -> None:
    parser=argparse.ArgumentParser(description="Manage the local Layer-1 SQLite knowledge store.")
    parser.add_argument("--database",type=Path,default=DEFAULT_DATABASE_PATH)
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("init")
    ch=sub.add_parser("add-character"); ch.add_argument("glyph"); ch.add_argument("--script-profile"); ch.add_argument("--language"); ch.add_argument("--notes")
    so=sub.add_parser("add-source"); so.add_argument("--source-id",required=True); so.add_argument("--title",required=True); so.add_argument("--url",required=True); so.add_argument("--publisher"); so.add_argument("--license"); so.add_argument("--rights-status",default="unknown"); so.add_argument("--rights-notes")
    cl=sub.add_parser("add-claim"); cl.add_argument("--subject-type",required=True); cl.add_argument("--subject-id",required=True); cl.add_argument("--predicate",required=True); cl.add_argument("--text",required=True); cl.add_argument("--created-by")
    args=parser.parse_args()
    db=open_knowledge_database(args.database)
    try:
        if args.command=="add-character":
            upsert_character(db,glyph=args.glyph,script_profile=args.script_profile,language=args.language,notes=args.notes)
            print(f"Stored character {args.glyph} (U+{ord(args.glyph):04X}).")
        elif args.command=="add-source":
            upsert_source(db,source_id=args.source_id,title=args.title,url=args.url,publisher=args.publisher,license=args.license,rights_status=args.rights_status,rights_notes=args.rights_notes)
            print(f"Stored source {args.source_id}.")
        elif args.command=="add-claim":
            cid=add_claim(db,subject_type=args.subject_type,subject_id=args.subject_id,predicate=args.predicate,claim_text=args.text,created_by=args.created_by)
            print(f"Stored unreviewed claim {cid}.")
        else: print(f"Layer-1 database ready: {args.database}")
        db.commit()
    finally: db.close()


if __name__=="__main__":
    _main()
