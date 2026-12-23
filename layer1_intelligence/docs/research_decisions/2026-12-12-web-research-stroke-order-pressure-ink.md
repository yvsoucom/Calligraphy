Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Web Research: Kaishu Stroke Order, Brush Pressure, and Ink

**Date:** 2026-12-12  
**Scope:** Initial source survey for the Layer-2 traditional-knowledge symbolic score, beginning with Kaishu and Li Bai's 《静夜思》.

## Purpose

Establish a source-backed method for verifying character-specific stroke sequences and for describing brush method, pressure and ink in traditional calligraphy terms. This is a research baseline, not a claim that every stroke in the poem has already been transcribed.

## 1. Stroke-order sources

### Primary standard references

- Taiwan Ministry of Education, [Basic Rules of Stroke Order](https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=46&la=0). The site presents standard ordering rules.
- Taiwan Ministry of Education, [Frequently Asked Questions](https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=47&la=0). The FAQ discusses character-specific exceptions and accepted variants, and explains why general rules do not settle every case.
- PRC Ministry of Education / National Language Commission, [GF 0023—2020, Stroke Orders of the Commonly Used Standard Chinese Characters](https://www.moe.gov.cn/jyb_sjzl/ziliao/A19/202103/W020210318300204215237.pdf). This is a formal standard-order reference.

**Interpretation:** Use formal standard stroke order as a baseline, but do not assume it automatically reproduces every historical calligraphic model's writing sequence. For the poem, verify each character and record the source and any model-specific variation.

## 2. Brush-method sources

- Suzhou University of Science and Technology, [Soft-brush instruction](https://yuwei.usts.edu.cn/info/1017/1266.htm), discusses 中锋、侧锋、藏锋 and 露锋.
- [Chinese Calligraphy Space: Brush and ink introduction](https://www.9610.com/xiezi/bimo.htm), describes 起笔、行笔、收笔, 提按, 顺逆, 中锋、侧锋 and 藏露.
- [Chinese Calligraphy copying instruction (PDF)](https://www.gxjccb.com/uploads/file/20230825/20230825103612_88223.pdf), discusses 逆锋起笔、回锋收笔、中锋、侧锋、藏锋 and 露锋.

**Interpretation:** The three phases 起笔、行笔、收笔 form a useful descriptive framework. Method terms are contextual choices, not mandatory labels for every stroke. Sources about hard-pen calligraphy must be clearly distinguished from 毛笔 sources.

## 3. Pressure

The instructional sources describe 提按 and changes in relative pressure/brush contact qualitatively, relating them to line thickness and expression.

**Layer-2 vocabulary:** 轻、中、重、提、按, and ordered qualitative transitions such as 轻 → 按 → 提 where specifically supported.

**Boundary:** Do not encode force units, numeric pressure, calibrated pressure curves or physical contact measurements in Layer 2. Those belong to Layer 3 and require a defined brush/surface model.

## 4. Ink

- The Metropolitan Museum of Art, [Chinese Calligraphy](https://www.metmuseum.org/ko/essays/chinese-calligraphy), explains ink preparation and how varying ink loading and allowing the brush to run low produce different visual effects.
- [Chinese Calligraphy Space: Brush and ink introduction](https://www.9610.com/xiezi/bimo.htm) provides introductory discussion of 用笔用墨.

**Layer-2 vocabulary:** 浓、淡、润、燥、枯、飞白.

**Interpretation caution:** A visible ink effect does not prove one unique physical cause. Ink appearance may reflect ink preparation, water, brush loading, paper and execution. Record what is observed or intended; do not infer a specific physical cause without evidence.

## 5. General teaching source and limitation

Cleveland State University Pressbooks, [Introduction to Chinese Scripts and Basic Writing Skills](https://pressbooks.ulib.csuohio.edu/intro-to-chinese-calligraphy/chapter/introduction-to-scripts-skills/), is a useful introductory resource. It cautions that general stroke-order rules do not determine every character's calligraphic sequence. Treat it as an educational overview, not as the final authority for a specific historical model.

## 6. Evidence protocol for the Li Bai score

For every character occurrence, build a review record with:

| Field | Meaning |
|---|---|
| Character | The poem character being reviewed |
| Stroke index | Sequence position within that character |
| Stroke family / variant | Traditional stroke name, only after verification |
| Order source | Standard reference or model-specific source |
| Brush method | 起笔、行笔、收笔 and applicable method terms |
| Pressure cue | Qualitative term or ordered transition, if supported |
| Ink cue | Qualitative ink appearance/intention, if supported |
| Evidence type | Standard teaching knowledge, direct model observation, editorial choice, inference, or unknown |
| Confidence / status | Verified, provisional, disputed, or unknown |
| Notes | Script/model scope and unresolved disagreement |

Do not fill pressure or ink cues merely because a symbol exists in the legend. Leave unsupported values unknown.

## 7. Layer boundary

Layer 2 records traditional, human-readable knowledge: stroke sequence, method vocabulary, qualitative pressure/ink, rhythm and composition.

Layer 2 excludes coordinates, grids, vector paths, geometric traces, pixel measurements, numerical force and machine trajectories. Layer 3 may interpret the score and derive execution parameters, but inferred details must retain provenance and must not be presented as historical facts.

## Current status and next steps

- Initial web sources identified and recorded.
- No claim is made that all 《静夜思》 character stroke sequences have been checked.
- Next: verify each character's standard sequence, then compare against a selected Kaishu model tradition before assigning detailed brush-method, pressure or ink cues.
- Update the v0.5 score only when the evidence record supports the assignment.
