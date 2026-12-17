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

Copy the example progress file to a working progress record and update it only
when evidence has actually been acquired and checked. Record completed exercises
and human reviews only after the required work and review have occurred.
