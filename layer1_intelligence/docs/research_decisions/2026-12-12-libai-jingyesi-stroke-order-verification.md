Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Li Bai 《静夜思》 — Initial Kaishu Stroke-Order Verification

**Date:** 2026-12-12  
**Branch:** `research/three-layer-agi`  
**Scope:** Modern simplified standard-character stroke-order baseline for the v0.5 beginner Kaishu score.

## Source and scope

Primary source: Ministry of Education / National Language Commission, **GF 0023—2020《通用规范汉字笔顺规范》**.

- PDF copy inspected: https://www.fjbu.edu.cn/tpz/pdf/2022090902.pdf
- Standard record: https://yywz.cqnu.edu.cn/info/1008/1194.htm
- The standard states that it covers 8,105 characters in the 《通用规范汉字表》 and is applicable to teaching and research as well as information processing, publishing and dictionaries.
- It defines the principal stroke-form codes: 1 横, 2 竖, 3 撇, 4 点, 5 折.

This is a **modern standard-order baseline**, not a reconstruction of Li Bai's handwriting or of any specific historical calligrapher's brush sequence.

## Located records

The following sequences were read from the standard's extracted tables. Some entries display a main sequence plus a short subordinate sequence in the diagram/table. These are retained as two groups where the extraction indicates a split; they must not be silently concatenated without inspecting the original diagram.

| Character | Standard stroke count | Main sequence | Additional displayed sequence | Evidence status |
|---|---:|---|---|---|
| 床 | 7 | 4-1-3-1-2-3-4 | — | located |
| 前 | 9 | 4-3-1-2-5-1-1 | 2-2 | split display; diagram review required |
| 明 | 8 | 2-5-1-1-3-5-1 | 1 | split display; diagram review required |
| 月 | 4 | 3-5-1-1 | — | located |
| 光 | 6 | 2-4-3-1-3-5 | — | located |
| 是 | 9 | 2-5-1-1-1-2-1 | 3-4 | split display; diagram review required |
| 地 | 6 | 1-2-1-5-2-5 | — | located |
| 上 | 3 | 2-1-1 | — | located |
| 举 | 9 | 4-4-3-1-3-4-1 | 1-2 | split display; diagram review required |
| 头 | 5 | 4-4-1-3-4 | — | located |
| 低 | 7 | 3-2-3-5-1-5-4 | — | located in 7-stroke entry, UCS 04F4E |
| 思 | 9 | 2-5-1-2-1-4-5 | 4-4 | split display; diagram review required |
| 故 | 9 | 1-2-2-5-1-3-1 | 3-4 | split display; diagram review required |
| 乡 | 3 | 5-5-3 | — | located |

**OCR caution for 低:** One extracted line appears to show a six-stroke duplicate labeled 低, but its UCS value does not match 低. The seven-stroke entry with UCS 04F4E is the matching standard character and is retained. Do not use the apparent six-stroke OCR duplicate.

## Unresolved characters

| Character | Current status | Action |
|---|---|---|
| 疑 | Not located in current PDF text extraction | Inspect original PDF pages / second copy |
| 霜 | Not located in current PDF text extraction | Inspect original PDF pages / second copy |
| 望 | Not located in current PDF text extraction | Inspect original PDF pages / second copy |

Failure to locate a string in extracted PDF text is not proof that the character is absent from the standard.

## Brush method, pressure and ink

Supporting teaching sources:

- Tsinghua University Press textbook, *中学书法入门*, section on 楷书运笔: https://www.tup.com.cn/upload/books/yz/096910-01.pdf
- Suzhou University of Science and Technology, soft-brush teaching on 中锋、侧锋、藏锋、露锋: https://yuwei.usts.edu.cn/info/1017/1266.htm
- Guangdong Polytechnic Normal University calligraphy teaching material on 提按、轻重、缓急、中锋、侧锋、藏锋、露锋: https://wxycb.gpnu.edu.cn/__local/B/97/AB/1D338FC96F1F8FB9CED7A296A65_AFEC8B6B_5329C5.pdf

These sources support teaching vocabulary and general principles. They do not establish a particular historical pressure curve, ink loading, or brush action for each stroke in this poem.

### Layer-2 policy

- May encode: verified stroke order, traditional stroke family/variant, 起笔、行笔、收笔, selected brush-method terms, qualitative pressure and ink terms, rhythm and composition.
- Pressure terms remain qualitative: 轻、中、重、提、按, only where supported.
- Ink terms remain qualitative: 浓、淡、润、燥、枯、飞白, only where supported by a selected model or direct observation.
- No numeric force, pressure curves, geometry, grids, coordinates, vector paths or physical trajectories in Layer 2.
- Unknown remains unknown. A vocabulary token's existence does not justify assigning it to a stroke.

## What this verification does not claim

- It does not yet provide a fully reviewed stroke-by-stroke transcription for all 17 unique characters.
- It does not identify a historical calligrapher's writing sequence.
- It does not assign per-stroke pressure or ink profiles.
- It does not make the v0.5 score machine-executable.

## Next actions

1. Inspect original PDF diagrams for the split-display entries.
2. Resolve 疑、霜、望 from a second standard copy or page-image inspection.
3. Verify the complete 17-character inventory and all stroke counts.
4. Select a named Kaishu model tradition for brush-method study.
5. Add brush-method, pressure and ink annotations only when supported by model-specific source observation or clearly labeled teaching convention.
6. Update the score only after this review, retaining provenance and confidence.

## Dialogue record

The user's approval and the partial results are also recorded in `layer1_intelligence/docs/dialogue_log.md`.
