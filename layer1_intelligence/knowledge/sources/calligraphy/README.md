<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# Calligraphy Reference Knowledge Sources

Canonical Layer-1 repository for source witnesses, institutional records, rights/provenance, and reusable calligraphy reference knowledge.

## Organization

- `calligraphers/<calligrapher_id>/`: one directory per historical calligrapher.
- `calligraphers/<id>/works/<work_id>/`: one directory per work or identified source witness, with metadata; only rights-cleared images are stored.
- `catalogues/`: cross-calligrapher indexes and comparative exemplar catalogues.
- `source_registry/`: shared bibliographic and institutional source register.
- `foundations/`: project-authored general stroke knowledge and policy records; source datasets are not bundled unless their terms are cleared for this repository.
- `acquisition/`: project-authored adapters and instructions; restricted third-party snapshots and derived datasets are not stored here.
- `schemas/`: versionable JSON Schema contracts.

## MIT-only resource admission and evidence rules

1. Project-authored code, schemas, taxonomy and prose are MIT-licensed. Third-party material is included only when it is public domain/CC0 or explicitly MIT-licensed and its provenance is recorded. A separately licensed resource is not silently relicensed under the root MIT license.
2. Bibliographic source metadata and external URLs may remain when the underlying source data are not redistributed.
3. Default to MIT/CC0/Public-Domain assets only. A permissive non-MIT resource (for example CC BY 4.0, Taiwan OGDL 1.0 or APL) may be admitted only under an explicit multi-license decision with its own notice and attribution; it must never be relabeled MIT. Do not bundle ShareAlike, non-commercial, unlicensed, or provenance-unclear content without a separate rights review.
4. A calligrapher attribution, work identification, source witness, and digital asset are separate facts.
5. Narrow authoring exception: CHISE-IDS and CJKVI `ids.txt` may be queried selectively at runtime as structural references for exact characters absent from the canonical Layer-2 character corpus. The composer does not bundle the datasets or persist raw source rows; it authors candidate component elements and preserves exact source lineage, file/revision, locator, license and content hash. These sources remain GPL/CHISE-licensed references and are not relicensed as MIT. The CJKVI `ids.txt` stream is CHISE-derived and must not be counted as independent corroboration.

## Evidence handling rules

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
