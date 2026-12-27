<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# Component-Order and Compound-Stroke Web Evidence Review

**Date:** 2026-12-28  
**Branch:** `research/three-layer-agi`  
**Status:** Research sources and non-promoting findings registered; no new glyph mapping or compound-stroke record promoted.

## 1. Purpose and evidence policy

This review extends the Layer-1 source registry with public web sources relevant to (a) component order and component-local stroke order, and (b) the distinction between a formal compound stroke shape and multiple independent stroke primitives.

A source suitability rating is purpose-specific, not a probability that every statement is true. Each source record includes a canonical URL, publisher, publication date, access date, five-dimension rating, rationale, reviewer, and `promotion_effect: none`. The new research findings are explicitly marked as research findings, not exact-glyph component mappings. They do not satisfy the reviewed-record gates in the generic composer.

## 2. Newly registered web sources

| Source | Suitability | Scope and limitation |
|---|---:|---|
| GF 2001—2001, `GB 13000.1 字符集汉字折笔规范` | 5/5 | Official standard for formal classification, naming and ordering of turning-stroke graphic forms in the GB 13000.1 set. Its stated scope is printed Song-style glyphs; it does not prove brush lift or a particular calligrapher's movement. |
| Li Xiaotong & Zhang Xiaoheng (2013), `现代汉字的部件笔顺与部件序` | 4/5 | Full 16-page journal article, with a 514-component stroke-order appendix and component-sequence discussion. It compares two standards and warns against merging their decompositions. The appendix is a modern standardized/teaching reference, not historical calligraphy trajectory evidence. |
| Chen Zijiao (2011), `对外汉语教学视角下的汉字笔画分类` | 3/5 | Journal metadata and abstract reviewed. The abstract proposes basic, special and compound stroke-form categories. Full text was not available in this review, so it is a conceptual lead only. |

Canonical URLs:
- GF 2001—2001: https://www.moe.gov.cn/ewebeditor/uploadfile/2015/01/12/20150112170016626.pdf
- Li & Zhang 2013 full article: https://www.amcle.org/files/file/19-04-%E7%8E%B0%E4%BB%A3%E6%B1%89%E5%AD%97%E7%9A%84%E9%83%A8%E4%BB%B6%E7%AC%94%E9%A1%BA%E4%B8%8E%E9%83%A8%E4%BB%B6%E5%BA%8F/
- Li & Zhang 2013 institutional publication record: https://research.polyu.edu.hk/en/publications/the-writing-order-of-modern-chinese-character-components/
- Chen 2011 journal record: https://dljy.cbpt.cnki.net/portal/journal/portal/client/paper/1048b934768499c04514e641ba9c2c80

The source records are stored in:
`layer1_intelligence/knowledge/sources/calligraphy/reviewed/kaishu_component_stroke_evidence_v1.json`.

## 3. Component-order findings

### 3.1 Do not merge the two component standards

Li & Zhang compare the 1997 GB13000.1 component specification with the 2009 common-component specification. Their inventories and decomposition conventions differ; the article cautions that naive merging can yield different decompositions for the same character. Layer-2 records must therefore identify the selected standard/profile. Cross-standard mappings must not be silently combined.

### 3.2 Component-local stroke order is useful, but only after identity is established

The paper provides a stroke-order table for 514 components under the 2009 common-component standard and discusses a three-level model: general stroke-order rules, component stroke order, and character-specific stroke-order tables. This is a useful source for component-local stroke order after the exact component and standard profile are established independently.

It does not by itself prove that a candidate component tree is correct for a target glyph, nor does it supply brush trajectories for a specific calligraphic work. Its appendix uses SimSun bitmap forms. Thus it can support local stroke-order references, but cannot be treated as a calligraphy execution record.

### 3.3 Li Bai target glyphs remain unresolved

The paper does not directly establish complete exact-glyph component trees and whole-character-to-component stroke partitions for 疑、霜、望. A discussion of a 矢-related component variant in the 疑 example is not enough to infer the whole character's decomposition. No new component membership was promoted for these glyphs.

## 4. Compound-stroke finding

