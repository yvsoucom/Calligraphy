# Resource license audit — 2026-12-29

Branch audited: `research/three-layer-agi`  
Policy: project-authored code, schemas, taxonomy and prose are MIT. Third-party bundled resources retain their own licenses and attribution. A different license is not silently relicensed as MIT.

This is a repository hygiene decision, not a legal opinion. Where the exact asset license or provenance was missing or conflicting, the conservative result was removal from the branch pending clearance.

## Removed from the repository

| Resource | Recorded terms / problem | Disposition |
|---|---|---|
| CNS11643 snapshots: `CNS2UNICODE_Unicode_BMP.txt`, `CNS_stroke.txt`, `CNS_strokes_sequence.txt`; extracted `kuai_xue_shi_qing_stroke_reference.json`; and `character_stroke_sequences_cns11643_yan_family_temple_stele_excerpt.json` | Taiwan Open Government Data License 1.0. It allows reuse/sublicensing with explicit attribution and expressly declares compatibility with CC BY 4.0. It is not itself an MIT license; separate-license coexistence may be possible, but it was excluded under the strict single-MIT default used for this pass. | Removed raw snapshots and derived data. Kept source URL and license metadata only. |
| Hanzi Writer / Make Me a Hanzi derived `hanzi_writer_stroke_geometry_fallback.json` and `ARPHICPL.TXT` | Upstream distinguishes Arphic Public License for `graphics.txt` from LGPL-3.0-or-later for `dictionary.txt`; these are separate licenses, not MIT. They were excluded under the strict single-MIT default, not declared inherently incompatible with MIT-licensed code in a multi-license repository. | Removed derived geometry data and bundled APL text. Kept project-authored extraction code and metadata-only source description. |
| `li_bai_ids_crosscheck_v1.json` | Composite snapshot mixes CHISE-derived/CJKVI IDS data (GPL terms), BabelStone data without a blanket redistribution license, and Yi Bai MIT data. | Removed the mixed snapshot as a whole; kept bibliographic source/license registry entries. |
| GF 0011/0012/0013/0014 source PDFs and converted HTML/TXT | Official standards were locally copied, but no redistribution license was asserted for these exact copies. | Removed all four PDFs and their converted text/HTML copies. Official source URLs and metadata remain. |
| GF-derived import packages: `gf0011_gf0012_scope_metadata_v1.json`, `gf0013_independent_and_component_registries_v1.json`, `gf0014_component_inventory_514_candidates_v1.json`, `gf0014_structural_knowledge_v1.json` | Packages contain source-derived tables, row transcriptions, excerpts and/or OCR content from standards with no redistribution license established. | Removed. No claim is made that these source transcriptions were MIT-licensed. |
| GF 0023-2020 local data: `gf0023_2020_trusted_subset_v1.json`, `character_stroke_sequences_gf0023_2020.json` | No redistribution license was asserted for the exact standard or local transcriptions. Public accessibility alone is not reuse permission. | Removed local transcription package/data; source metadata and official URL remain. |
| Derived score artifacts: active Li Bai score and coverage report, Yan Family Temple score, legacy Li Bai v0.8/v1.0 JSON/PDF drafts, five script-exemplar JSON scores and five paired Markdown sheets, and the legacy Li Bai v0.5 test fixture | These artifacts embedded or depended on stroke/transcription data from GF standards, CNS11643, Hanzi Writer/Arphic, CHISE/CJKVI/BabelStone, or NPM/Palace Museum sources. | Removed; no active source-grounded Li Bai or Yan score remains in Layer 2. |
| Tracked `data/layer1_intelligence/knowledge.sqlite3` | Mixed-source database included imported rows and claims from the above uncleared standards and third-party datasets. The database is transitional and not the canonical JSON representation. | Removed the binary database from this branch. The historical schema code and table-to-JSON map remain; the database path is ignored. No DB export is represented as complete or lossless. |
| Smithsonian F1976.26 `duobao_pagoda_stele.jpg` | Exact image rights were conflicting; Smithsonian says assets marked Usage Conditions Apply are limited to personal/educational and other non-commercial fair-use contexts, unlike CC0 Open Access assets. | Removed image; kept object metadata, former SHA-256 and reason. |
| Wang Xizhi `快雪時晴帖` image | Exact local file provenance and reuse license were not verified. | Removed image; kept metadata-only source lead. |
| `reference_data/934675221.jpg` | No source, attribution, or license record could be identified in the repository. | Removed as untraceable. |
| Bundled TTF files: `DejaVuSans.ttf`, `FZWangXZXSJF.TTF`, `STFWXZKJW.TTF` | DejaVu uses its own font license, not MIT; the two FZ/STF font files had no adequate source/license record in the repository. | Removed all bundled fonts. Layer 3 now relies on the configured ReportLab built-in CID font. |

