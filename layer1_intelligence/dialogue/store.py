"""SQLite-backed dialogue and knowledge persistence (Python standard library only)."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations
import json, sqlite3, uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

SPEAKERS={"human","assistant","system","tool"}
PROVENANCE={"human","assistant","published_source","ai_inference","ai_generated","human_corrected","tool_output"}
VALIDATION={"unreviewed","reviewed","verified","disputed","not_applicable"}
PRIVACY={"public","internal","redacted"}

def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")

class DialogueStore:
    """SQLite is the source of truth; JSONL is the portable import/export format."""
    def __init__(self, db_path="data/layer1_intelligence/knowledge.sqlite3"):
        self.db_path=Path(db_path)
        self.db_path.parent.mkdir(parents=True,exist_ok=True)
        self._init_db()

    def _connect(self):
        c=sqlite3.connect(str(self.db_path),timeout=30)
        c.row_factory=sqlite3.Row
        c.execute("PRAGMA foreign_keys=ON")
        c.execute("PRAGMA busy_timeout=30000")
        return c

    @contextmanager
    def _connection(self):
        c=self._connect()
        try:
            with c:
                yield c
        finally:
            c.close()

    def _init_db(self):
        with self._connection() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS dialogue_records(
              record_id TEXT PRIMARY KEY, exchange_id TEXT NOT NULL, timestamp TEXT NOT NULL,
              speaker TEXT NOT NULL, content TEXT NOT NULL, provenance TEXT NOT NULL,
              project TEXT NOT NULL, topics_json TEXT NOT NULL, in_reply_to TEXT,
              source_refs_json TEXT NOT NULL, validation_status TEXT NOT NULL,
              privacy TEXT NOT NULL, created_at TEXT NOT NULL);
            CREATE INDEX IF NOT EXISTS idx_dialogue_exchange ON dialogue_records(exchange_id,timestamp);
            CREATE INDEX IF NOT EXISTS idx_dialogue_speaker ON dialogue_records(speaker,timestamp);
            CREATE TABLE IF NOT EXISTS knowledge_items(
              knowledge_id TEXT PRIMARY KEY, title TEXT NOT NULL, content TEXT NOT NULL,
              category TEXT NOT NULL, provenance TEXT NOT NULL, source_record_ids_json TEXT NOT NULL,
              source_refs_json TEXT NOT NULL, confidence REAL, validation_status TEXT NOT NULL,
              privacy TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
            CREATE INDEX IF NOT EXISTS idx_knowledge_category ON knowledge_items(category,validation_status);
            """)

    @staticmethod
    def _validate(r):
        required=("record_id","exchange_id","timestamp","speaker","content","provenance","project")
        missing=[k for k in required if k not in r]
        if missing: raise ValueError("Missing fields: "+", ".join(missing))
        if r["speaker"] not in SPEAKERS: raise ValueError("Invalid speaker")
        if r["provenance"] not in PROVENANCE: raise ValueError("Invalid provenance")
        if r.get("validation_status","unreviewed") not in VALIDATION: raise ValueError("Invalid validation_status")
        if r.get("privacy","internal") not in PRIVACY: raise ValueError("Invalid privacy")
        if not isinstance(r["content"],str) or not isinstance(r.get("topics",[]),list):
            raise ValueError("content must be text and topics must be a list")

    def record_message(self, *, exchange_id, speaker, content, provenance=None,
                       project="general research", topics=(),
                       in_reply_to=None, source_refs=(), validation_status="unreviewed",
                       privacy="internal", timestamp=None, record_id=None):
        r={"record_id":record_id or str(uuid.uuid4()),"exchange_id":exchange_id,
           "timestamp":timestamp or utc_now(),"speaker":speaker,"content":content,
           "provenance":provenance or (speaker if speaker in {"human","assistant"} else "tool_output"),"project":project,"topics":list(topics),
           "in_reply_to":in_reply_to,"source_refs":list(source_refs),
           "validation_status":validation_status,"privacy":privacy}
        self._validate(r)
        with self._connection() as c:
            c.execute("""INSERT INTO dialogue_records VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
              (r["record_id"],r["exchange_id"],r["timestamp"],r["speaker"],r["content"],
               r["provenance"],r["project"],json.dumps(r["topics"],ensure_ascii=False),
               r["in_reply_to"],json.dumps(r["source_refs"],ensure_ascii=False),
               r["validation_status"],r["privacy"],utc_now()))
        return r

    def record_exchange(self,human_message,assistant_response,*,project="general research",
                        topics=(),source_refs=(),privacy="internal"):
        """Atomically save both sides of one human–assistant exchange."""
        eid=str(uuid.uuid4())
        topic_list=list(topics)
        source_list=list(source_refs)
        h={"record_id":str(uuid.uuid4()),"exchange_id":eid,"timestamp":utc_now(),
           "speaker":"human","content":human_message,"provenance":"human","project":project,
           "topics":topic_list,"in_reply_to":None,"source_refs":source_list,
           "validation_status":"unreviewed","privacy":privacy}
        a={"record_id":str(uuid.uuid4()),"exchange_id":eid,"timestamp":utc_now(),
           "speaker":"assistant","content":assistant_response,"provenance":"assistant","project":project,
           "topics":topic_list,"in_reply_to":h["record_id"],"source_refs":source_list,
           "validation_status":"unreviewed","privacy":privacy}
        self._validate(h); self._validate(a)
        with self._connect() as c:
            for r in (h,a):
                c.execute("INSERT INTO dialogue_records VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                  (r["record_id"],r["exchange_id"],r["timestamp"],r["speaker"],r["content"],
                   r["provenance"],r["project"],json.dumps(r["topics"],ensure_ascii=False),
                   r["in_reply_to"],json.dumps(r["source_refs"],ensure_ascii=False),
                   r["validation_status"],r["privacy"],utc_now()))
        return [h,a]

    @staticmethod
    def _record(row):
        r=dict(row); r["topics"]=json.loads(r.pop("topics_json"))
        r["source_refs"]=json.loads(r.pop("source_refs_json")); r.pop("created_at",None)
        return r

    def search_dialogue(self,query,*,limit=50):
        q="%"+query+"%"
        with self._connect() as c:
            rows=c.execute("""SELECT * FROM dialogue_records
              WHERE content LIKE ? OR project LIKE ? OR topics_json LIKE ?
              ORDER BY timestamp DESC LIMIT ?""",(q,q,q,limit)).fetchall()
        return [self._record(x) for x in rows]

    def list_exchange(self,exchange_id):
        with self._connect() as c:
            rows=c.execute("SELECT * FROM dialogue_records WHERE exchange_id=? ORDER BY timestamp,created_at",
                           (exchange_id,)).fetchall()
        return [self._record(x) for x in rows]

    def add_knowledge(self,*,title,content,category,provenance,source_record_ids=(),
                      source_refs=(),confidence=None,validation_status="unreviewed",
                      privacy="internal",knowledge_id=None):
        if provenance not in PROVENANCE: raise ValueError("Invalid provenance")
        if validation_status not in VALIDATION or privacy not in PRIVACY: raise ValueError("Invalid status/privacy")
        if confidence is not None and not 0<=confidence<=1: raise ValueError("confidence must be in [0,1]")
        now=utc_now(); kid=knowledge_id or str(uuid.uuid4())
        r={"knowledge_id":kid,"title":title,"content":content,"category":category,
           "provenance":provenance,"source_record_ids":list(source_record_ids),
           "source_refs":list(source_refs),"confidence":confidence,
           "validation_status":validation_status,"privacy":privacy,
           "created_at":now,"updated_at":now}
        with self._connect() as c:
            c.execute("INSERT INTO knowledge_items VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
              (kid,title,content,category,provenance,json.dumps(r["source_record_ids"]),
               json.dumps(r["source_refs"]),confidence,validation_status,privacy,now,now))
        return r

    def update_knowledge_validation(self,knowledge_id,status):
        """Change validation state only through an explicit reviewer action."""
        if status not in VALIDATION:
            raise ValueError("Invalid validation status")
        with self._connection() as c:
            cur=c.execute("UPDATE knowledge_items SET validation_status=?,updated_at=? WHERE knowledge_id=?",
                          (status,utc_now(),knowledge_id))
            if cur.rowcount == 0:
                raise KeyError(f"Unknown knowledge_id: {knowledge_id}")
        return status

    def search_knowledge(self,query,*,category=None,include_unverified=True,limit=50):
        q="%"+query+"%"; clauses=["(title LIKE ? OR content LIKE ? OR category LIKE ?)"]; params=[q,q,q]
        if category: clauses.append("category=?"); params.append(category)
        if not include_unverified: clauses.append("validation_status='verified'")
        params.append(limit)
        with self._connect() as c:
            rows=c.execute("SELECT * FROM knowledge_items WHERE "+" AND ".join(clauses)+
                           " ORDER BY updated_at DESC LIMIT ?",params).fetchall()
        out=[]
        for row in rows:
            r=dict(row); r["source_record_ids"]=json.loads(r.pop("source_record_ids_json"))
            r["source_refs"]=json.loads(r.pop("source_refs_json")); out.append(r)
        return out

    def import_jsonl(self,path):
        count=0
        with Path(path).open(encoding="utf-8") as f:
            for n,line in enumerate(f,1):
                if not line.strip(): continue
                try:
                    r=json.loads(line); self._validate(r)
                    with self._connect() as c:
                        cur=c.execute("""INSERT OR IGNORE INTO dialogue_records VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                          (r["record_id"],r["exchange_id"],r["timestamp"],r["speaker"],r["content"],
                           r["provenance"],r["project"],json.dumps(r.get("topics",[]),ensure_ascii=False),
                           r.get("in_reply_to"),json.dumps(r.get("source_refs",[]),ensure_ascii=False),
                           r.get("validation_status","unreviewed"),r.get("privacy","internal"),utc_now()))
                        count+=cur.rowcount
                except Exception as e: raise ValueError(f"Invalid JSONL at line {n}: {e}") from e
        return count

    def export_jsonl(self,path,*,include_internal=True):
        target=Path(path); target.parent.mkdir(parents=True,exist_ok=True)
        sql="SELECT * FROM dialogue_records"
        if not include_internal: sql+=" WHERE privacy='public'"
        sql+=" ORDER BY timestamp,created_at"
        with self._connect() as c: rows=c.execute(sql).fetchall()
        with target.open("w",encoding="utf-8") as f:
            for row in rows: f.write(json.dumps(self._record(row),ensure_ascii=False,sort_keys=True)+"\n")
        return len(rows)