GF 2001—2001 defines a stroke as the minimum unit of a regular-script Chinese glyph and classifies 折 as a stroke-feature family. Its full names describe geometric segments and turning points within a turning-stroke form (for example, 横折竖, commonly shortened to 横折). This supports representing internal segments as trajectory/shape phases of a formal stroke, not as separate stroke primitives.

The standard is a graphic-form classification standard, not a record of an individual brush movement. It does not establish actual pen-lift or recontact behavior in a particular handwritten or calligraphic sample. Chen 2011's abstract offers a compatible pedagogical taxonomy of basic strokes, special turning/hook/bend features, and compound forms, but full text was not reviewed.

**Implementation consequence:** do not split 横折, 竖折, 横撇, 横折折钩, or similar named forms into independent stroke IDs merely because their names can be parsed into directional segments. Record internal geometry as phases unless exact movement evidence establishes multiple separate movements and a lift/recontact boundary. A named taxonomy item alone never satisfies the compound-stroke evidence gate.

## 5. Effect on the corpus and composer

- Added three rated source records: GF 2001—2001 (5/5), Li & Zhang 2013 (4/5), and Chen 2011 (3/5).
- Added four non-promoting research findings to the Layer-1 evidence corpus.
- The existing exact-glyph component records are unchanged.
- `compound_stroke_records` remains empty.
- No new component or compound-stroke mapping is promoted.
- The generic composer code and schema were not changed.
- No Li Bai candidate regeneration was performed because this search did not establish a new exact-scope mapping.
- The geometry-free candidate and CRS fail-closed gate remain unchanged. CRS is not authorized by these research findings.

## 6. Next evidence work

1. Obtain direct target-glyph decomposition evidence for 疑、霜、望 under one explicitly selected component standard.
2. Use the 514-component table only after the exact component tree is independently confirmed; record local order and global stroke partition separately.
3. For compound strokes, seek primary stroke demonstrations or annotated writing samples that expose whether the brush remains in contact, lifts, and recontacts. Formal stroke-form standards classify shapes but do not settle the movement history of every sample.
4. Preserve unresolved cases and rerun the generic composer only after a complete reviewed record is added.

## 7. Sources inspected

- Ministry of Education / State Language Commission, GF 2001—2001, clauses 3.1–3.6 and 6.1–6.2: https://www.moe.gov.cn/ewebeditor/uploadfile/2015/01/12/20150112170016626.pdf
- Li & Zhang, JMCLE 2(1), 2013, pp. 26–41, especially sections 2.1–2.3, section 4, and appendix: https://www.amcle.org/files/file/19-04-%E7%8E%B0%E4%BB%A3%E6%B1%89%E5%AD%97%E7%9A%84%E9%83%A8%E4%BB%B6%E7%AC%94%E9%A1%BA%E4%B8%8E%E9%83%A8%E4%BB%B6%E5%BA%8F/
- Chen Zijiao, Dalian Education College Journal 27(1), 2011, abstract: https://dljy.cbpt.cnki.net/portal/journal/portal/client/paper/1048b934768499c04514e641ba9c2c80
- Ministry of Education / State Language Commission, announcement on GF 0013—2009 and GF 0014—2009: https://www.moe.gov.cn/jyb_xwfb/gzdt_gzdt/moe_1485/tnull_45766.html


## 8. Additional exact-glyph finding: 霜

A second targeted search found two stronger sources for the exact component tree of 霜:

- **GF 3001—1997, 信息处理用 GB 13000.1 字符集汉字部件规范 — 5/5.** Official State Language Commission standard. Clause 3.8 explicitly gives 相 as a compound component in characters including 霜; clause 3.1 defines a stroke as the minimum continuous stroke unit. URL: https://www.moe.gov.cn/ewebeditor/uploadfile/2015/01/12/20150112165337190.pdf
- **Taiwan Ministry of Education, Dictionary of Chinese Character Variants, A04487 霜 — 5/5.** The exact entry describes the upper portion as 雨 and lower portion as 相, then describes 相 as left 木 and right 目. URL: https://dict.variants.moe.edu.tw/dictView.jsp?ID=49483&powerMode=2

