<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# Calligraphy Curricula

Curriculum files describe progressive learning exercises. The selector recommends
one next exercise using prerequisites, declared evidence availability, exemplar
asset/rights state, human-review records, and observed weakness signals.

## Select the next exercise

From the repository root:

```bash
python layer1_intelligence/notation_authoring/curricula/select_next_exercise.py \
  --curriculum layer1_intelligence/notation_authoring/curricula/kaishu_jingyesi_foundation_v0.1.json \
  --progress layer1_intelligence/notation_authoring/curricula/kaishu_jingyesi_progress.example.json
```

The example progress file is intentionally empty. With no evidence or review
records, the selector should report that no exercise is currently eligible.
This is expected; it must not invent evidence or silently waive review.

## Route accepted RSL feedback into the curriculum

The adapter `rsl_feedback_to_curriculum.py` converts explicitly accepted
feedback into weakness signals. It requires each accepted finding to contain
an explicit `curriculum_weakness_signals` array. These identifiers must already
exist in the selected curriculum; unknown identifiers are reported and ignored.

Only feedback with top-level `review_status: "accepted"` is integrated.
Pending, merely human-reviewed but not accepted, and rejected records are
ignored. Findings marked `unresolved` are ignored. No signal is inferred from
free-text descriptions or metric names.

Example:

```bash
python layer1_intelligence/notation_authoring/curricula/rsl_feedback_to_curriculum.py \
  --curriculum layer1_intelligence/notation_authoring/curricula/kaishu_jingyesi_foundation_v0.1.json \
  --progress layer1_intelligence/notation_authoring/curricula/kaishu_jingyesi_progress.example.json \
  --feedback path/to/accepted-rsl-feedback.json \
  --output path/to/updated-progress.json
```

The adapter writes a new progress file and never overwrites its input. It records
feedback IDs, reference and candidate hashes, accepted signals, and ignored
findings for traceability. Reprocessing the same feedback ID is idempotent.
It does not mark exercises complete, record exercise review, or add evidence
sources. Those remain separate human-reviewed actions.

Run the selector against the resulting progress file to rank eligible exercises.
A weakness signal affects priority only; all prerequisites, evidence, exemplar
rights/assets, and exercise-review gates still apply.

The example progress file remains an empty starter state. No tests or CI are run
at this research stage.

## Export RSL controller output into Layer-1 feedback

Before using the curriculum adapter, convert the controller's run result into
formal feedback records:

```bash
python layer1_intelligence/notation_authoring/feedback_schema/export_rsl_run.py \
  --run path/to/rsl-run.json \
  --output-dir path/to/layer1-feedback \
  --reference-asset-id your-immutable-reference-id \
  --reference-sha256 ACTUAL_REFERENCE_IMAGE_SHA256
```

The reference SHA-256 must be the actual immutable source-image hash, not the
controller's descriptor hash. It can be stored in the reference descriptor or
provided explicitly. The exporter creates one pending-review file per RSL
iteration. Unsupported classifications default to unclassified/unspecified/
unresolved; no curriculum signal is inferred.

After a human reviewer has checked the findings, supplied explicit
`curriculum_weakness_signals`, and set `review_status` to `accepted`, use
the adapter above to update a new progress file. Thus the complete sequence is
RSL run → feedback export → human review → curriculum integration → exercise
selection.
