Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# RSL Feedback Intake

The exporter converts a Layer-3 RSL controller result into review-pending Layer-1 feedback records. It preserves metrics and hashes, but does not infer classifications, evidence status, or curriculum weakness mappings.

Run from the repository root:

```bash
python layer1_intelligence/learning/feedback/export_rsl_run.py \
  --run path/to/rsl-run.json \
  --output-dir path/to/layer1-feedback \
  --reference-asset-id your-immutable-reference-id \
  --reference-sha256 ACTUAL_REFERENCE_IMAGE_SHA256
```

The reference SHA-256 must be the actual immutable source-image hash, not the controller descriptor hash. Unsupported classifications remain unclassified/unspecified/unresolved.

A human reviewer must inspect the findings, supply explicit `curriculum_weakness_signals`, and set `review_status` to `accepted` before the curriculum adapter may integrate them. See `../curricula/README.md` for the full sequence and safety gates.
