<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# Calligraphy Reference Knowledge Sources

Canonical Layer-1 repository for source witnesses, institutional records, rights/provenance, and reusable calligraphy reference knowledge.

## Organization

- `calligraphers/<calligrapher_id>/`: one directory per historical calligrapher.
- `calligraphers/<id>/works/<work_id>/`: one directory per work or identified source witness, with metadata and immutable original images.
- `catalogues/`: cross-calligrapher indexes and comparative exemplar catalogues.
- `source_registry/`: shared bibliographic and institutional source register.
- `foundations/`: general stroke knowledge and published standard datasets; these are not attributed to a specific calligrapher.
- `foundations/gf0013_2009_independent_character_standard.json`: GF 0013—2009 modern independent-character classification authority and project evidence policy.
- `acquisition/`: scripts and source snapshots used to obtain or extract data.
- `schemas/`: versionable JSON Schema contracts.

## Evidence and rights rules

1. A calligrapher attribution, work identification, source witness, and digital asset are separate facts.
2. Preserve the exact witness type (original, rubbing, copy, reproduction, scan) and institutional accession.
3. Preserve license, rights status, attribution, source URL, retrieval date, and SHA-256 for each acquired asset where available.
4. Do not redistribute or train on an image merely because it is publicly viewable. Require explicit asset-level reuse permission.
5. Keep originals immutable. Crops, enhancements, segmentation, and annotations are derivatives with parent-asset references.
6. Do not infer stroke order, pressure, speed, brush angle, or trajectory from a static image alone.
7. Mark historical authenticity and scholarly disputes independently of museum attribution.
8. Missing assets remain metadata-only records; do not fabricate local files or hashes.

## Current corpus

- Wang Xizhi — 快雪時晴帖.
- Yan Zhenqing — 顏家廟碑, 多寶塔碑, 大字麻姑仙壇記, 顏勤禮碑.
- Huaisu — 自敘帖.
- He Shaoji — 清何紹基隸書橫幅.
- Deng Shiru — 《荀子》古文篆書軸.

A work record does not imply that its image is downloaded, rights-cleared, or expert-reviewed. See each `work.json` and the Yan corpus manifest for exact status.
