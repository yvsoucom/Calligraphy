<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# Li Bai 《静夜思》 — Kaishu Component-Tree Audit

**Date:** 2026-12-28  
**Branch:** `research/three-layer-agi`  
**Target:** Modern Mainland simplified-character, standard Kaishu baseline  
**Status:** 17-glyph structural audit completed; partial assignments are evidence-ready but not yet integrated into the CWSR candidate.

## 1. Scope and current candidate

The geometry-free CWSR v1.2.1 candidate contains 20 character occurrences, 17 distinct glyphs and 153 stroke events. Its current membership coverage is 0 assigned / 153 unresolved. The authoritative source score remains separate and unchanged.

The candidate's component trees were generated from the MIT-licensed CJK pictorial-decomposition dataset. That dataset is useful for discovery, but its own provenance and limitations do not establish exact Kaishu decomposition, component-local order, or stroke ownership.

## 2. Governing standards and interpretation

The audit uses the following source hierarchy:

1. **GF 0013—2009, 现代常用独体字规范.** Defines an independent character as one that cannot or should not be further decomposed into components. It explicitly lists 月、上、乡、头 among independent characters. These must not be split into pictorial subparts in the target notation. The same standard also lists 土、木、大、心、田、目、雨 as independent component forms where they occur in other characters.
   - Official PDF: https://www.moe.gov.cn/jyb_xwfb/moe_2082/siju/yywzxxgls/ztzl_yywzgfbz/201001/W020261126347338503091.pdf

2. **GF 0014—2009, 现代常用字部件及部件名称规范.** Defines modern component decomposition principles and explicitly gives 明 = 日 + 月 and 相 = 木 + 目. It distinguishes component identity from radical/indexing role and discourages arbitrary over-decomposition.
   - Official PDF: https://hudong.moe.gov.cn/jyb_xwfb/moe_2082/siju/yywzxxgls/ztzl_yywzgfbz/201001/W020261126346675929350.pdf
   - MOE explanation of its rules and examples: https://www.moe.gov.cn/jyb_xwfb/gzdt_gzdt/moe_1485/tnull_45766.html

3. **GF 0023—2020, 通用规范汉字笔顺规范.** Supplies the modern standard-Kaishu whole-character stroke order. It defines strokes, stroke order and components separately. Its sequence codes are not themselves component labels.
   - Official PDF: https://www.moe.gov.cn/jyb_sjzl/ziliao/A19/202103/W020210318300204215237.pdf

4. **GF 0017—2013.** Its component definitions identify 相 as a compound component occurring in 霜; read together with GF 0014's 相 = 木 + 目 example, this supports the nested 相 subtree, but does not by itself certify every stroke assignment in 霜.
   - Official PDF: https://www.moe.gov.cn/ewebeditor/uploadfile/2015/01/12/20150112165337190.pdf

5. **Pedagogical corroboration for 床.** A school teaching resource explicitly instructs writing 广 first and 木 second. This is useful Kaishu teaching evidence, but is lower in authority than the national standards and is retained as pedagogical evidence.
   - https://dongming.sdsjyy.cn/studio/index.php?id=274932&r=studio%2Fpost%2Fview&sid=300115

The target is a modern standard-Kaishu baseline, not a reconstruction of Li Bai's handwriting or a named historical calligrapher's exemplar.

## 3. Glyph-by-glyph review

