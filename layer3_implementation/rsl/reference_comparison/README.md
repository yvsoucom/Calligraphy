Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Whole-poem reference comparison
This module defines a reproducible comparison workflow for all 20 characters of Li Bai's 《静夜思》 in the current beginner Kaishu score.

## Artifacts

- `../generated/libai_jingyesi_whole_poem_candidate_batch.json`: Layer-3 bootstrap candidates for all score characters.
- `libai_jingyesi_reference_manifest.json`: immutable-reference policy and 20 character crop slots.
- `compare_poem.py`: image loading, foreground extraction, uniform-scale/translation registration, and geometric similarity metrics.

## Current state

The score contains 20 poem character instances. The source score has primary stroke-family sequences for most characters, but the events for 疑、霜、望 have no resolved family labels. The title character 静 is not part of the poem body. Those missing events remain unresolved; no stroke family is guessed.

The generated batch is deliberately a procedural seed, not a glyph-specific calligraphy reconstruction. Every generated path is marked `procedural_generated` with confidence 0.02. It must not be presented as a completed rendering or used as ground truth.

No original reference image has yet been selected. Therefore the manifest remains `reference_assets_not_yet_selected`, all crop boxes are null, and no similarity scores are reported. This is an explicit blocked state, not a zero score.

## Supplying the reference

1. Select one fixed Kaishu exemplar image for the whole poem. Record its repository asset path and SHA-256 in the manifest's `reference_asset`.
2. Supply character bounding boxes in source-image pixel coordinates as `reference_bbox` for each of the 20 poem character instances. Repeated characters need separate boxes.
3. Supply corresponding candidate-image boxes as `candidate_bbox` after the complete poem candidate has been rendered.
4. Run `compare_poem(reference_path, candidate_path, crop_manifest, output_path)`.

The comparator registers each crop by foreground bounding box, uniform scaling, and translation. It reports silhouette IoU, symmetric Chamfer similarity, projection similarity, and a weighted composite. Whole-work and character comparisons are supported. Line aggregation can be computed from the character records. Component/stroke metrics are intentionally omitted until reliable segmentation and correspondence are supplied.

## Interpretation

Metrics measure geometric agreement only. They do not establish historical authenticity, stylistic correctness, or artistic quality. Reference images remain immutable during an RSL run. Machine findings remain pending human review before any verified Layer-1 knowledge or Layer-2 score is changed.

## Stage policy

This is research-stage implementation. Tests and CI were not run.
