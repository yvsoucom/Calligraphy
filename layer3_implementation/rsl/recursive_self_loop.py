# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

"""Recursive Self-Loop (RSL) controller for notation-to-simulation refinement.

The controller orchestrates Layer-1 and Layer-3 callbacks:
    Layer-2 score -> detailed instance/simulation -> reference comparison
    -> evidence-labelled feedback -> revised candidate.

It does not implement image registration, stroke geometry, or notation authoring.
Those remain replaceable domain operations. The source reference is immutable;
generated output is never used as the ground-truth target.
"""
from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from typing import Any, Callable


class RSLConfigurationError(ValueError):
    """Invalid RSL configuration or callback output."""


def stable_digest(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"), default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _validate_metrics(metrics: dict) -> dict[str, float]:
    if not isinstance(metrics, dict) or not metrics:
        raise RSLConfigurationError("comparison must return non-empty metrics")
    normalized = {}
    for name, value in metrics.items():
        if not isinstance(value, (int, float)) or not 0.0 <= float(value) <= 1.0:
            raise RSLConfigurationError(f"metric {name!r} must be in [0, 1]")
        normalized[str(name)] = float(value)
    return normalized


def _weighted_score(metrics: dict[str, float], weights: dict[str, float]) -> float:
    unknown = set(weights) - set(metrics)
    if unknown:
        raise RSLConfigurationError(f"weights refer to absent metrics: {sorted(unknown)}")
    if not weights or any(not isinstance(v, (int, float)) or v < 0 for v in weights.values()):
        raise RSLConfigurationError("objective weights must be non-negative and non-empty")
    total = sum(float(v) for v in weights.values())
    if total <= 0:
        raise RSLConfigurationError("objective weights must have a positive sum")
    return sum(metrics[k] * float(v) for k, v in weights.items()) / total


def run_recursive_self_loop(
    *,
    source_score: dict,
    reference_descriptor: dict,
    compile_and_simulate: Callable[[dict, int], dict],
    compare_to_reference: Callable[[dict, dict, int], dict],
    revise_candidate: Callable[[dict, dict, int], dict],
    objective_weights: dict[str, float],
    target_score: float = 0.95,
    max_iterations: int = 8,
    stagnation_limit: int = 3,
) -> dict:
    """Run a bounded RSL cycle.

    compile_and_simulate(score, iteration) returns detailed_instance,
    simulation_artifact, and provenance.
    compare_to_reference(reference, simulation, iteration) returns metrics,
    discrepancies, and optional comparison_metadata.
    revise_candidate(score, feedback, iteration) returns a new score candidate.

    Metrics are similarities (1 is best), normalized to [0, 1].
    """
    if not isinstance(source_score, dict) or not source_score:
        raise RSLConfigurationError("source_score must be a non-empty object")
    if not isinstance(reference_descriptor, dict) or not reference_descriptor:
        raise RSLConfigurationError("reference_descriptor must identify the fixed source")
    if not 0.0 < target_score <= 1.0:
        raise RSLConfigurationError("target_score must be in (0, 1]")
    if max_iterations < 1 or stagnation_limit < 1:
        raise RSLConfigurationError("iteration and stagnation limits must be positive")

    reference_hash = stable_digest(reference_descriptor)
    current_score = deepcopy(source_score)
    seen = {stable_digest(current_score)}
    history = []
    best = None
    stagnation = 0
    stop_reason = "maximum_iterations_reached"

    for iteration in range(1, max_iterations + 1):
        if stable_digest(reference_descriptor) != reference_hash:
            raise RSLConfigurationError("reference descriptor changed during the run")

        generated = compile_and_simulate(deepcopy(current_score), iteration)
        if not isinstance(generated, dict):
            raise RSLConfigurationError("compile_and_simulate must return an object")
        for field in ("detailed_instance", "simulation_artifact", "provenance"):
            if field not in generated:
                raise RSLConfigurationError(f"simulation result missing {field!r}")

        comparison = compare_to_reference(
            deepcopy(reference_descriptor),
            deepcopy(generated["simulation_artifact"]),
            iteration,
        )
        if not isinstance(comparison, dict) or "metrics" not in comparison:
            raise RSLConfigurationError("comparison must return metrics")
        metrics = _validate_metrics(comparison["metrics"])
        objective = _weighted_score(metrics, objective_weights)
        feedback = {
            "feedback_id": f"rsl-feedback-{iteration:03d}",
            "iteration": iteration,
            "source_score_hash": stable_digest(current_score),
            "reference_hash": reference_hash,
            "simulation_hash": stable_digest(generated["simulation_artifact"]),
            "detailed_instance_hash": stable_digest(generated["detailed_instance"]),
            "metrics": metrics,
            "objective_score": round(objective, 8),
            "discrepancies": deepcopy(comparison.get("discrepancies", [])),
            "comparison_metadata": deepcopy(comparison.get("comparison_metadata", {})),
            "provenance": {
                "kind": "reference_comparison",
                "reference_is_fixed": True,
                "generated_output_is_not_ground_truth": True,
                "review_status": "machine_generated_pending_review",
            },
        }
        record = {
            "iteration": iteration,
            "score_hash": feedback["source_score_hash"],
            "detailed_instance": deepcopy(generated["detailed_instance"]),
            "simulation_artifact": deepcopy(generated["simulation_artifact"]),
            "simulation_provenance": deepcopy(generated["provenance"]),
            "feedback": feedback,
        }
        history.append(record)

        if best is None or objective > best["objective_score"]:
            best = {
                "objective_score": objective,
                "iteration": iteration,
                "score": deepcopy(current_score),
                "record_index": len(history) - 1,
            }
            stagnation = 0
        else:
            stagnation += 1

        if objective >= target_score:
            stop_reason = "target_score_reached"
            break
        if stagnation >= stagnation_limit:
            stop_reason = "stagnation_limit_reached"
            break

        revised = revise_candidate(deepcopy(current_score), deepcopy(feedback), iteration)
        if not isinstance(revised, dict) or not revised:
            raise RSLConfigurationError("revise_candidate must return a non-empty score")
        candidate_hash = stable_digest(revised)
        if candidate_hash in seen:
            stop_reason = "candidate_cycle_detected"
            break
        seen.add(candidate_hash)
        current_score = revised

    best_record = history[best["record_index"]] if best is not None else None
    return {
        "rsl_version": "0.1.0",
        "run_id": f"rsl-{reference_hash[:16]}",
        "source_score_hash": stable_digest(source_score),
        "reference_hash": reference_hash,
        "reference_descriptor": deepcopy(reference_descriptor),
        "objective_weights": deepcopy(objective_weights),
        "target_score": target_score,
        "best_iteration": best["iteration"] if best else None,
        "best_objective_score": round(best["objective_score"], 8) if best else None,
        "best_score": deepcopy(best["score"]) if best else None,
        "best_result": deepcopy(best_record),
        "iteration_count": len(history),
        "stop_reason": stop_reason,
        "history": history,
        "limitations": [
            "The objective is only as reliable as the supplied reference comparator.",
            "High similarity does not establish historical authenticity or artistic correctness.",
            "Machine feedback must be reviewed before changing verified Layer-1 knowledge.",
            "The reference descriptor must identify the original image and fixed crop/alignment policy.",
        ],
    }
