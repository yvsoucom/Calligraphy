# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

"""Select the next evidence-ready calligraphy curriculum exercise.

The selector is deterministic and deliberately conservative. It does not mark
work complete, validate the truth of evidence, or infer that a source is lawful.
Human-reviewed progress and an explicit evidence inventory are supplied by the
caller. A curriculum item's editorial status is not treated as proof that its
runtime prerequisites are satisfied.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


RIGHTS_ACCEPTABLE = {
    "public_domain_verified",
    "licensed",
    "permission_granted",
}


def _load_json(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def _catalogue_blockers(exercise: dict, catalogue: dict) -> list[str]:
    blockers: list[str] = []
    entries = {item.get("exemplar_id"): item for item in catalogue.get("exemplars", [])}
    for exemplar_id in exercise.get("exemplar_ids", []):
        entry = entries.get(exemplar_id)
        if entry is None:
            blockers.append(f"missing_exemplar_catalogue_entry:{exemplar_id}")
            continue
        if entry.get("local_asset") is None:
            blockers.append(f"missing_local_exemplar_asset:{exemplar_id}")
        if entry.get("rights_status") not in RIGHTS_ACCEPTABLE:
            blockers.append(f"exemplar_rights_not_cleared:{exemplar_id}")
    return blockers


def evaluate_exercise(
    exercise: dict,
    *,
    completed: set[str],
    evidence: dict,
    catalogue: dict,
    human_reviewed: set[str],
) -> dict[str, Any]:
    exercise_id = exercise["exercise_id"]
    blockers: list[str] = []

    for prerequisite in exercise.get("prerequisites", []):
        if prerequisite not in completed:
            blockers.append(f"prerequisite_incomplete:{prerequisite}")

    available_types = set(evidence.get("available_source_types", []))
    required_types = set(
        exercise.get("evidence_requirements", {}).get("required_source_types", [])
    )
    if required_types and not (required_types & available_types):
        blockers.append(
            "missing_required_evidence_type:"
            + "|".join(sorted(required_types))
        )

    if exercise.get("evidence_requirements", {}).get("dynamic_claims_allowed"):
        dynamic_types = {
            "dynamic_video",
            "instructional_demonstration",
            "instructional_text",
            "instrumented_measurement",
        }
        if not (dynamic_types & available_types):
            blockers.append("dynamic_claims_lack_dynamic_or_instructional_evidence")

    blockers.extend(_catalogue_blockers(exercise, catalogue))

    policy = exercise.get("completion_policy", {})
    if policy.get("human_review_required", True):
        if exercise_id not in human_reviewed:
            blockers.append("human_review_not_recorded")

    return {
        "exercise_id": exercise_id,
        "stage": exercise.get("stage"),
        "difficulty": exercise.get("difficulty", 5),
        "weakness_signals": exercise.get("weakness_signals", []),
        "eligible": not blockers,
        "blockers": blockers,
    }


def select_next_exercise(
    curriculum: dict,
    progress: dict,
    catalogue: dict,
) -> dict[str, Any]:
    """Return the highest-priority eligible exercise and an audit of all items.

    Priority: matched unresolved weakness signals, then lower difficulty, then
    original curriculum order. Completed exercises are never selected again.
    """
    completed = set(progress.get("completed_exercises", []))
    human_reviewed = set(progress.get("human_reviewed_exercises", []))
    observed_weaknesses = set(progress.get("observed_weakness_signals", []))
    evidence = progress.get("evidence", {})

    evaluations = []
    for index, exercise in enumerate(curriculum.get("exercises", [])):
        if exercise.get("exercise_id") in completed:
            continue
        result = evaluate_exercise(
            exercise,
            completed=completed,
            evidence=evidence,
            catalogue=catalogue,
            human_reviewed=human_reviewed,
        )
        result["curriculum_order"] = index
        result["matched_weaknesses"] = sorted(
            observed_weaknesses & set(result["weakness_signals"])
        )
        evaluations.append(result)

    eligible = [item for item in evaluations if item["eligible"]]
    eligible.sort(
        key=lambda item: (
            -len(item["matched_weaknesses"]),
            item["difficulty"],
            item["curriculum_order"],
        )
    )
    selected = eligible[0] if eligible else None

    return {
        "selector_version": "0.1.0",
        "curriculum_id": curriculum.get("curriculum_id"),
        "selected_exercise": selected,
        "selection_status": "selected" if selected else "no_eligible_exercise",
        "evaluated_exercises": evaluations,
        "notes": [
            "Selection is a recommendation, not automatic completion or validation.",
            "Evidence inventory entries must be independently verified by the caller.",
            "Rights status is accepted only when explicitly marked verified, licensed, or permission-granted.",
            "Exercise completion and review state must be recorded by an authorized reviewer.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--curriculum", required=True, help="Curriculum JSON path")
    parser.add_argument("--progress", required=True, help="Progress/evidence JSON path")
    parser.add_argument("--catalogue", help="Exemplar catalogue JSON path")
    args = parser.parse_args()

    curriculum = _load_json(args.curriculum)
    progress = _load_json(args.progress)
    catalogue_path = args.catalogue or curriculum.get("exemplar_catalogue")
    if not catalogue_path:
        raise SystemExit("No exemplar catalogue path supplied")
    catalogue = _load_json(catalogue_path)

    print(json.dumps(
        select_next_exercise(curriculum, progress, catalogue),
        ensure_ascii=False,
        indent=2,
    ))


if __name__ == "__main__":
    main()
