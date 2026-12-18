<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# Calligraphy Reference Corpus Reorganization

**Date:** 2026-12-19  
**Branch:** `research/three-layer-agi`

## Decision

Move shared calligraphy reference resources out of the notation-authoring package and into the shared Layer-1 knowledge source area:

`layer1_intelligence/knowledge/sources/calligraphy/`

The canonical hierarchy is by calligrapher, then work/source witness. General stroke standards, bibliographic records, acquisition utilities, and catalogues remain in shared sibling directories rather than being attributed to an individual master.

## Migration map

- Wang Xizhi: `calligraphers/wang_xizhi/works/kuai_xue_shi_qing/`
- Yan Zhenqing: `calligraphers/yan_zhenqing/works/<work_id>/`
- Huaisu: `calligraphers/huaisu/works/autobiography/`
- He Shaoji: `calligraphers/he_shaoji/works/clerical_script_horizontal/`
- Deng Shiru: `calligraphers/deng_shiru/works/xunzi_seal_script/`
- Cross-master catalogues: `catalogues/`
- Bibliographic source registry: `source_registry/`
- General stroke knowledge and standards: `foundations/`
- Data acquisition and extraction snapshots: `acquisition/`
- JSON contracts: `schemas/`

## Asset preservation and rights

All existing Git blobs from the former `layer1_intelligence/notation_authoring/reference_source/` subtree were reused by SHA where possible. The two Yan Zhenqing training images, the Met comparative image of 多寶塔碑, and the Wang Xizhi 快雪時晴帖 image were moved without modifying their binary contents.

The Yan corpus retrieval report records:
- Smithsonian F1976.26 多寶塔碑 rubbing: SHA-256 `b88221fa24084d059bb9956fab7a144b8f003e173dc40cc82df8967fa8067707`; retain as archival research material only while individual media rights are unresolved.
- Met 1977.375.14a–d 顏家廟碑 rubbing: SHA-256 `cddd29cfe88163bb2c4e57b95632cf8d013c5b687418f08fdb891248063941fd`; Open Access/Public Domain as stated by the Met, while historical transmission/authenticity remains a separate scholarly question.

The moved Wang image's exact source-asset hash and reuse-rights match remain unverified; its metadata explicitly records that uncertainty. The Met comparative 多寶塔碑 image was moved as an existing asset, but its SHA-256 remains to be calculated locally.

No image was newly downloaded, transformed, cropped, or deleted during this migration. No unlicensed asset was newly approved for training or redistribution.

## Code and documentation updates

- Updated the Yan downloader to store work-specific images under `works/<work_id>/images/` and refuse to overwrite an existing original.
- Updated the Yan corpus manifest and retrieval report with current local paths and existing asset hashes.
- Updated the comparative-reference downloader to require an explicit per-record `download_allowed: true` decision and route files into calligrapher/work folders.
- Updated curriculum, project README, learning roadmap, knowledge catalogue, and notation-authoring documentation to use the canonical source path.
- Preserved historical paths in the consolidated dialogue log as historical records; this decision report is the current migration record.

## Validation and limitations

- Existing source blobs were reused rather than re-encoded, preserving their Git object identity.
- The migration is performed through Git tree operations; no local Python runtime or repository test suite was available in this session.
- JSON syntax and path references were reviewed during construction, but automated schema validation and downloader execution remain to be run locally.
- The existing Yan corpus manifest retains its rights gates; the previously acquired Smithsonian image is not reclassified as cleared merely because it is present in the repository.

## Follow-up

1. Run JSON parsing and schema validation across all new calligrapher/work records.
2. Calculate SHA-256 for the Wang Xizhi and Met 多寶塔碑 images locally and complete their asset metadata.
3. Verify the exact reuse terms for the previously acquired Smithsonian F1976.26 image.
4. Update any local untracked reference directories only after comparing their contents and provenance with the migrated tracked corpus.
