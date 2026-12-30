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
