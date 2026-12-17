# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

"""Convert explicitly accepted RSL findings into curriculum weakness signals.

This adapter is intentionally conservative: pending, merely reviewed, and
rejected feedback cannot change learner progress. A finding must carry an
explicit curriculum_weakness_signals mapping, and every signal must exist in
the selected curriculum. The adapter never marks an exercise complete.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ACCEPTED_FEEDBACK_STATUS = "accepted"
DISALLOWED_EVIDENCE = {"unresolved"}


def load_json(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def curriculum_signal_index(curriculum: dict) -> dict[str, set[str]]:
    index: dict[str, set[str]] = {}
    for exercise in curriculum.get("exercises", []):
        for signal in exercise.get("weakness_signals", []):
            index.setdefault(signal, set()).add(exercise["exercise_id"])
    return index


def integrate_feedback(
    curriculum: dict,
    progress: dict,
    feedback_records: list[dict],
) -> dict[str, Any]:
    """Return a copied progress record plus a transparent integration report."""
    signal_index = curriculum_signal_index(curriculum)
    updated = json.loads(json.dumps(progress))
    observed = set(updated.get("observed_weakness_signals", []))
    audit = list(updated.get("rsl_feedback_records", []))
    known_feedback_ids = {item.get("feedback_id") for item in audit}
    report = {
        "accepted_feedback": [],
        "ignored_feedback": [],
        "added_signals": [],
        "already_present_signals": [],
        "unknown_signals": [],
    }

    for record in feedback_records:
        feedback_id = record.get("feedback_id")
        if not feedback_id:
            raise ValueError("Each feedback record must have a feedback_id")
        if feedback_id in known_feedback_ids:
            report["ignored_feedback"].append({
                "feedback_id": feedback_id,
                "reason": "feedback_already_integrated",
            })
            continue
        if record.get("review_status") != ACCEPTED_FEEDBACK_STATUS:
            report["ignored_feedback"].append({
                "feedback_id": feedback_id,
                "reason": "feedback_not_explicitly_accepted",
                "review_status": record.get("review_status"),
            })
            continue

        accepted_for_record = []
        ignored_findings = []
        for number, finding in enumerate(record.get("findings", []), start=1):
            if finding.get("evidence_status") in DISALLOWED_EVIDENCE:
                ignored_findings.append({
                    "finding_index": number,
                    "reason": "finding_evidence_unresolved",
                })
                continue
            signals = finding.get("curriculum_weakness_signals", [])
            if not signals:
                ignored_findings.append({
                    "finding_index": number,
                    "reason": "no_explicit_curriculum_signal_mapping",
                })
                continue
            for signal in signals:
                if signal not in signal_index:
                    report["unknown_signals"].append({
                        "feedback_id": feedback_id,
                        "finding_index": number,
                        "signal": signal,
                    })
                    continue
                accepted_for_record.append(signal)
                if signal in observed:
                    report["already_present_signals"].append(signal)
                else:
                    observed.add(signal)
                    report["added_signals"].append(signal)

        audit.append({
            "feedback_id": feedback_id,
            "iteration": record.get("iteration"),
            "reference_asset_id": record.get("reference", {}).get("asset_id"),
            "reference_hash": record.get("reference", {}).get("immutable_hash"),
            "candidate_score_hash": record.get("candidate", {}).get("score_hash"),
            "review_status": record.get("review_status"),
            "accepted_signals": sorted(set(accepted_for_record)),
            "ignored_findings": ignored_findings,
        })
        known_feedback_ids.add(feedback_id)
        report["accepted_feedback"].append({
            "feedback_id": feedback_id,
            "signals": sorted(set(accepted_for_record)),
            "ignored_findings": ignored_findings,
        })

    updated["observed_weakness_signals"] = sorted(observed)
    updated["rsl_feedback_records"] = audit
    return {"progress": updated, "integration_report": report}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--curriculum", required=True)
    parser.add_argument("--progress", required=True)
    parser.add_argument("--feedback", required=True, nargs="+",
                        help="One or more RSL feedback JSON files")
    parser.add_argument("--output", required=True,
                        help="Write a new progress JSON; input is never overwritten")
    args = parser.parse_args()

    curriculum = load_json(args.curriculum)
    progress = load_json(args.progress)
    feedback = [load_json(path) for path in args.feedback]
    result = integrate_feedback(curriculum, progress, feedback)
    Path(args.output).write_text(
        json.dumps(result["progress"], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(result["integration_report"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
