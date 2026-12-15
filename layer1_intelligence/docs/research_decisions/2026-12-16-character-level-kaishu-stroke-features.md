<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# Research Decision: Character-Level Kaishu Stroke Features from GF 0023-2020

**Date:** 2026-12-16  
**Status:** Partial transcription implemented; subtype mapping and four character lookups remain open.

## Objective

Move from general stroke-order principles to character-specific stroke sequence data for Li Bai's 《静夜思》. Preserve the research in Layer 1, and let Layer 2 consume the result without inventing details.

## Primary source and interpretation

The Mainland China Ministry of Education / National Language Commission standard **GF 0023-2020,《通用规范汉字笔顺规范》** covers the 8,105 characters in the Table of Commonly Used Standard Chinese Characters. It defines a 楷书 stroke as the smallest writing unit, and defines stroke order as the order and direction of strokes. The standard's numeric sequence column uses five primary feature codes:

| Code | Primary feature | Project family |
|---:|---|---|
| 1 | 横 | `heng` |
| 2 | 竖 | `shu` |
| 3 | 撇 | `pie` |
| 4 | 点 | `dian` |
| 5 | 折 | `zhe` |

**Important limitation:** These five primary-feature codes do not, by themselves, identify every subordinate stroke feature or pedagogical compound-stroke subtype. For example, the code sequence is not a complete transcription of the named stroke form, hook/turn details, brush entry, brush exit, or calligraphic execution. Keep those details pending until separately sourced.

Official source: https://www.moe.gov.cn/jyb_sjzl/ziliao/A19/202103/W020210318300204215237.pdf

## Character sequences transcribed

The following sequences were located in the GF 0023-2020 table. The digits below are copied as primary-feature codes, not converted into unsupported detailed stroke names.

| Character | Count | Primary-feature codes |
|---|---:|---|
| 床 | 7 | 4 1 3 1 2 3 4 |
| 前 | 9 | 4 3 1 2 5 1 1 2 2 |
| 明 | 8 | 2 5 1 1 3 5 1 1 |
| 月 | 4 | 3 5 1 1 |
| 光 | 6 | 2 4 3 1 3 5 |
| 是 | 9 | 2 5 1 1 1 2 1 3 4 |
| 地 | 6 | 1 2 1 5 2 5 |
| 上 | 3 | 2 1 1 |
| 霜 | — | Not transcribed in this update |
| 举 | 9 | 4 4 3 1 3 4 1 1 2 |
| 头 | 5 | 4 4 1 3 4 |
| 望 | — | Not transcribed in this update |
| 低 | 7 | 3 2 3 5 1 5 4 |
| 思 | 9 | 2 5 1 2 1 4 5 4 4 |
| 故 | 9 | 1 2 2 5 1 3 1 3 4 |
| 乡 | 3 | 5 5 3 |

The title character 夜 is also transcribed as 8 strokes: `4 1 3 2 3 5 4 4`.

The characters 静 (title), 疑, 霜 and 望 remain explicitly unverified in the Layer-1 data record. Their score's existing stroke counts remain provisional; this update does not confirm those counts.

## Layer-1 data implementation

Created:

- `layer1_intelligence/notation_authoring/reference_source/character_stroke_sequences_gf0023_2020.json`

The file contains:
- source and jurisdiction scope;
- exact character and Unicode code point;
- official standard stroke count and primary-feature code sequence where located;
- normalized family mapping;
- source locator;
- transcription status;
- explicit unresolved records for 静、疑、霜、望.

Updated `sources.json` to clarify that GF 0023 numeric codes are primary-feature codes, not complete subordinate stroke-form labels.

## Layer-2 score integration

Updated the Li Bai Kaishu score to version **0.7.0**. For every occurrence of a character with a located sequence:

- each stroke event now has `stroke_feature_code`, `stroke_feature_name_zh`, and normalized `stroke_family`;
- the score stores the source reference at stroke and character levels;
- the event status is `primary_feature_transcribed`;
- detailed subtype, brush-method and performance fields remain unset;
- the `unverified` notation marker is retained because the complete stroke identity/performance has not been verified.

The occurrences of 疑、霜、望 remain untranscribed. The title-only 静 record is also pending.

## Validation

A test was added to check:
- every transcribed code sequence has the same length as the standard stroke count;
- every Layer-2 event matches the Layer-1 source record;
- untranscribed characters remain untranscribed;
- partial primary-feature transcription does not remove the unverified marker.

The JSON Schema permits additional provenance and feature-code fields. CI is triggered by the branch updates; its final result must be checked before claiming the changes pass.

## Next steps

1. Locate GF 0023-2020 table rows for 静、疑、霜、望 and transcribe their exact codes.
2. Verify the exact character forms and source table counts.
3. Map the primary-feature codes to more detailed traditional stroke names only where the standard's subordinate feature taxonomy or an authoritative pedagogical source supports that mapping.
4. Compare the standard's segmentation against a selected Kaishu teaching exemplar.
5. Add script-specific evidence for 隶书 independently; do not reuse Kaishu records.
6. Regenerate and visually inspect the human-readable symbolic PDF after CI passes.
