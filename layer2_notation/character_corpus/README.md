# Canonical CJK Character Corpus

Copyright (c) 2025–2026 Lican Huang. SPDX-License-Identifier: MIT.

Layer-2 canonical character entities/components are separate from taxonomy concepts and score occurrences. `entities/` and `components/` are reserved for separately curated records. Complete importer-generated character records live only in `shards/` (maximum 1,000 per shard). `indexes/index.json` contains `unicode` and corpus-root-relative `file` fields, and `manifests/corpus_manifest.json` stores source revisions, checksums, licenses and parser metadata once. Layer-1 acquisition is implemented by `layer1_intelligence/knowledge/importers/import_cjk_character_corpus.py`.
