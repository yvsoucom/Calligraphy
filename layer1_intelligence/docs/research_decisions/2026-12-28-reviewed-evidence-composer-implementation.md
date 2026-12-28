<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# Reviewed Evidence and Generic Composer Implementation

**Date:** 2026-12-28  
**Branch:** `research/three-layer-agi`  
**Status:** Implemented and CI-validated; the reviewed compound-stroke record corpus remains empty pending direct evidence.

## 1. Implemented capabilities

### 1.1 Structured source reliability

`layer1_intelligence/knowledge/knowledge_discovery.py` now provides:
- `assess_source_reliability`: a 1–5 assessment across institutional authority, claim specificity, method transparency, editorial review, and independence/stability;
- `attach_source_assessment`: attaches the assessment to a discovered source while preserving `discovered_unreviewed` and `unverified` status.

The rating is source suitability for a stated purpose, not a truth probability. It has `promotion_effect: none`; a high score never verifies a claim. Claim-level evidence and review remain independent gates.

### 1.2 Exact-glyph component and component-local stroke mapping

Added `layer1_intelligence/knowledge/reviewed_calligraphy_evidence.py`. The generic composer now loads reviewed evidence from the Layer-1 corpus and requires:
- exact glyph;
- exact script profile;
- exact character-form scope;
- reviewed record status and reviewer;
- registered source IDs with structured source assessments;
- claim text/paraphrase, exact locator and source references;
- total, unique mapping of every character stroke exactly once.

The composer materializes component `stroke_refs`, then derives:
- `character_sequence_index`: the stroke's order in the whole character;
- `component_sequence_index`: its order within the owning component.

Candidate decomposition records cannot assign membership. The mapping is fail-closed if any stroke is missing, duplicated, or the component tree is not verified for the exact scope.

The curated corpus is:
`layer1_intelligence/knowledge/sources/calligraphy/reviewed/kaishu_component_stroke_evidence_v1.json`.

Current reviewed Kaishu records:
- 月, 上, 乡, 头: each treated as one independent-character component, not split into pictorial fragments;
- 明: 日 + 月, with the standard whole-character order mapped to local indices 1–4 for 日 and 1–4 for 月;
- 床: 广 + 木 retained as a pedagogical candidate only; it is not promoted and no stroke memberships are assigned.

The reviewed records are scoped to the modern standardized simplified Chinese character form and Kaishu. Composer requests without an explicit compatible language/form scope do not receive these mappings.

### 1.3 Independent compound-stroke movement audit

The composer keeps compound-stroke audit separate from character-component membership.

Reviewed compound records must identify exact glyph/script/form/stroke scope, source IDs, claim evidence and locators, reviewer, ordered constituents, movement continuity, constituent unit kind, and lift/recontact evidence.

The implementation distinguishes:
- multiple separate movements made of stroke primitives; these may populate the ordered CWSR constituent-stroke sequence;
- one continuous movement with internal trajectory phases; these phases are recorded as trajectory phases and are **not** counted as independent strokes or rhythm stroke units.

A compound taxonomy label or human-authored grouping alone remains review-required. No compound-stroke record has yet been promoted into the Li Bai corpus; the current compound evidence list is intentionally empty.

### 1.4 Retrieval boundary

The dedicated reviewed component corpus is excluded from the generic glyph resolver and generic unreviewed retrieval report. This prevents the same evidence from being misreported as an ordinary discovery candidate or from inflating unrelated character-knowledge counts.

## 2. Current reviewed source records

Three official PRC national standards are registered with URLs and provisional source-suitability assessments:

- GF 0013—2009, 现代常用独体字规范: https://www.moe.gov.cn/jyb_xwfb/moe_2082/siju/yywzxxgls/ztzl_yywzgfbz/201001/W020261126347338503091.pdf
- GF 0014—2009, 现代常用字部件及部件名称规范: https://hudong.moe.gov.cn/jyb_xwfb/moe_2082/siju/yywzxxgls/ztzl_yywzgfbz/201001/W020261126346675929350.pdf
- GF 0023—2020, 通用规范汉字笔顺规范: https://www.moe.gov.cn/jyb_sjzl/ziliao/A19/202103/W020210318300204215237.pdf

Each is provisionally rated 5/5 for its stated normative scope using the five-dimension rubric. The corpus stores title, publisher, URL, publication/access dates, source type, assessment rationale, reviewer, claim paraphrases, and locators. The rating is not used as a claim-verification shortcut.

## 3. Li Bai candidate regenerated

The generic composer regenerated the separate candidate and coverage report through GitHub Actions:

- Candidate: `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_v1.2.1.geometry_free_candidate.json`
- Coverage: `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_v1.2.1.geometry_free_candidate.coverage.json`
- Generator workflow: https://github.com/yvsoucom/Calligraphy/actions/runs/52155392841
- Full test-suite workflow: https://github.com/yvsoucom/Calligraphy/actions/runs/52155392914
- Candidate-generation bot commit: `64a86a973898fc73ce5f0549719280626090b170`

Candidate audit:
- 20 character occurrences; 17 unique glyphs;
- 153 stroke occurrences;
- 40 assigned component memberships; 113 unresolved;
- eight occurrences assigned across 月 (two), 上 (one), 乡 (one), 头 (two), and 明 (two);
- 明 is represented as 日 + 月 with separate component-local indices;
- 床 retains a candidate 广 + 木 tree but all seven memberships remain unresolved;
- all other glyphs without reviewed exact-scope component records remain unresolved.

The generated score is still a geometry-free Layer-2 CWSR candidate, not a CRS realization. The 113 unresolved memberships block CRS generation. The candidate also lacks the required target-specific realization geometry. No CRS score instance was generated.

## 4. Validation

The full GitHub Actions workflow completed successfully on the latest request commit:
- CWSR v1.2.1 schema and semantic conformance tests passed;
- the complete repository unittest suite passed;
- the focused generic-composer and schema tests in the score-generation workflow passed;
- the generic composer regenerated and committed the candidate successfully.

The first full-suite run before the retrieval-boundary exclusion found one failure because the new corpus was also counted by the older generic character resolver. The resolver and generic retrieval report now explicitly exclude that corpus; the subsequent full-suite run passed.

## 5. Preservation

- All changes are on `research/three-layer-agi`.
- `master` was not modified.
- The authoritative Li Bai CWSR v1.2.1 source score was not modified.
- No Layer-3 simulator or renderer implementation was modified.
- No compound-stroke constituents, brush trajectories, or memberships were fabricated.
- No CRS score instance was generated.

## 6. Next evidence work

1. Continue exact-glyph component research for the remaining Li Bai glyphs, especially 疑、霜、望 and the unresolved simple/compound structures.
2. Inspect the full Li & Zhang component-order paper and other authoritative evidence before promoting further component-local mappings.
3. Populate compound-stroke audit records only after direct evidence establishes movement continuity, constituent unit type, order, and lift/recontact behavior.
4. Regenerate the candidate and rerun validation after each reviewed evidence promotion.
5. Keep the CRS gate fail-closed until all required memberships and target-specific realization data are supported.
