Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Five-Script Exemplar Score Drafts — Batch 01

**Status:** Draft review package, version 0.1.0; direct-image annotation and practitioner review pending.  
**Branch:** `research/three-layer-agi`

## Purpose

This directory contains paired machine-readable and human-readable CWSR score instances for the five script exemplars registered in `layer2_notation/notation_system/taxonomy/five_script_exemplar_annotation_batch_01.json`.

Each pair shares one stable score ID. The JSON is canonical; the Markdown review sheet is its human-readable companion. The Markdown sheets are review/proofing views, not independently authored alternatives. A PDF compiler output has not yet been generated for this batch.

## Paired instances

| Script | Exemplar | Occurrences | Machine-readable JSON | Human-readable review sheet |
|---|---|---:|---|---|
| 楷書 | 顏真卿《多寶塔碑》 | 15 | [JSON](kaishu_exemplar_score_v0.1.0.json) | [Human score](kaishu_exemplar_human_score_v0.1.0.md) |
| 行書 | 王羲之傳《快雪時晴帖》 | 10 | [JSON](xingshu_exemplar_score_v0.1.0.json) | [Human score](xingshu_exemplar_human_score_v0.1.0.md) |
| 草書 | 懷素《自敘帖》 | 11 | [JSON](caoshu_exemplar_score_v0.1.0.json) | [Human score](caoshu_exemplar_human_score_v0.1.0.md) |
| 隸書 | 何紹基《清何紹基隸書橫幅》 | 10 | [JSON](lishu_exemplar_score_v0.1.0.json) | [Human score](lishu_exemplar_human_score_v0.1.0.md) |
| 篆書 | 鄧石如《荀子》宥坐篇軸 | 12 | [JSON](zhuanshu_exemplar_score_v0.1.0.json) | [Human score](zhuanshu_exemplar_human_score_v0.1.0.md) |

**Total:** 58 occurrence records across five paired score instances.

## Representation contract

- Canonical hierarchy: `pages[].lines[].characters[]`.
- The schema-required `systems[]` array is a compatibility projection of the canonical page/line structure. It is generated from the same line data and must not be edited independently.
- One character occurrence is represented per character record. Repeated glyphs must remain separate occurrences.
- `stroke_plan.stroke_events` is empty until a stroke inventory is supported by direct witness annotation.
- WORK component candidates are preserved as candidate identities only. They are not asserted to be historical decomposition or visible script-specific segmentation.
- RHYTHM and PERFORMANCE are explicitly unspecified in this first batch. They are peer notation domains, not inferred from the static image or text.
- The sequence container preserves excerpt order only. It does not claim that the excerpt occupies one historical calligraphic line.
- Provenance distinguishes the selected image witness from any parallel transcription witness. Rights apply to the exact digital rendition.

## Current limitations

- Exact image renditions have not been downloaded into the repository.
- Character crop coordinates and crop hashes are absent.
- Script-specific allographs, visible component boundaries and stroke sequences remain pending.
- Historical lineation, page composition, rhythm and performance have not been transcribed.
- No PDF has been compiled from these instances yet.
- The current check parsed all five JSON files and checked their required top-level and nested CWSR contract fields and occurrence counts. This was a structural authoring check, not a formal JSON Schema validator, CI run, renderer integration test or practitioner review.

## Next stage

1. Acquire the exact permitted source image renditions and record dimensions, retrieval date, SHA-256 and rights/attribution.
2. Align each occurrence record with a direct character crop from its named witness.
3. Annotate visible component boundaries, script-specific allographs and uncertainty; keep modern component identity candidates separate.
4. Add stroke sequence only after direct visual review and appropriate domain/source checks.
5. Extend the PDF renderer to compile the three agreed views from these canonical JSON scores: page overview, multi-character line score and one-character-per-row detail.
6. Add formal JSON Schema validation, regression tests and JSON-to-human-view consistency checks.