Together with GF 0014—2009's explicit 相 = 木 + 目 decomposition, the structural tree **霜 → 雨 + 相 → 雨 + (木 + 目)** is now supported for the standard-form graph 霜. The graph is shared between simplified and traditional Chinese forms; nevertheless, the Taiwan dictionary's form scope is recorded rather than silently generalized.

**Important boundary:** the exact whole-character 霜 stroke sequence and a total, unique mapping of its global strokes to the nested components have not yet been verified against GF 0023—2020 in this review. Therefore this is a component-tree research finding only. No stroke memberships have been assigned, no reviewed component record has been promoted, and no Li Bai candidate was regenerated.

GF 3001—1997 and GF 0014—2009 are distinct component standards (1997 GB13000.1 information-processing standard versus 2009 common-component standard). Their concepts may corroborate the tree, but the two standard inventories must not be merged as though they were one standard.


## 9. Generalizing the 霜 visual-decomposition method

The user's question was whether the same pictorial/visual method used to identify 霜 components can be applied to other characters. The answer is **yes as a candidate-generation and structural-analysis method, but not as unconstrained picture splitting**.

Newly reviewed sources:

- **CNS11643, 部件拆解說明 — 4.8/5.** Official Taiwan CNS11643 character database guidance. It defines basic and compound components; explicitly states that 相 in 霜/廂/湘 is made of 木 + 目; says compound components can be recursively decomposed until basic components; uses the actual published standard glyph form; says component analysis follows actual written shape rather than etymology; uses transformed component forms where applicable; and, when multiple analyses are possible, prefers the one with fewer basic components. URL: https://www.cns11643.gov.tw/pageView.jsp?ID=104&SN=&lang=tw
- **Tomohiko Morioka (2021), “Viewpoints on the Structural Description of Chinese Characters” — 4.4/5.** Scholarly proceedings paper explaining IDS, visual versus etymological decomposition, recurrence/productivity of components, and the difficulty of recognizing components after simplification, transformation, or demotivation. DOI: https://doi.org/10.36824/2020-graf-mori ; full text: https://www.fluxus-editions.fr/gla5-mori.pdf
- **Norbert Kordek (2013), On Some Quantitative Aspects of the Componential Structure of Chinese Characters — 4/5.** Scholarly monograph comparing component inventories and presenting a multi-tier external graphic decomposition of 疑. It is a research lead rather than a normative standard. Full text: https://www.researchgate.net/publication/259502187_On_Some_Quantitative_Aspects_of_the_Componential_Structure_of_Chinese_Characters
- **Taiwan MOE Dictionary, A01848 望 and variant entries — 4.8/5.** Official historical/orthographic evidence for distinctions between 望 and 朢 and historical explanations; it does not directly settle the modern simplified Kaishu visual component tree. URL: https://dict.variants.moe.edu.tw/dictView.jsp?ID=20518&q=1

### 9.1 Reusable visual decomposition workflow

1. Fix the target code point, language/region, script profile, and exact glyph form (e.g. modern simplified Kaishu). Never decompose an unspecified abstract character.
2. Inspect the present glyph visually and identify only immediately recognizable components. A component that appears unchanged elsewhere is stronger evidence than a speculative resemblance.
3. Test proposed components against official component standards and recurrence in other characters. Record which named standard/profile supports each decision.
4. Decompose compound components recursively only when the selected standard allows it and the child components are independently identifiable. For 霜, the supported tree is 霜 → 雨 + 相 → 雨 + (木 + 目).
5. Record positional relations (top/bottom, left/right, enclosure, overlap) and component-form transformations. Do not replace a transformed form with its untransformed dictionary head-form without evidence.
6. Keep external graphic structure separate from historical etymology and from semantic/phonetic function. The three analyses answer different questions and may produce different trees.
7. When sources or plausible decompositions conflict, retain competing candidates and mark unresolved. Do not invent a neat tree to fill the gap.
8. Only after the tree is confirmed, independently verify whole-character stroke order and map each whole-character stroke exactly once to a component-local stroke. Tree confirmation does not prove stroke membership or brush movement.