| Glyph | Reviewed structural result | Evidence / decision | Stroke ownership status |
|---|---|---|---|
| 床 | Candidate tree: 广 + 木 | School teaching source explicitly teaches 广 then 木; GF 0023 whole sequence 4-1-3-1-2-3-4 matches 广 (4-1-3) followed by 木 (1-2-3-4). Acceptable as a sourced pedagogical candidate; retain the source class and scope. | Assignment can be authored as 广 local 1–3, 木 local 1–4; not yet integrated into candidate. |
| 前 | Candidate tree 䒑 + 刖 is pictorial only; no accepted exact-glyph tree. | No reviewed character-specific component evidence found. | UNRESOLVED. |
| 明 | Verified top-level tree: 日 + 月. | Explicit GF 0014 example. GF 0023 明 sequence 2-5-1-1-3-5-1-1 matches 日 (2-5-1-1) followed by 月 (3-5-1-1). | Assignment is evidence-ready: 日 local 1–4, 月 local 1–4, independently for both occurrences. Not yet integrated into candidate. |
| 月 | Independent character; do not split as ⺆ + 二. | Explicitly listed in GF 0013. | One self-component; local sequence equals character sequence. |
| 光 | Pictorial split ⺌ + 兀 is not accepted. A school textbook classifies 光 as 独体, but this was not independently confirmed in GF 0013's listed table. | Keep as a provisional standalone-character hypothesis, not a verified tree. | UNRESOLVED pending stronger confirmation. |
| 疑 | Candidate decompositions conflict: pictorial IDS decomposition differs from secondary-source 匕 + 矢 + 疋. | No exact official GF 0023 row or reviewed Kaishu component tree established in the local evidence corpus. | UNRESOLVED. |
| 是 | Candidate 日 + 𤴓 remains unverified. | No exact-glyph component source established. | UNRESOLVED. |
| 地 | Candidate 土 + 也. | Plausible and present in the earlier project decomposition notes, but the current evidence bundle does not contain a reviewed exact-glyph Kaishu component claim. GF 0023 whole sequence alone does not prove ownership. | UNRESOLVED. |
| 上 | Independent character; do not split as ⺊ + 一. | Explicitly listed in GF 0013. | One self-component; local sequence equals character sequence. |
| 霜 | Partial nested structure: 霜 contains compound component 相; 相 = 木 + 目. The complementary 雨 + 相 top-level tree is a strong structural candidate but remains marked partial until exact-glyph record review is attached. | GF 0017 identifies 相 as a component in 霜; GF 0014 explicitly decomposes 相 as 木 + 目. | UNRESOLVED; no official target-glyph stroke sequence has been transcribed into the active corpus. |
| 举 | Candidate 兴 + lower stroke-group tree is pictorial only. | No reviewed exact-glyph component tree established. | UNRESOLVED. |
| 头 | Independent character; do not split as 大 + ⺀. | Explicitly listed in GF 0013. | One self-component; local sequence equals character sequence. |
| 望 | Candidate nested tree 肓 (亡 + 月) + 王; a secondary source instead expresses the parts as 亡 + 月 + 王. | Competing levels of segmentation have not been reconciled against a reviewed exact-glyph source. | UNRESOLVED. |
| 低 | Candidate 亻 + 氐. | The school reference confirms 亻 as the radical and 左右 structure, but does not establish a reviewed exact component tree or component-local sequence. | UNRESOLVED. |
| 思 | Candidate 田 + 心. | Both are recognized independent component forms; however, their presence in GF 0013 does not alone prove this exact character decomposition. No reviewed exact-glyph decomposition claim has been attached. | UNRESOLVED. |
| 故 | Candidate 古 + 攵; 古 may itself be further analyzed, depending on the chosen component granularity. | The current candidate is pictorial only; no reviewed exact-glyph decomposition claim or component-local sequence is attached. | UNRESOLVED. |
| 乡 | Independent character; do not split into pictorial intermediate parts plus a stroke. | Explicitly listed in GF 0013. | One self-component; local sequence equals character sequence. |

## 4. Assignment rules and sequence scopes

- `character_sequence_index` remains the authoritative whole-character stroke order from the character-level source.
- `component_sequence_index` is a separate local index within the assigned component. It may numerically equal the global index for a one-component independent character; the two fields retain different meanings.
- For a reviewed one-component independent character, all of its strokes belong to that single character-component node.
- For 床, the source-supported candidate partition is global strokes 1–3 → 广 local 1–3, and global strokes 4–7 → 木 local 1–4.
- For 明, the official decomposition and matching component/whole-character standard sequences support global strokes 1–4 → 日 local 1–4, and global strokes 5–8 → 月 local 1–4.
- These assignment-ready findings are not yet written into the generated CWSR score. No component ownership is inferred merely by slicing a pictorial decomposition or by consulting a reusable component registry.

## 5. Why regeneration and strict validation were not claimed as complete

The current generic composer has two relevant behaviors:

- `_attach_character_component_candidates` attaches the CJK pictorial trees as candidate structures and explicitly marks them review-required.
- `_annotate_stroke_component_membership` accepts a membership only when a component ID and local sequence index have been supplied and the referenced component exists in the character tree. It intentionally does not infer ownership from a candidate tree; any candidate tree keeps the assignment review-required.

Therefore the present composer cannot yet consume the reviewed GF 0013 / GF 0014 component decisions as authoritative structures. A reviewed Layer-1 exact-character component-evidence corpus and a generic composer integration path are required before regenerating the CWSR candidate. Directly editing the generated JSON would bypass the requested generic authoring workflow and is not accepted.

The last generated candidate remains at 0 assigned / 153 unresolved. The prior successful CI runs validate that earlier composer/schema/test state; they do not validate a new component-review integration that has not yet been implemented.

## 6. CRS readiness reassessment

CRS score-instance generation remains blocked. The current candidate still has 153 unresolved memberships. In addition, 疑、霜、望 lack active official GF 0023 sequence transcriptions, and source-specific target calligraphic realization geometry and reviewed compound classifications are not complete. The fail-closed gate must remain active.

## 7. Required implementation sequence

1. Add a reviewed exact-character component evidence corpus under Layer 1, keyed by glyph, script profile, character form, component tree and source locators.
2. Add generic composer support to prefer only records explicitly reviewed for the exact glyph/script/form; keep candidate and conflicting records non-promotable.
3. Materialize the reviewed component tree and explicit membership/local sequence in the Layer-2 candidate, preserving global stroke order.
4. Add regression tests for verified independent characters, verified decompositions, candidate-only structures, conflicting structures, and script/form mismatch.
5. Regenerate the separate Li Bai candidate through the generic composer.
6. Run CWSR JSON Schema validation, strict semantic validation, the complete test suite and the CRS readiness preview.
7. Generate no CRS score instance unless every required stroke passes the fail-closed gate.

## 8. Preservation

- Do not modify the authoritative Li Bai CWSR v1.2.1 source score.
- Do not modify `master`.
- Do not change Layer 3 geometry, simulator or renderer to infer Layer-2 structure.
- Keep genuinely uncertain component trees and stroke memberships unresolved.
- This audit is a research decision record, not a claim that all 153 memberships have been resolved.
