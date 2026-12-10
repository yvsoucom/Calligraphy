# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""CLI for Layer-1 notation source discovery and research."""
import argparse, json
from pathlib import Path
from .research_agents import NotationResearchAgent
from .research_workflow import JsonlResearchStore, discover_sources
from .source_adapters import BraveWebSearch, HttpDocumentReader, LocalCatalogSearch


def build_parser():
    p=argparse.ArgumentParser(description="Layer-1 notation research")
    sub=p.add_subparsers(dest="command",required=True)
    for name in ("search","research"):
        q=sub.add_parser(name); q.add_argument("query" if name=="search" else "question")
        q.add_argument("--web",action="store_true")
        q.add_argument("--catalog",default="layer1_intelligence/knowledge/script_reference_catalog.json")
        if name=="research":
            q.add_argument("--read-limit",type=int,default=5)
            q.add_argument("--store",default="layer1_intelligence/notation_system_develop/research_data/evidence.jsonl")
    return p


def main(argv=None):
    args=build_parser().parse_args(argv); providers=[]
    if Path(args.catalog).is_file(): providers.append(LocalCatalogSearch(args.catalog))
    if args.web: providers.append(BraveWebSearch())
    if not providers: raise SystemExit("No provider available; use --web with BRAVE_SEARCH_API_KEY or provide a catalog.")
    if args.command=="search":
        records=discover_sources(args.query,providers)
        print(json.dumps([x.__dict__ for x in records],ensure_ascii=False,indent=2)); return 0
    report=NotationResearchAgent(providers,HttpDocumentReader(),
        store=JsonlResearchStore(args.store)).run(args.question,max(1,min(args.read_limit,20)))
    output={"question":report.question,"sources":[x.__dict__ for x in report.sources],
            "inspected":report.inspected,
            "evidence":[e.__dict__|{"source":e.source.__dict__} for e in report.evidence],
            "synthesis":report.synthesis,"limitations":report.limitations}
    print(json.dumps(output,ensure_ascii=False,indent=2)); return 0


if __name__=="__main__": raise SystemExit(main())
