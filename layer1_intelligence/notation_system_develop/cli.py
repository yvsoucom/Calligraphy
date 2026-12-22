# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Command-line entry point for the unified Layer-1 notation agent."""
import argparse
import json
from pathlib import Path
from .notation_system_agent import AgentRequest, NotationSystemAgent


def build_parser():
    parser = argparse.ArgumentParser(description="Layer-1 notation system agent")
    sub = parser.add_subparsers(dest="command", required=True)
    agent = sub.add_parser("agent", help="route a natural-language task through one agent")
    agent.add_argument("instruction")
    agent.add_argument("--task", choices=["auto", "research", "notation", "code-review", "patch-draft"], default="auto")
    agent.add_argument("--web", action="store_true")
    agent.add_argument("--catalog", default="layer1_intelligence/knowledge/catalogs/script_reference_catalog.json")
    agent.add_argument("--target-system", default="Calligraphy Notation")
    agent.add_argument("--target-version", default="")
    agent.add_argument("--target-path", default="")
    agent.add_argument("--replacement-file", default="")
    agent.add_argument("--repo-root", default=".")
    agent.add_argument("--read-limit", type=int, default=5)
    agent.add_argument("--store", default="layer1_intelligence/notation_system_develop/research_data/evidence.jsonl")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    replacement = Path(args.replacement_file).read_text(encoding="utf-8") if args.replacement_file else ""
    request = AgentRequest(
        instruction=args.instruction, task=args.task, target_system=args.target_system,
        target_version=args.target_version, target_path=args.target_path,
        replacement_text=replacement, use_web=args.web, catalog_path=args.catalog,
        repository_root=args.repo_root, read_limit=args.read_limit, evidence_store=args.store,
    )
    result = NotationSystemAgent().run(request)
    payload = {
        "status": result.status,
        "plan": result.plan.__dict__,
        "research": result.research,
        "notation_proposals": result.notation_proposals,
        "code_review": result.code_review,
        "patch_draft": result.patch_draft,
        "limitations": result.limitations,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
