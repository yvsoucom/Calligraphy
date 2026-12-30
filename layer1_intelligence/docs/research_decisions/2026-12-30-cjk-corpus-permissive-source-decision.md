# CJK character corpus: permissive-source decision and implementation scope

Date: 2026-12-30  
Branch: `research/three-layer-agi`

## Decision

Use two source inputs for the first permissive-source corpus:

1. **Unicode Unihan 18.0** for Unicode character identity, properties, and language readings. Its terms are Unicode License v3 (SPDX `Unicode-3.0`), not MIT. Retain its own notice and source attribution.
2. **Yi Bai IDS, `ids_lv0.txt`** pinned to commit `2f5edf58fe49e4a0dcaba73097756c5f0172da07`. The repository contains an explicit MIT license (Copyright (c) 2021 Yi Bai). Use its IDS as candidate structural evidence only because the repository README does not document upstream data lineage.

The importer code remains MIT. The resulting corpus is not labelled wholly MIT: each imported source retains its own license and attribution in the source manifest and source references.

## Excluded or deferred sources

- **CHISE IDS:** excluded from this corpus due to GPL-2.0-or-later terms.
- **CJKVI IDS:** excluded because its IDS data are CHISE-derived and carry the CHISE/GPL lineage.
- **hfhchan/ids:** deferred as a possible supplementary candidate. Its repository license is MIT and its README describes manually created or GlyphWiki-derived data, but coverage and the exact data-file lineage require a separate audit before inclusion.
- **CJK Decomposition Data:** not selected as a primary source. The repository is archived; its README lists six alternative licenses including MIT, while the repository-level LICENSE file is Apache 2.0. The ambiguity should not be resolved by assuming the data file is MIT.
- **BabelStone:** not selected pending resolution of source-lineage and redistribution questions.

## Parser and evidence policy

Yi Bai's file has three tab-separated columns: character, primary IDS sequences, and alternative IDS sequences. Semicolon-separated expressions are retained individually with source row, column, sequence index, and original cell. Primary and alternative analyses are not collapsed.

Yi Bai records include custom markers and annotations beyond plain Unicode IDC syntax. The parser only creates a component tree for plain IDC expressions with dot separators. If an expression includes unsupported annotations, non-IDC syntax, or malformed operator arity, the complete raw expression is retained in an unresolved node. No guessed interpretation is permitted.

Every Yi Bai decomposition remains a candidate. The importer records the pinned revision, IDS file SHA-256, license-file SHA-256, and a locator. No independent corroboration is claimed because upstream lineage is undocumented. Distinct candidate expressions remain separate.

## Architecture and corpus constraints

- Importer and source acquisition remain in Layer 1.
- Canonical character records remain in Layer 2 at `layer2_notation/notation_system/taxonomy/character/`.
- Keep existing Layer-2 character/source-reference schemas.
- Each shard contains no more than 1,000 character records.
- `index.json` entries contain exactly `unicode` and `file`.
- Preserve Unihan source properties verbatim.
- Do not import the 17-character Li Bai sample or prior per-poem files.
- Do not infer calligraphic stroke sequences or stroke types from IDS.
- Any future stroke annotation must refer to an existing canonical Layer-2 WORK stroke-type ID and remain unresolved if evidence does not justify a mapping.

## Implementation status

This decision authorizes replacing the previous CHISE/CJKVI inputs with Unihan 18.0 and Yi Bai IDS, adding conservative parser tests, updating the importer README and root license audit, and recording this decision. It does not authorize pushing, merging, or changing `master`.
