"""Run the three text-file regression requests through the general CWSR composer.

This module is only a fixture driver: it does not author poem content, select
scenario annotations, or construct score nodes. Each .txt request is parsed
and composed independently by general_cwsr_composer.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    compose_score,
    load_text_request,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
REQUEST_DIR = (
    REPO_ROOT / "layer1_intelligence" / "notation_authoring"
    / "examples" / "requests"
)
DEFAULT_OUTPUT_DIR = (
    REPO_ROOT / "layer2_notation" / "notation_instance" / "instances"
    / "libai_jingyesi_v1.2.1_scenarios"
)
# A deliberately unavailable root keeps these illustrative regression fixtures
# deterministic and prevents them from depending on unrelated local knowledge.
EMPTY_KNOWLEDGE_ROOT = Path("/__cwsr_fixture_no_knowledge_scan__/")

# One text request -> one composer invocation -> one Layer-2 score.
SCENARIO_REQUESTS = (
    (
        "quiet_studio",
        "libai_jingyesi_quiet_studio.txt",
        "01_quiet_studio.json",
    ),
    (
        "rhythm_authored",
        "libai_jingyesi_rhythm_authored.txt",
        "02_rhythm_authored.json",
    ),
    (
        "full_performance",
        "libai_jingyesi_full_performance.txt",
        "03_full_performance.json",
    ),
)


def compose_text_file(
    request_path: Path,
    *,
    expected_scenario: str,
) -> tuple[dict, dict]:
    """Load one .txt request and delegate all score authoring to the composer."""
    request_path = Path(request_path)
    if request_path.suffix.lower() != ".txt":
        raise ValueError(
            f"Only human-readable .txt request files are accepted: {request_path}"
        )

    request = load_text_request(request_path)
    if request.scenario != expected_scenario:
        raise ValueError(
            f"{request_path.name} declares scenario {request.scenario!r}; "
            f"expected {expected_scenario!r}"
        )

    return compose_score(
        request,
        allow_proposed=True,
        knowledge_root=EMPTY_KNOWLEDGE_ROOT,
    )


def write_three_scenarios(
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    request_dir: Path = REQUEST_DIR,
) -> list[Path]:
    """Loop over the three .txt requests, composing and writing one score each."""
    output_dir = Path(output_dir)
    request_dir = Path(request_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    for expected_scenario, request_filename, output_filename in SCENARIO_REQUESTS:
        request_path = request_dir / request_filename
        score, _coverage_report = compose_text_file(
            request_path,
            expected_scenario=expected_scenario,
        )
        output_path = output_dir / output_filename
        output_path.write_text(
            json.dumps(score, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        written.append(output_path)

    return written


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Compose the three CWSR v1.2.1 regression scores from their "
            "human-readable .txt request files."
        )
    )
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args()

    for output_path in write_three_scenarios(args.output_dir):
        print(output_path)


if __name__ == "__main__":
    main()
