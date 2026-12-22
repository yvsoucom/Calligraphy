# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

"""Export an RSL controller result as review-pending Layer-1 feedback records.

The exporter preserves controller metrics and hashes. It does not infer
finding classifications, evidence status, or curriculum weakness mappings.
Unclassified discrepancies are exported as unresolved and require review.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


def stable_digest(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"), default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _description(discrepancy: Any) -> str:
    if isinstance(discrepancy, str):
        return discrepancy
    if isinstance(discrepancy, dict):
        for key in ("description", "message", "detail", "label"):
            value = discrepancy.get(key)
            if isinstance(value, str) and value.strip():
                return value
    return json.dumps(discrepancy, ensure_ascii=False, sort_keys=True, default=str)


def _finding(discrepancy: Any) -> dict[str, Any]:
    """Preserve explicit comparator labels; leave absent interpretation unresolved."""
    finding: dict[str, Any] = {
        "finding_type": "unclassified_machine_finding",
        "scope": "unspecified",
        "description": _description(discrepancy),
        "evidence_status": "unresolved",
        "confidence": None,
        "proposed_layer1_action": None,
        "source_refs": [],
        "curriculum_weakness_signals": [],
    }
    if not isinstance(discrepancy, dict):
        return finding

    allowed_types = {
        "observed_discrepancy", "uncertain_correspondence",
        "simulation_limitation", "notation_gap", "knowledge_gap",
        "possible_source_ambiguity", "unclassified_machine_finding",
    }
    allowed_scopes = {
        "whole_work", "page", "line", "character", "component", "stroke",
        "unspecified",
    }
    allowed_evidence = {
        "directly_observed", "machine_measured", "inferred", "unresolved",
    }
    if discrepancy.get("finding_type") in allowed_types:
        finding["finding_type"] = discrepancy["finding_type"]
    if discrepancy.get("scope") in allowed_scopes:
        finding["scope"] = discrepancy["scope"]
    if discrepancy.get("evidence_status") in allowed_evidence:
        finding["evidence_status"] = discrepancy["evidence_status"]
    target_id = discrepancy.get("target_id")
    if isinstance(target_id, str) or target_id is None:
        finding["target_id"] = target_id
    confidence = discrepancy.get("confidence")
    if isinstance(confidence, (int, float)) and 0 <= confidence <= 1:
        finding["confidence"] = float(confidence)
    action = discrepancy.get("proposed_layer1_action")
    if isinstance(action, str):
        finding["proposed_layer1_action"] = action
    refs = discrepancy.get("source_refs")
    if isinstance(refs, list) and all(isinstance(item, str) for item in refs):
        finding["source_refs"] = refs
    # Never copy curriculum mappings from unreviewed comparator output.
    return finding


def export_rsl_run(
    run: dict[str, Any],
    *,
    reference_asset_id: str | None = None,
    reference_sha256: str | None = None,
) -> list[dict[str, Any]]:
    reference = run.get("reference_descriptor")
    if not isinstance(reference, dict):
        raise ValueError(
            "RSL result lacks reference_descriptor; use a run created by the "
            "updated controller or provide the descriptor in the run JSON."
        )
    reference_asset = reference.get("reference_asset", {})
    if not isinstance(reference_asset, dict):
        reference_asset = {}
    asset_id = (
        reference_asset_id
        or reference.get("asset_id")
        or reference_asset.get("asset_id")
        or reference.get("manifest_id")
    )
    immutable_hash = (
        reference_sha256
        or reference.get("immutable_sha256")
        or reference.get("sha256")
        or reference_asset.get("sha256")
    )
    if not isinstance(asset_id, str) or not asset_id.strip():
        raise ValueError(
            "Reference asset ID is required. Add asset_id to reference_descriptor "
            "or pass --reference-asset-id."
        )
    if not isinstance(immutable_hash, str) or not immutable_hash.strip():
        raise ValueError(
            "Actual immutable reference SHA-256 is required. Add sha256 or "
            "immutable_sha256 to reference_descriptor, or pass --reference-sha256. "
            "The controller's descriptor hash is not a substitute for the image hash."
        )

    output = []
    run_id = run.get("run_id", "rsl-run")
    for record in run.get("history", []):
        raw = record.get("feedback", {})
        if not isinstance(raw, dict):
            continue
        iteration = raw.get("iteration", record.get("iteration"))
        feedback_id = raw.get("feedback_id") or f"{run_id}-iteration-{iteration}"
        detailed_hash = raw.get("detailed_instance_hash")
        if not detailed_hash and isinstance(record.get("detailed_instance"), dict):
            detailed_hash = stable_digest(record["detailed_instance"])
        simulation_hash = raw.get("simulation_hash")
        score_hash = raw.get("source_score_hash", record.get("score_hash"))
        if not all(isinstance(item, str) and item for item in
                   (detailed_hash, simulation_hash, score_hash)):
            raise ValueError(
                f"RSL history record {iteration!r} lacks required candidate hashes"
            )

        metrics = raw.get("metrics", {})
        if not isinstance(metrics, dict):
            raise ValueError(f"RSL metrics for iteration {iteration!r} must be an object")
        for name, value in metrics.items():
            if not isinstance(value, (int, float)) or not 0 <= value <= 1:
                raise ValueError(f"RSL metric {name!r} must be in [0, 1]")

        discrepancies = raw.get("discrepancies", [])
        if not isinstance(discrepancies, list):
            raise ValueError(f"RSL discrepancies for iteration {iteration!r} must be a list")

        output.append({
            "feedback_id": f"{run_id}-{feedback_id}",
            "iteration": int(iteration),
            "reference": {
                "asset_id": asset_id,
                "immutable_hash": immutable_hash,
                "crop": reference.get("crop"),
                "alignment_method": (
                    reference.get("alignment_method")
                    or raw.get("comparison_metadata", {}).get("registration")
                ),
            },
            "candidate": {
                "score_hash": score_hash,
                "detailed_instance_hash": detailed_hash,
                "simulation_hash": simulation_hash,
                "notation_system_version": reference.get("notation_system_version"),
            },
            "metrics": metrics,
            "findings": [_finding(item) for item in discrepancies],
            "review_status": "machine_generated_pending_review",
            "review_notes": (
                "Exported from RSL controller output. Classifications and evidence "
                "states must be reviewed; curriculum weakness mappings are intentionally empty."
            ),
            "created_by": "rsl_feedback_exporter",
        })
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, help="RSL controller result JSON")
    parser.add_argument("--output-dir", required=True,
                        help="Directory for one feedback JSON file per iteration")
    parser.add_argument("--reference-asset-id")
    parser.add_argument("--reference-sha256",
                        help="Actual SHA-256 of the immutable reference image")
    args = parser.parse_args()

    with Path(args.run).open("r", encoding="utf-8") as stream:
        run = json.load(stream)
    if not isinstance(run, dict):
        raise ValueError("RSL run file must contain a JSON object")

    records = export_rsl_run(
        run,
        reference_asset_id=args.reference_asset_id,
        reference_sha256=args.reference_sha256,
    )
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for record in records:
        safe_id = "".join(
            char if char.isalnum() or char in "-_" else "_"
            for char in record["feedback_id"]
        )
        target = output_dir / f"{safe_id}.json"
        target.write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    print(json.dumps({
        "exported_records": len(records),
        "output_dir": str(output_dir),
        "review_required": True,
        "records": [item["feedback_id"] for item in records],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
