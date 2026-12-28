#!/usr/bin/env python3
"""Generate and validate a Layer-2 CWSR score from a generic authoring request.\n\nThe --no-research-persistence option keeps this score-generation run from writing\ncharacter-form research attempts or candidates into the shared Layer-1 database.\n"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

from __future__ import annotations

import argparse
import json
from pathlib import Path

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    compose,
    compose_score,
    load_request,
    save_score_instance,
)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate a schema- and semantic-validated CWSR score instance."
    )
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--coverage-report", type=Path, required=True)
    parser.add_argument("--reject-proposed", action="store_true")
    parser.add_argument(
        "--no-research-persistence", action="store_true",
        help="Do not write character-form research attempts or candidates to the Layer-1 SQLite database.",
    )
    args = parser.parse_args()

    allow_proposed = not args.reject_proposed
    if args.request.suffix.lower() == ".txt":
        score, coverage = compose(
            args.request.read_text(encoding="utf-8"),
            allow_proposed=allow_proposed,
            use_web_research=True,
            persist_research_reports=not args.no_research_persistence,
        )
    else:
        score, coverage = compose_score(
            load_request(args.request),
            allow_proposed=allow_proposed,
            use_web_research=True,
            persist_research_reports=not args.no_research_persistence,
        )
    output = save_score_instance(
        score, args.output, allow_proposed=allow_proposed
    )
    args.coverage_report.parent.mkdir(parents=True, exist_ok=True)
    args.coverage_report.write_text(
        json.dumps(coverage, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Generated and validated: {output}")
    print(f"Score ID: {score['score_id']}")
    print(f"Schema: {score['schema_id']} v{score['schema_version']}")
    print(f"Characters: {sum(len(line.get('characters', [])) for page in score['work']['pages'] for line in page['lines'])}")
    print(f"Stroke plans: {coverage.get('stroke_plans_composed', 0)}")
    print(f"Stroke instances: {coverage.get('stroke_instances_composed', 0)}")
    print(f"Coverage report: {args.coverage_report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
