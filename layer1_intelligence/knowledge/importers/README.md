# CJK character corpus importer

Copyright (c) 2025–2026 Lican Huang. SPDX-License-Identifier: MIT.

This Layer-1 importer acquires two pinned source datasets and writes canonical Layer-2 character records:

- **Unicode Unihan 18.0** — character identity, Unicode properties, and language readings. License: Unicode License v3 (SPDX: Unicode-3.0).
- **Yi Bai IDS, ids_lv0.txt** at commit `2f5edf58fe49e4a0dcaba73097756c5f0172da07` — primary and alternative structural decomposition candidates. License: MIT, Copyright (c) 2021 Yi Bai.

Run from the repository root:

    python -m layer1_intelligence.knowledge.importers.import_cjk_character_corpus

Downloads are cached outside the repository under `~/.cache/calligraphy-character-corpus`. Output defaults to `layer2_notation/character_corpus/`:

```text
character_corpus/
├── entities/       # reserved for separately curated entity records
├── components/     # reserved for separately curated component records
├── indexes/index.json
├── shards/characters_0001.json, ...
└── manifests/corpus_manifest.json
```

Generated complete character records are stored only in shards (at most 1,000 records each), not duplicated under `entities/`. Index entries contain exactly `unicode` and `file`, where `file` is corpus-root-relative (for example, `shards/characters_0001.json`). The provenance manifest is stored once at `manifests/corpus_manifest.json`, not repeated in each shard. The importer creates all five directories but does not populate the reserved `entities/` or `components/` directories.

## Provenance and interpretation

The Yi Bai repository README does not document the upstream lineage of its IDS data. The explicit repository MIT license is retained, but the data are treated as **candidate evidence**, not independently corroborated or source-lineage-verified decomposition. The importer pins the repository commit and records the IDS file checksum, license-file checksum, row locator, source column, and raw source cell.

Yi Bai's file contains custom markers and annotations beyond plain Unicode IDC syntax. The parser only builds a component tree for plain IDC expressions with dot separators. It does not guess the meaning of other markers: the complete raw expression is retained in an unresolved node for later grammar research and review. Primary and alternative expressions remain separate records.

The importer excludes CHISE IDS and CHISE-derived CJKVI IDS because of their GPL/CHISE lineage. It also excludes the archived CJK Decomposition Data resource because its README lists multiple possible licenses while its repository-level LICENSE file is Apache 2.0. `hfhchan/ids` is deferred until its coverage and source-data lineage are separately assessed.

The importer never reads the legacy 17-character Li Bai sample or previous per-poem character files. It does not infer calligraphic stroke order or stroke types. Future stroke annotations must reference existing canonical Layer-2 WORK stroke-type IDs and remain unresolved when no justified mapping is available.

## Licensing boundary

Importer code is MIT. Unihan data retain Unicode License v3; Yi Bai IDS data retain Yi Bai's MIT license and copyright notice. The generated corpus is **not represented as wholly MIT-licensed**: every source retains its own license, attribution, and provenance in `manifests/corpus_manifest.json`. Do not replace the source-specific terms with the root repository MIT license.


## GF 0023—2020 full extraction and character-corpus review

The official PDF is checked into this repository under `layer1_intelligence/knowledge/sources/documents/gf0023_2020/`. The extraction importer uses Poppler positioned-text extraction first and Tesseract Simplified Chinese OCR as a fallback for pages/rows not recovered from the text layer. It validates all 8,105 unique UCS identities, glyph/UCS agreement, stroke counts and sequence lengths; text/OCR conflicts and incomplete coverage fail closed. OCR-derived rows are marked for visual review.

After extraction, `prepare_gf0023_character_corpus_review.py` matches every extracted character against the canonical Layer-2 corpus index and its exact-glyph form. It produces a review artifact containing a summary and per-shard proposed deltas. Each proposed claim retains the official-standard source reference, PDF page/table locator, extraction method, the five primary feature codes and explicit limitations. Every claim is pending human review; OCR rows additionally require visual verification.

Run the two steps from the repository root:

```bash
python -m layer1_intelligence.knowledge.importers.import_gf0023_2020_stroke_sequences \
  --mode hybrid \
  --output build/gf0023_2020/full_extraction.json \
  --diagnostics build/gf0023_2020/extraction_diagnostics.json

python -m layer1_intelligence.knowledge.importers.prepare_gf0023_character_corpus_review \
  --extraction build/gf0023_2020/full_extraction.json \
  --corpus-root layer2_notation/character_corpus \
  --output-dir build/gf0023_2020/corpus_review
```

The dedicated workflow runs on the isolated `integration/gf0023-corpus` branch (and remains available on `research/three-layer-agi`). It extracts all 8,105 rows, builds an exact-glyph review package, then applies the claims to the matching canonical character forms using `apply_gf0023_character_corpus.py`. The character schema defines a typed claim contract; the corpus manifest records the standard and rights status. The workflow validates modified records, every shard, the index and manifest, then runs the full regression suite before committing generated corpus changes back to the same integration branch. The character index is validated but remains unchanged because no character identities are added. Every claim remains pending human review; OCR-derived claims additionally require visual verification. The isolated branch must be reviewed before merging back to `research/three-layer-agi`; `master` remains untouched.

Source-document redistribution permission remains unverified, no license is asserted for source-derived records, and legal review remains unassessed. The five codes represent primary stroke-feature classes only; no detailed subordinate stroke subtype or brush-performance semantics are inferred.


## GF 0014—2009 component inventory candidate importer

The 514-row package `layer1_intelligence/knowledge/import_packages/gf0014_component_inventory_514_candidates_v1.json` is converted by `import_gf0014_component_registry.py` into the Layer-2 character WORK registry at `layer2_notation/notation_system/taxonomy/character/work/script_catalogues/gf0014/gf0014_component_registry_v1.0.json`.

Run from the repository root:

```bash
python -m layer1_intelligence.knowledge.importers.import_gf0014_component_registry
python -m layer1_intelligence.knowledge.importers.import_gf0014_component_registry --write
```

Dry-run is the default. The importer checks all 514 sequence IDs, the 441 group numbers, 484 Unicode forms, 30 IDS forms, source locators, candidate statuses and review flags. It preserves duplicate glyph strings as separate numbered records and does not create character decompositions or cross-script mappings. Persistent output is permitted only by the explicit derived-data distribution policy in the source package. Source-document rights remain unverified; the cited third-party transcription license is not stated; legal review is not assessed. This is a project data-governance decision, not legal clearance or an MIT licensing assertion.
