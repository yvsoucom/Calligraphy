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


## CWSR simulation bridge

cwsr_simulator.py reads the canonical nested event path at systems[].characters[].stroke_plan.stroke_events[] and emits a separate Layer-3 implementation instance. It calls the existing StrokePhysics.simulate_gesture_v2 and SVGRenderer.render_ink components and produces one SVG artifact per character.

Geometry is supplied through a provider:
- A source-observed provider may be used only when paths are actually traced from the cited reference image.
- A knowledge-derived provider must identify its Layer-1 rule/source.
- procedural_seed_geometry is included only as a low-confidence (0.05) bootstrap candidate for exercising the simulation backend. It spreads stroke families into generic paths; it is not a character reconstruction and must not be treated as a plausible final result without reference comparison and refinement.
- If the provider returns no geometry, the event remains unresolved and is not rendered.

The implementation-instance schema is at schemas/implementation-instance.schema.json. The feedback contract remains in Layer 1 at notation_authoring/feedback_schema/rsl_feedback.schema.json.

## Export controller history as Layer-1 feedback

The controller result now includes the reference descriptor and a canonical
hash of each detailed implementation instance. Export each iteration into a
separate Layer-1 feedback JSON record:

```bash
python layer1_intelligence/notation_authoring/feedback_schema/export_rsl_run.py \
  --run path/to/rsl-run.json \
  --output-dir path/to/layer1-feedback \
  --reference-asset-id your-immutable-reference-id \
  --reference-sha256 ACTUAL_REFERENCE_IMAGE_SHA256
```

The reference SHA-256 must identify the actual immutable source image. The
controller's hash of the reference descriptor is not an image hash and must
not be substituted. The asset ID and SHA-256 may instead be included in the
controller's `reference_descriptor`.

The exporter preserves the iteration metrics and score/implementation/
simulation hashes. Discrepancies without explicit supported classification are
exported as `unclassified_machine_finding`, `unspecified` scope, and
`unresolved` evidence. Every record starts with
`machine_generated_pending_review`. The exporter deliberately does not
assign curriculum weakness signals.

A reviewer must inspect the source comparison, assign supported finding type,
scope, and evidence status, and only then set the appropriate review state.
For curriculum integration, the reviewer must additionally add explicit
`curriculum_weakness_signals` values that exist in the active curriculum and
set top-level `review_status` to `accepted`. Use the Layer-1 adapter only
after that review step.


## Independent learning case study: Li Bai's 《静夜思》

Layer 1's source-grounded Kaishu study is recorded in
`layer1_intelligence/notation_system_develop/knowledge/self_study_li_bai_jingyesi_kaishu_v1.md`.
It synthesizes institutional and university sources, applies the principles to the
current 20-character score, and records the RSL experiment protocol and blockers.

The current whole-poem RSL experiment is **blocked pending a lawful fixed reference**:
the reference manifest has no locally acquired immutable image, SHA-256, or character
crop boxes. The currently listed exact-poem candidate has unresolved reuse rights.
Do not report similarity metrics or treat procedural seed geometry as a completed
calligraphy reconstruction. The comparator's geometric metrics are not judgments of
historical authenticity or artistic quality. See the study record for the required
reference acquisition, annotation, feedback review, and candidate-revision sequence.

 
The first-character research output is
`layer1_intelligence/notation_system_develop/knowledge/self_study_li_bai_jingyesi_kaishu_char01_chuang_output.json`.
It is suitable as a source-grounded Layer-1 input for a future candidate revision,
but it contains no glyph-specific geometry. Do not pass its symbolic sequence to
a renderer as if it were a completed stroke trajectory.

 
The first source-grounded Layer-2 candidate is
`layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.8.0_candidate.json`.
It adds dictionary-supported component-form evidence for 床 while preserving
unknown brush and geometry fields. It is a pending-review score candidate, not
a simulated RSL result.
