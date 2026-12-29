# CJK character corpus importer

Copyright (c) 2025–2026 Lican Huang. SPDX-License-Identifier: MIT.

This Layer-1 importer acquires exactly three pinned source datasets and writes canonical Layer-2 character records:

- Unicode Unihan 18.0 (Unihan.zip) — identity and language/character properties.
- cjkvi-ids ids.txt at revision 86b4d16159f0079437870408f0ca186e529015db — IDS analyses.
- CHISE-IDS at revision d8476b2ffd664dc9da862002b0683e611dd81edc — IDS analyses, including apparent structures where present.

Run from the repository root:

    python -m layer1_intelligence.knowledge.importers.import_cjk_character_corpus

Downloads are cached outside the repository under ~/.cache/calligraphy-character-corpus. Output defaults to layer2_notation/notation_system/taxonomy/character/. Each shard has at most 1,000 records. index.json has entries containing exactly unicode and file.

The importer never reads the legacy 17-character Li Bai sample. It preserves CJKVI and CHISE records as separate analyses. CJKVI ids.txt is CHISE-derived, so overlap is not independent corroboration. IDS parsing is structure-only and source expressions remain authoritative; parser failures preserve the raw expression as an unresolved node.

Data licensing: importer code is MIT. Unihan data retain Unicode License v3; CHISE and the CHISE-derived CJKVI IDS data retain their applicable GPL/CHISE terms. The generated corpus is not MIT-licensed. Preserve the source manifest and consult each upstream license before redistribution. The root LICENSE_AUDIT.md addendum records this exception.

The three sources do not provide a reliable per-character calligraphic stroke sequence. No stroke types are inferred. Future source-backed stroke annotations must reference existing canonical Layer-2 WORK stroke-type IDs and remain unresolved when a justified mapping is unavailable.
