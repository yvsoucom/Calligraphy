# Resource license audit — 2026-12-29

Branch audited: `research/three-layer-agi`  
Policy: project-authored code, schemas, taxonomy and prose are MIT. Third-party bundled resources are retained only when public domain/CC0 or explicitly MIT-licensed and traceable. External source metadata and URLs may remain without copying the underlying resource. A different license is not silently relicensed as MIT.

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
| Derived score artifacts: active Li Bai score and coverage report, Yan Family Temple score, legacy Li Bai v0.8/v1.0 JSON/PDF drafts, five script-exemplar JSON scores and five paired Markdown sheets, and the legacy Li Bai v0.5 test fixture | These artifacts embedded or depended on stroke/transcription data from GF standards, CNS11643, Hanzi Writer/Arphic, CHISE/CJKVI/BabelStone, or NPM/Palace Museum sources. | Removed; no active source-grounded Li Bai or Yan score remains. The MIT CJK decomposition snapshot remains for future structure-only authoring. |
| Tracked `data/layer1_intelligence/knowledge.sqlite3` | Mixed-source database included imported rows and claims from the above uncleared standards and third-party datasets. The database is transitional and not the canonical JSON representation. | Removed the binary database from this branch. The historical schema code and table-to-JSON map remain; the database path is ignored. No DB export is represented as complete or lossless. |
| Smithsonian F1976.26 `duobao_pagoda_stele.jpg` | Exact image rights were conflicting; Smithsonian says assets marked Usage Conditions Apply are limited to personal/educational and other non-commercial fair-use contexts, unlike CC0 Open Access assets. | Removed image; kept object metadata, former SHA-256 and reason. |
| Wang Xizhi `快雪時晴帖` image | Exact local file provenance and reuse license were not verified. | Removed image; kept metadata-only source lead. |
| `reference_data/934675221.jpg` | No source, attribution, or license record could be identified in the repository. | Removed as untraceable. |
| Bundled TTF files: `DejaVuSans.ttf`, `FZWangXZXSJF.TTF`, `STFWXZKJW.TTF` | DejaVu uses its own font license, not MIT; the two FZ/STF font files had no adequate source/license record in the repository. | Removed all bundled fonts. Layer 3 now relies on the configured ReportLab built-in CID font. |

## Retained

- The Met Open Access/Public Domain image for 顏家廟碑 and the Met Open Access/Public Domain Duobao Pagoda image. The Met identifies Open Access images as CC0/unrestricted use; exact object-level Open Access labels are recorded in the work metadata.
- Project-authored CWSR schemas, taxonomy JSON, synthetic scenario fixtures, source metadata, source registries, and project-authored analysis/policy documents. No source-grounded Li Bai or Yan score is currently published in Layer 2.
- `character_decomposition_cjk_decomp_mit_2026.json`, whose metadata records the selected MIT option and exact upstream revision of CJK Decomposition Data.
- Bibliographic metadata and links for GPL, APL, LGPL, CC BY-SA, Taiwan OGDL, and other non-MIT sources where no underlying third-party dataset is copied into the repository. These records are source leads, not bundled copies.

## Important boundaries

- The root MIT license covers project-authored material only; it does not relicense third-party content.
- This pass applied a strict MIT-only bundling default. Some permissive third-party licenses (for example CC BY 4.0, Taiwan OGDL 1.0, and APL) may be co-distributable with MIT-licensed code if their separate terms and attribution are preserved; they are not thereby relicensed as MIT. Their removal here is a conservative single-license policy choice, not a universal legal conclusion that they cannot coexist with MIT code.
- Public-domain/CC0 assets are retained with provenance; they are not being claimed as original MIT works.
- CC BY, CC BY-SA, GPL, LGPL, APL, Taiwan OGDL, and unknown-rights sources are not silently relabeled MIT. This branch currently bundles no raw data from the removed sources above.
- The review does not certify every short factual observation in project-authored research notes as independently copyright-clear; those notes retain source references and should be revisited before any broader redistribution or commercial corpus packaging.
- Historical Git commits may still contain the removed blobs. This change removes them from the current branch tree; it does not rewrite repository history.
- SQLite audit/reconciliation, SQLite resource-import, and automatic Li Bai score-generation workflows were removed. CRS tests now use synthetic human-authored fixtures rather than the deleted source-derived Li Bai score.


## Follow-up: derived Layer-2 score data and automation

A second-stage lineage check found that the active Li Bai score, its 2.25 MB coverage report, the Yan Zhenqing score, legacy Li Bai v0.8/v1.0 JSON/PDF drafts, and five script-exemplar JSON drafts still embedded or directly depended on source-derived stroke/transcription data from GF standards, CNS11643, Hanzi Writer/Arphic, CHISE/CJKVI/BabelStone, or NPM/Palace Museum records. These derived score artifacts were removed as well; they must not be restored from Git history as MIT material. The independently MIT-licensed CJK decomposition snapshot remains available for future structure-only instances.

The exact-glyph GF-derived component records and CNS/GF-specific findings were removed from the project evidence corpus. Bibliographic source assessments and limited project-authored analytical notes remain, without copied standard tables or per-character stroke sequences. The composer now defaults CNS11643 retrieval off. The tests were changed to assert fail-closed behavior when no license-cleared stroke plan exists.

SQLite audit/reconciliation, SQLite resource-import, and automatic Li Bai score-generation workflows were removed because they operated on the retired database or regenerated artifacts from uncleared data. The v1.0 renderer test now uses a synthetic project-authored fixture rather than a source-derived Li Bai score.

CI on the first cleanup commit failed as expected because old tests and workflows still required the removed data. The follow-up changes above are intended to make the suite validate the new rights boundary; final CI status is recorded after rerun.


## Derived score artifacts removed

The active Li Bai score and coverage report, Yan Family Temple score, legacy Li Bai v0.8/v1.0 JSON/PDF outputs, and five-script exemplar JSON drafts were removed because they embedded or depended on source-derived stroke/transcription data from GF standards, CNS11643, Hanzi Writer/Arphic, mixed IDS sources, or NPM/Palace Museum transcriptions. Their removal avoids leaving non-MIT derivatives after deleting the source datasets. The source request text, public-domain Met image references, and MIT CJK decomposition snapshot remain available for future rights-cleared re-authoring.

| Li Bai CRS simulation outputs: `libai_jingyesi_crs_simulation.png`, `.svg`, and `.report.json` | Generated directly from the removed Li Bai score, including 42 simulated strokes derived from Hanzi Writer/Arphic data and 111 unresolved stroke records. | Removed as derivative outputs; no source-derived simulation artifact remains in the current branch tree. |


## 2026-12-30 addendum — approved separately licensed CJK character corpus

The project now has an explicitly scoped exception to the MIT-only bundled-data default for the user-approved CJK character corpus. This exception does not relicense third-party data. The Layer-1 importer code is MIT; generated corpus records retain source-specific rights and attribution for Unicode Unihan 18.0 (Unicode License v3), CHISE-IDS (GPL-2.0-or-later), and the CHISE-derived cjkvi-ids ids.txt (CHISE terms/GPL as stated upstream). Preserve all source notices and provenance. Do not represent the corpus or source-derived fields as MIT. The corpus is not automatically eligible for MIT-only score packages or downstream redistribution; assess the exact field/source lineage and comply with each applicable license.

This addendum does not authorize importing the retired 17-character Li Bai sample or restoring any previously removed source-derived score artifacts.
