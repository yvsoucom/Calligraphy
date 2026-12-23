"""CLI for recording and searching Layer 1 dialogue and knowledge."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
import argparse, json
from .store import DialogueStore

def main(argv=None):
    p=argparse.ArgumentParser(description="Layer 1 dialogue and knowledge store")
    p.add_argument("--db",default="data/layer1_intelligence/knowledge.sqlite3")
    s=p.add_subparsers(dest="cmd",required=True)
    r=s.add_parser("record"); r.add_argument("--human",required=True); r.add_argument("--assistant",required=True)
    r.add_argument("--topic",action="append",default=[]); r.add_argument("--privacy",choices=["public","internal","redacted"],default="internal")
    d=s.add_parser("search-dialogue"); d.add_argument("query"); d.add_argument("--limit",type=int,default=20)
    i=s.add_parser("import-jsonl"); i.add_argument("path")
    e=s.add_parser("export-jsonl"); e.add_argument("path"); e.add_argument("--public-only",action="store_true")
    k=s.add_parser("add-knowledge"); k.add_argument("--title",required=True); k.add_argument("--content",required=True)
    k.add_argument("--category",required=True); k.add_argument("--provenance",required=True,
      choices=["human","assistant","published_source","ai_inference","ai_generated","human_corrected","tool_output"])
    k.add_argument("--source-record-id",action="append",default=[]); k.add_argument("--source-ref",action="append",default=[])
    k.add_argument("--validation",choices=["unreviewed","reviewed","verified","disputed","not_applicable"],default="unreviewed")
    q=s.add_parser("search-knowledge"); q.add_argument("query"); q.add_argument("--category")
    q.add_argument("--verified-only",action="store_true"); q.add_argument("--limit",type=int,default=20)

    x=s.add_parser("extract-knowledge"); x.add_argument("--query",required=True)
    x.add_argument("--limit",type=int,default=100); x.add_argument("--persist",action="store_true")
    z=s.add_parser("reason"); z.add_argument("--query",required=True); z.add_argument("--limit",type=int,default=5)
    z.add_argument("--verified-only",action="store_true")
    a=p.parse_args(argv); db=DialogueStore(a.db)
    if a.cmd=="record":
        result=db.record_exchange(a.human,a.assistant,topics=a.topic,privacy=a.privacy)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    elif a.cmd=="search-dialogue": print(json.dumps(db.search_dialogue(a.query,limit=a.limit),ensure_ascii=False,indent=2))
    elif a.cmd=="import-jsonl": print("Imported",db.import_jsonl(a.path),"new records.")
    elif a.cmd=="export-jsonl": print("Exported",db.export_jsonl(a.path,include_internal=not a.public_only),"records.")
    elif a.cmd=="add-knowledge":
        print(json.dumps(db.add_knowledge(title=a.title,content=a.content,category=a.category,
          provenance=a.provenance,source_record_ids=a.source_record_id,source_refs=a.source_ref,
          validation_status=a.validation),ensure_ascii=False,indent=2))
    elif a.cmd=="search-knowledge":
        print(json.dumps(db.search_knowledge(a.query,category=a.category,
          include_unverified=not a.verified_only,limit=a.limit),ensure_ascii=False,indent=2))

    elif a.cmd=="extract-knowledge":
        from layer1_intelligence.knowledge.extractor import KnowledgeExtractor
        agent=KnowledgeExtractor(db)
        candidates=agent.extract_for_query(a.query,limit=a.limit)
        if a.persist:
            persisted=agent.persist_candidates(candidates)
            print(json.dumps({"candidates":len(candidates),"persisted":len(persisted),
                              "validation_status":"unreviewed"},ensure_ascii=False,indent=2))
        else:
            print(json.dumps(candidates,ensure_ascii=False,indent=2))
    elif a.cmd=="reason":
        from layer1_intelligence.knowledge.retriever import EvidenceRetriever
        result=EvidenceRetriever(db).explain(a.query,limit=a.limit,verified_only=a.verified_only)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__": raise SystemExit(main())