## Retained

- The Met Open Access/Public Domain image for 顏家廟碑 and the Met Open Access/Public Domain Duobao Pagoda image. The Met identifies Open Access images as CC0/unrestricted use; exact object-level Open Access labels are recorded in the work metadata.
- Project-authored CWSR schemas, taxonomy JSON, synthetic scenario fixtures, source metadata, source registries, and project-authored analysis/policy documents.
- Bibliographic metadata and links for GPL, APL, LGPL, CC BY-SA, Taiwan OGDL, and other non-MIT sources where no underlying third-party dataset is copied into the repository. These records are source leads, not bundled copies.

## Important boundaries

- The root MIT license covers project-authored material only; it does not relicense third-party content.
- Some permissive third-party licenses may coexist with MIT-licensed code if their separate terms and attribution are preserved; they are not thereby relicensed as MIT.
- Public-domain/CC0 assets are retained with provenance; they are not being claimed as original MIT works.
- CC BY, CC BY-SA, GPL, LGPL, APL, Taiwan OGDL, and unknown-rights sources are not silently relabeled MIT.
- Historical Git commits may still contain removed blobs. This audit does not rewrite repository history.
- The review is a repository hygiene decision, not a legal opinion.

## 2026-12-30 addendum — CJK character corpus source revision

The previous three-source importer configuration (Unihan, CHISE IDS, and CHISE-derived CJKVI IDS) is superseded. The current Layer-1 importer uses two pinned sources:

1. **Unicode Unihan 18.0** for character identity, properties, and language readings under Unicode License v3 (SPDX `Unicode-3.0`). This is permissive but is not MIT. Retain the Unicode license notice and source attribution.
2. **Yi Bai IDS `ids_lv0.txt`** at commit `2f5edf58fe49e4a0dcaba73097756c5f0172da07`, under the repository's explicit MIT license, Copyright (c) 2021 Yi Bai. The repository README does not document upstream data lineage, so every IDS analysis remains a candidate and no independent corroboration is claimed.

The importer code is MIT. Generated corpus records are **not wholly MIT-licensed**: imported data retain their source-specific licenses and attribution. The importer records the source revision, dataset checksum, license URL, and Yi Bai license-file checksum. Do not relabel Unihan data as MIT or replace third-party notices with the root project license.

CHISE IDS (GPL-2.0-or-later) and CHISE-derived CJKVI IDS are excluded from this permissive-source corpus. `hfhchan/ids` is deferred pending a separate coverage and data-lineage audit. CJK Decomposition Data is not selected because its repository is archived and its README's list of six possible licenses conflicts with the repository-level Apache-2.0 LICENSE file. BabelStone is not selected pending source-lineage and redistribution review.

Yi Bai expressions are parsed only when they consist of plain Unicode IDC syntax with dot separators. Custom annotations, unsupported syntax, and malformed expressions remain verbatim unresolved nodes. Primary and alternative source expressions remain separate candidate analyses. No IDS decomposition is treated as etymology or calligraphic stroke order; no stroke types are inferred.

This supersedes the prior addendum that named CHISE and CJKVI as active corpus inputs. It does not authorize restoring the retired 17-character Li Bai sample or any previously removed source-derived score artifacts.


The current importer validates the downloaded upstream license texts against the expected Unicode License v3 and Yi Bai MIT attribution before proceeding. Full notices are retained in `THIRD_PARTY_NOTICES.md`.


## 2027-01-01 addendum — GF 0014 candidate component registry distribution decision

The user explicitly approved a project-specific policy to publish a structured Layer-2 candidate representation of the GF 0014—2009 component inventory with attribution. This decision applies only to the 514-row candidate component registry at `layer2_notation/notation_system/taxonomy/character/work/script_catalogues/gf0014/`.

- The official GF 0014 source document's redistribution permission remains unverified. The third-party structured transcription cross-reference (`jon-gyt/zilin`, pinned commit `ddf503f1602b0f9a1ec9a9572cd385ddb12757b`) has no stated data license.
- The Layer-2 registry preserves provenance and source locators, includes no PDF page images or extended source-document passages, and labels every row as a candidate requiring visual review. The 30 IDS forms are retained verbatim and are not reconstructed.
- The project distribution policy requires attribution and records `legal_review_status: not_assessed`. It is not a legal opinion, not permission to redistribute the source PDF, and not a claim that the third-party transcription or generated data is MIT-licensed.
- The 514 records are not character decompositions. No example-character membership, script allograph, cross-script equivalence or canonical taxonomy promotion is inferred.
- This addendum supersedes the 2026-12-29 audit disposition only for the explicitly approved GF0014 candidate registry. Other removed GF-derived packages and source assets remain subject to the earlier audit.
