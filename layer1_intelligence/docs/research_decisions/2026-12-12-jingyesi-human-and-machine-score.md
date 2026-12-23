Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# 《静夜思》 Human and Machine Score v0.2

**Date:** 2026-12-12  
**Branch:** `research/three-layer-agi`

## Deliverables

- Human-readable music-score-inspired PDF: `libai_jingyesi_kaishu_human_score_v0.2.pdf`
- Machine-readable JSON: `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_machine_score_v0.2.json`

## Score design

The poem is organized as four verse systems, each with five character beats. Each character occupies one beat cell. A phrase boundary and cadence are marked after each five-character verse. The proposed page layout uses four vertical columns, read right-to-left and top-to-bottom.

The human score communicates character placement, beat, phrase cadence, qualitative brush instructions and evidence status. The machine score stores the same work, script, layout, verse systems, per-character beat positions, rhythm and semantic performance fields.

## Limitations and evidence policy

This is a structured teaching-score draft, not yet a complete stroke-executable score. Per-character stroke sequences are explicitly marked `untranscribed`, and character-structure annotations remain pending. The machine execution status is blocked until verified stroke sequences, reviewed structures, a target brush model and a page coordinate system are provided.

Relative beat durations are pedagogical choices, not measured historical performance. Whole-work expressive cues are editorial interpretations. Static images must not be used to infer historical pressure, brush angle, speed, pen-lift timing or trajectory.

## Next milestone

Verify and transcribe the stroke sequence for each unique character, annotate its Kaishu structure, then compile the score through Layer 3 into brush geometry and timed execution. Validate the rendered page against standard Kaishu teaching examples and expert review.