### 9.2 What this means for 疑

Kordek 2013 presents a detailed four-tier external graphic decomposition candidate for 疑. It includes an immediate left/central/right structure, then 匕 and 矢, with deeper decomposition including 乚, 一, a transformed component inside 矢, 大, 人 and 一. The same monograph discusses competing databases and component identity problems. This is materially stronger than visual guesswork, but it is not a normative GF 0014 mapping for the target modern Kaishu form and does not provide the target-specific complete stroke partition. Therefore 疑 remains an unpromoted candidate pending comparison with the exact target glyph and selected standard.

### 9.3 What this means for 望

The Taiwan MOE dictionary's historical entries distinguish 望 and 朢 and cite explanations involving 亡 and 朢省聲, while related historical 朢 forms are explained through 月、臣 and 壬/𡈼. This warns against conflating historical derivation with the present modern glyph's external graphic structure. Secondary online sources propose inconsistent decompositions (including 亡 + 月 + 王 and 亡 + 𣍢 + 王). Neither is promoted. 望 remains unresolved pending direct standard-specific graphic component evidence.

### 9.4 Stroke mapping remains a separate gate

The GF 0023—2020 PDF endpoint could not be retrieved by the web reader in this pass, and no official per-glyph 霜 stroke sequence plus complete one-to-one component partition was verified. Secondary sources show a 17-stroke sequence, but that alone is not sufficient to populate reviewed stroke membership. Thus no 霜 stroke membership was promoted and no candidate was regenerated.

## 10. Updated implementation boundary

The Layer-1 corpus now has 12 source records with explicit URLs and purpose-specific five-dimension ratings, and 9 research findings. The new findings distinguish:
- general visual decomposition methodology,
- a non-promoted 疑 multi-tier candidate,
- historical evidence but unresolved modern graphic decomposition for 望,
- the requirement to validate stroke partition separately from component tree.

No source rating automatically verifies a glyph claim. No new exact component record or stroke membership was promoted. No composer code, Li Bai score, or Layer 3 changed. CRS remains fail-closed.


## 2026-12-28 — Exact CNS11643 glyph records for 霜、疑、望

**User request:** Continue the exact-glyph evidence audit and save this discussion.

### New primary-source record set

Added one purpose-rated source entry for the official CNS11643 exact-glyph database records:
- 霜 U+971C, CNS 1-7624: https://www.cns11643.gov.tw/wordView.jsp?ID=95780&la=0
- 疑 U+7591, CNS 1-696A: https://www.cns11643.gov.tw/wordView.jsp?ID=92522
- 望 U+671B, CNS 1-5B2C: https://www.cns11643.gov.tw/wordView.jsp?ID=88876

Suitability rating: **4.6/5** for exact CNS11643 glyph IDS descriptions, stroke counts, and listed stroke sequences. The assessment explicitly limits claims to the CNS11643 profile; these records are not GF 0014/GF 0023 standards and do not establish historical calligraphy performance.

### Character findings

**霜**
- Exact CNS11643 IDS: `⿱雨相`.
- Listed sequence: 17 strokes.
- CNS11643 component guidance independently gives 相 = 木 + 目 and explicitly discusses 霜/廂/湘.
- Supported recursive CNS tree: **霜 → 雨 + 相 → 雨 + (木 + 目)**.
- The complete global-to-local stroke partition is still pending exact stroke-by-stroke alignment against the glyph image and component-local sequences. No stroke membership is promoted.

**疑**
- Exact CNS11643 IDS: `⿰𠤕⿱龴疋`.
- Listed sequence: 14 strokes.
- This is an exact-form, source-specific structural record and a useful cross-check for Kordek's deeper scholarly candidate. Do not silently equate CNS component inventory with GF 0014. No complete component-local/global stroke partition is available; no membership is promoted.

