# Recursive Self-Loop (RSL)

Copyright (c) 2025-2026 Lican Huang. Licensed under MIT.

RSL is the iterative research and optimization process for the entire calligraphy notation pipeline, not merely renderer tuning.

## Loop

1. Layer 1 researches calligraphy knowledge, develops notation, and authors a reference-grounded score.
2. Layer 2 stores the versioned notation contract and machine-readable score.
3. Layer 3 interprets the score, creates a detailed implementation instance, and simulates it.
4. Compare the simulation against the fixed original reference image.
5. Route evidence-labelled feedback to Layer 1. Accepted changes produce the next candidate.
6. Repeat until a target is reached, improvement stagnates, a candidate cycle is detected, or the iteration budget is exhausted.

## Optimization principles

- Keep the original reference image immutable during a run.
- Keep the authored Layer-2 score immutable; revisions create versioned candidates.
- Separate notation/knowledge refinement from implementation-profile and renderer tuning.
- Use multiple objective dimensions rather than one undifferentiated pixel score.
- Compare at matching scales: page, line, character, component, and stroke.
- Record alignment/crop policy, metric definitions, weights, confidence, and provenance.
- Never convert missing or unobservable metrics into zero-valued evidence.
- Distinguish observed discrepancies, machine measurements, inferences, simulation limitations, and unresolved findings.
- Keep machine-generated feedback pending review before changing verified Layer-1 knowledge.
- Preserve the best candidate and full iteration history.

## Objective dimensions

A first objective may combine only metrics supported by the reference and implementation:

- structural/topological agreement (stroke count, order, component relations);
- character silhouette and occupied-region similarity;
- stroke placement and direction agreement;
- relative proportion, spacing, and negative-space agreement;
- ink appearance (width, density, edge texture), only where capture supports fair comparison.

Do not optimize pixel similarity alone. It can reward superficial texture matching while structural notation is wrong. Missing or uncertain ground truth is unavailable, not guessed.

## Current implementation boundary

recursive_self_loop.py provides bounded orchestration, deterministic hashing, metric validation, weighted objective scoring, stagnation detection, candidate-cycle detection, and full iteration history. It accepts simulation and comparison callbacks so those methods can evolve independently.

It does not yet connect CWSR JSON to the legacy stroke renderer or implement image registration/comparison. Existing layer3_implementation/real_calligraphy supplies reusable stroke physics and SVG ink rendering, but its character renderer expects geometry-bearing stroke objects. Current CWSR records contain primary stroke families and source provenance while detailed geometry is intentionally absent. The bridge must create a separate detailed implementation instance and mark procedural geometry as procedural—not source-traced.

## Stage policy

No tests or CI runs are part of this research stage. Work on research/three-layer-agi; do not modify master.
