<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# First Masterwork-Based Kaishu Experiment: Yan Zhenqing

**Date:** 2026-12-18  
**Branch:** `research/three-layer-agi`  
**Status:** Design decision and source-rights review; image acquisition and score authoring remain pending.

## Decision

Replace the first beginner-Kaishu demonstration based on Li Bai's 《静夜思》 with a masterwork-based experiment that studies a famous calligrapher's authentic historical work through a rights-cleared reproduction.

The first master is **Yan Zhenqing (颜真卿)**. The selected first reference witness is **《颜家庙碑》 (Yan Family Temple Stele)**, using The Metropolitan Museum of Art object **1977.375.14a–d**. The Met object page identifies Yan Zhenqing, describes the image as a 20th-century rubbing of a stele dated 780, and labels the image Public Domain/Open Access. The Met's Open Access policy permits use of designated images, including commercial and noncommercial use, without permission or fee.

This is a specific later rubbing witness, not the original Tang stele and not an autograph sheet. The project must preserve this distinction and record the scholarly questions about transmission/authenticity rather than treating every rubbing as equivalent.

## Why not immediately use 《多宝塔碑》?

The Smithsonian Freer object F1976.26 is an attractive and well-attributed Yan Zhenqing Kaishu reference. However, its archived object page currently displays both a CC0 statement and a separate “Usage Conditions Apply” restriction, while the current National Museum of Asian Art collection page also says “Usage Conditions Apply.” The rights status of the specific downloadable media is therefore ambiguous. Do not download, commit, redistribute, or use its pixels in a released corpus until the Smithsonian clarifies the applicable media terms.

The NPM IIIF object previously considered is also not automatically cleared merely because the underlying historical calligraphy is public domain. A modern scan/reproduction requires its own rights review.

## Rights and provenance rules

- The selected Met image is the only first-experiment image source currently marked as approved for download, based on the object page's Public Domain/Open Access designation.
- Download the image from the Met object page/API, not from an unrelated repost or third-party scan.
- Preserve the original downloaded bytes unchanged.
- Record source URL, object number, artist/work attribution, witness date/type, image dimensions, file size, retrieval date, license statement, attribution/credit line, and SHA-256.
- Keep crops, contrast adjustments, binarization, segmentation, and annotations as derived files; never overwrite the original.
- If a license label or source term changes, pause distribution and re-evaluate.

## Experiment workflow

1. Acquire and checksum the Met Open Access image for 《颜家庙碑》.
2. Inspect the complete rubbing and establish page/column/character indexing without inventing missing content.
3. Separate general Kaishu knowledge from Yan-specific observations.
4. Record source-observed character forms, stroke families, stroke order, character structure, spacing, line arrangement, page composition, and rhythm, each with evidence status.
5. Keep uncertain or non-visible facts explicitly unknown. Do not infer exact pressure, speed, brush angle, pen lifts, or physical trajectories from a static image alone.
6. Author the Layer-2 CWSR notation instance from the selected witness.
7. Compile and render it in Layer 3, then compare the output with the reference and export provenance-rich RSL feedback.
8. Use the learned, validated Kaishu knowledge in a later experiment to author new text, including Li Bai's 《静夜思》.

## Three-layer responsibilities

- **Layer 1 — Intelligence:** acquire rights-cleared references, curate traditional calligraphy knowledge, distinguish observations from inferences, and author notation instances.
- **Layer 2 — Notation:** store the human-readable and machine-readable CWSR notation and its versioned evidence/provenance.
- **Layer 3 — Implementation:** interpret, compile, render/simulate, compare, and export RSL feedback.

The three-layer architecture is unchanged.

## Files and status

- Updated `layer1_intelligence/notation_authoring/reference_source/yan_zhenqing_training/corpus.json` to select the Met Yan Family Temple Stele image as the first rights-cleared reference and to flag the Smithsonian Duobaota media-rights conflict.
- Updated `layer1_intelligence/notation_authoring/reference_resources/kaishu_exemplar_catalogue.json` to make Yan Zhenqing's Yan Family Temple Stele the primary reference and Duobaota an alternate pending rights clarification.
- [PENDING] Download the official Met image, record SHA-256 and image metadata, and add it under the Yan Zhenqing reference-source directory.
- [PENDING] Transcribe the work and author the first masterwork-based Layer-2 JSON/PDF/SVG score.
- [PENDING] Add source-specific validation and RSL comparison records.
- [PENDING] Keep Li Bai 《静夜思》 as the later new-text transfer experiment; do not delete its existing score or historical research record.

## References

- The Met, Yan Family Temple Stele: https://www.metmuseum.org/art/collection/search/64029?showOnly=openAccess
- The Met, Open Access image/data FAQ: https://www.metmuseum.org/policies/frequently-asked-questions-image-and-data-resources
- Smithsonian, Duobao Pagoda Stele F1976.26: https://asia-archive.si.edu/object/F1976.26/
- Smithsonian, National Museum of Asian Art image services and permissions: https://asia.si.edu/research/research-resources/image-services-and-permissions/
- NPM research publication relevant to transmission/authenticity questions: https://www.npm.gov.tw/NewChineseArtDownload.ashx?bid=4016

All changes remain on `research/three-layer-agi`; `master` is untouched.