**望**
- Exact CNS11643 IDS alternatives: `⿱⿰亡&P4-03;𡈼` and `⿱⿰亡⿴𠂊⺀𡈼`.
- Listed sequence: 11 strokes.
- The encoded component P4-03 and alternate IDS forms must be decoded/reconciled before normalizing the tree. This advances beyond historical-etymology-only evidence but does not justify a naive `亡 + 月 + 王` decomposition. No membership is promoted.

### Evidence and implementation boundary

- The three records are stored as CNS11643-profile findings, not merged into GF standards.
- No component stroke membership or compound-stroke constituent record was promoted.
- `compound_stroke_records` remains empty.
- No composer code, generated candidate, authoritative Li Bai v1.2.1 source score, or Layer 3 was changed.
- CRS remains fail-closed until exact-scope geometry and complete component-to-stroke mapping are available.



**Exact sequence strings transcribed from the CNS11643 records**
- 霜: `一丶乚丨丶丶丿丶一丨丿丶丨乚一一一` (17).
- 疑: `一乚丿一一丿丶乚丶乚丨一丿丶` (14).
- 望: `丶一㇕丿㇕丶丶丿一丨一` (11).

These are stored verbatim as CNS11643 sequence strings. They are not yet component-local assignments, and should not be silently substituted for GF 0023—2020 stroke-order strings.


## 2026-12-28 — CNS11643 decomposition of 地 and component spatial placement

**User question:** Can other characters such as 地 be decomposed using CNS11643, and how should relative component positions (left/right, above/below, etc.) be assigned? Save the discussion.

### Exact CNS11643 example: 地

Official CNS11643 record for 地 (U+5730; CNS 1-4762):
- IDS: `⿰土也`
- Ordered components: 土 (left) + 也 (right)
- Stroke count: 6
- Stroke-order string: `一丨一㇕丨㇕`
- Source: https://www.cns11643.gov.tw/wordView.jsp?ID=83810&la=0

This confirms that the same method used for 霜 can be applied to other exact glyphs. The tree and topological relation are supported for the CNS11643 form; no component-local/global stroke partition or quantitative geometry is asserted.

### Formal spatial relation vocabulary

Unicode 16.0.0 Chapter 18.2 defines Ideographic Description Sequences and their operators as encoding the relative graphic positions of operands. Core relations include:
- `⿰`: left-to-right
- `⿱`: above-to-below
- `⿲`: left-middle-right
- `⿳`: top-middle-bottom
- `⿴`: full surround
- `⿵`, `⿶`, `⿷`, `⿸`, `⿹`, `⿺`, `⿼`, `⿽`: directional enclosure/surround relations
- `⿻`: overlay

CNS11643 IDS search page: https://www.cns11643.gov.tw/searchI.jsp?MD=1&la=0

### Layer-2 recommendation: separate topology from measured geometry

IDS says **where components are in a qualitative structural sense**, not how large or precisely offset they are. It does not specify component width, height, baseline alignment, gap, or visual weight.

Recommended representation has two linked levels:

1. **Structural/topological tree (required when supported):** recursive components, exact IDS operator, ordered operands, source profile, exact glyph/script/form. Example: 地 = `⿰土也`; 霜 = `⿱雨相`, with 相 recursively decomposed as 木 + 目.
2. **Measured component layout (optional, evidence-bound):** for each component occurrence, normalized bounding box in the character cell, e.g. x/y/width/height in [0,1], origin at top-left; optionally center/anchor, baseline, overlap/touch relations, and uncertainty. Measurements must refer to a named glyph exemplar/font or standard glyph, not be treated as universal across styles.

The IDS operator is the source-grounded relation; numeric boxes are a proposed Layer-2 geometry extension and require measurement or authoritative exemplar evidence. Do not derive them from IDS alone. Do not infer stroke ownership from either the tree or boxes.

### Evidence boundary

- Added exact CNS11643 finding for 地 and a rated Unicode 16.0.0 source for IDC/IDS semantics.
- New source suitability rating: 5/5 for Unicode IDS syntax and qualitative spatial relations, explicitly not for quantitative geometry.
- No component stroke memberships or compound strokes promoted.
- No composer, Li Bai source/candidate, or Layer 3 changed.
