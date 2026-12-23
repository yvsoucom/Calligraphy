Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR Symbol Semantic Classification Review

**Status:** Complete first-pass review of all 59 current registry entries; proposed classification only, pending user/practitioner approval  
**Branch:** `research/three-layer-agi`  
**Registry audited:** `layer2_notation/notation_system/taxonomy/symbols.json`  
**Registry version audited:** `0.4.0`  
**Registry blob SHA audited:** `848fad51a3b8448a7c8d7d5c96897307da18f5a0`

## 1. Purpose and decision boundary

This review examines every current registry entry to determine whether it is:

1. a reusable notation symbol owned by exactly one of the three established domains;
2. a structural delimiter/container marker better represented by score hierarchy or grammar;
3. an epistemic/status value better represented as typed metadata;
4. an overloaded concept that needs a narrower definition or semantic split before canonicalization.

The established canonical namespaces remain:

- `cwsr.work.*`
- `cwsr.rhythm.*`
- `cwsr.performance.*`

A retained symbol receives exactly one owning domain and one globally unique canonical ID. Existing `category` is descriptive metadata only; it does not establish ownership.

**This is not approval to edit the registry.** No canonical IDs are committed by this review. The proposed names below are migration candidates, not production identifiers.

## 2. Classification vocabulary

- **WORK** — authored work structure, composition, character/component organization, spatial/compositional relationships and editorial segmentation.
- **RHYTHM** — temporal organization: beat, duration, pause, tempo, cadence, suspension and temporal change.
- **PERFORMANCE** — execution/intention during a writing session: brush actions, pressure/dynamics, ink/material condition and expressive realization.
- **MOVE OUT** — not a reusable symbol. Represent as schema structure, typed event data, or epistemic/status metadata.
- **REFINE** — the current definition spans domains or conflates meanings; split or narrow it before assigning a single owner.

Confidence refers to the proposed semantic owner/disposition, not to the validity of the current glyph.

## 3. Full review of all 59 entries

| # | Current ID | Glyph | Current meaning (short) | Proposed disposition | Candidate canonical ID / representation | Confidence and rationale |
|---:|---|:---:|---|---|---|---|
| 1 | `accent` | ● | Emphasized attack/moment | RHYTHM | `cwsr.rhythm.accent` | High. “Attack” and marked moment are temporal emphasis; keep distinct from general visual focus. |
| 2 | `beat` | │ | Beat / temporal boundary | RHYTHM | `cwsr.rhythm.beat` | High. Explicit temporal unit/boundary. |
| 3 | `short_pause` | · | Brief pause | RHYTHM | `cwsr.rhythm.short_pause` | High. Temporal pause, not a structural container delimiter. |
| 4 | `long_pause` | ∥ | Held pause or separation | RHYTHM, after narrowing | `cwsr.rhythm.long_pause` | Medium. “Held pause” is rhythm; “separation” could be structural. Define this as duration/temporal hold and model separation elsewhere. |
| 5 | `continuity` | → | Continue or connect | REFINE | No canonical ID yet | Low. Could mean work-level continuity between authored units or performance continuity between actions. Split/narrow the semantics; do not assign based on mixed category. |
| 6 | `lift` | ↑ | Lift/release of brush | PERFORMANCE | `cwsr.performance.lift` | High. Physical/tool action or intended gesture. “Release” should not be conflated with rhythmic release. |
| 7 | `press` | ↓ | Pressure intention | PERFORMANCE | `cwsr.performance.press` | High. Explicit execution/pressure intention. |
| 8 | `accelerate` | ↗ | Increase speed | RHYTHM | `cwsr.rhythm.accelerate` | High. Temporal rate change; not geometric acceleration. |
| 9 | `decelerate` | ↘ | Decrease speed | RHYTHM | `cwsr.rhythm.decelerate` | High. Temporal rate change. |
| 10 | `sustain` | ≈ | Sustain/maintain | REFINE | No canonical ID yet | Medium-low. Could mean duration/holding (rhythm), maintaining pressure/gesture (performance), or visual continuity (work). Define the object being sustained; split if needed. |
| 11 | `transition` | ◇ | Turn or transition | REFINE | No canonical ID yet | Low. “Turn” may be a brush action; “transition” may be a work-level structural relation or temporal transition. Existing meaning is too broad for one owner. |
| 12 | `focus` | ◎ | Expressive focus | PERFORMANCE, after narrowing | `cwsr.performance.focus` | Medium. Treat as an intended/realized performance emphasis, not as visual alignment or work structure. If it means compositional focal hierarchy, that is a separate WORK concept. |
| 13 | `group_open` | ⟦ | Begin grouped unit | MOVE OUT | Typed group/container start in score grammar | High. It is a paired syntax/container delimiter; hierarchy and group membership should carry this information, not a domain-owned symbol. |
| 14 | `group_close` | ⟧ | End grouped unit | MOVE OUT | Typed group/container end in score grammar | High. Same rationale as `group_open`; validate balanced containers structurally. |
| 15 | `line_boundary` | / | Editorial/symbolic line boundary | WORK | `cwsr.work.line_boundary` | High. This denotes an authored/editorial segmentation concept, not a parser's line-open/close token. Preserve the caution that it does not assert historical lineation without source evidence. |
| 16 | `section_boundary` | // | Section boundary | WORK | `cwsr.work.section_boundary` | High. Authored work segmentation. Distinguish from page/line container delimiters and source-verified historical divisions. |
| 17 | `center_axis` | ↕ | Central axis/axis relation | WORK | `cwsr.work.center_axis` | High. Spatial/compositional relation. |
| 18 | `balance` | ⚖ | Compositional balance | WORK | `cwsr.work.balance` | High. Work-level visual organization; not a physical force measurement. |
| 19 | `proportion` | ∶ | Relative proportion | WORK | `cwsr.work.proportion` | High. Relationship between authored components/units. |
| 20 | `white_space` | □ | Intentional negative space | WORK | `cwsr.work.white_space` | High. Composition/layout property. |
| 21 | `density` | ▦ | Visual density/openness | WORK | `cwsr.work.density` | High. Current definition is visual density. Do not reinterpret as temporal event density without a separate rhythm concept. |
| 22 | `alignment` | ≡ | Alignment/shared axis | WORK | `cwsr.work.alignment` | High. Spatial/layout relationship. |
| 23 | `contrast` | ≠ | Contrast between units | WORK | `cwsr.work.contrast` | Medium-high. Current definition is compositional comparison. If a future performance contrast is needed, model it as a distinct concept. |
| 24 | `echo` | ↭ | Visual or gestural echo | REFINE | No canonical ID yet | Medium-low. “Visual echo” is WORK; “gestural echo” may be PERFORMANCE or a relation between performance events. Split or narrow before assigning one owner. |
| 25 | `variation` | ∿ | Form, scale, direction or pace variation | REFINE | No canonical ID yet | Low. The definition explicitly mixes work properties and temporal pace. Separate work-form variation from rhythm/tempo variation; do not give one ID two owners. |
| 26 | `cluster` | ⌒ | Grouping of characters/components | WORK | `cwsr.work.cluster` | High. Compositional grouping. Distinguish semantic grouping from the group container syntax represented by `group_open/close`. |
| 27 | `spread` | ⇔ | Spatial expansion | WORK | `cwsr.work.spread` | High. Spatial arrangement. |
| 28 | `compress` | ⇄ | Spatial compression | WORK | `cwsr.work.compress` | High. Spatial arrangement. |
| 29 | `visual_flow` | ⤴ | Directional visual movement | WORK | `cwsr.work.visual_flow` | High. Composition-level visual reading path, not the physical brush trajectory. |
| 30 | `cadence` | ⌁ | Rhythmic closure | RHYTHM | `cwsr.rhythm.cadence` | High. Phrase-like temporal closure. |
| 31 | `suspension` | … | Held expectation | RHYTHM | `cwsr.rhythm.suspension` | High. Temporal expectation/holding. |
| 32 | `release` | ↟ | Release after tension/pressure/pause | REFINE | No canonical ID yet | Medium-low. Release after a pause/tension is RHYTHM; release of brush pressure/tool contact is PERFORMANCE. Separate temporal resolution from physical release. |
| 33 | `brush_turn` | ↻ | Redirect brush movement | PERFORMANCE | `cwsr.performance.brush_turn` | High. Specific brush action. |
| 34 | `brush_gesture` | 〰 | Gesture/movement intention | PERFORMANCE | `cwsr.performance.brush_gesture` | High. Explicit performance/gesture concept; do not encode trajectory geometry in the symbol itself. |
| 35 | `ink_wet` | ◉ | Wet/rich ink condition | PERFORMANCE | `cwsr.performance.ink_wet` | High. Material state encountered/used in performance. Preserve epistemic distinction between observed, intended and inferred condition. |
| 36 | `ink_dry` | ░ | Dry/depleted ink condition | PERFORMANCE | `cwsr.performance.ink_dry` | High. Material state in execution; distinguish material observation from rendered appearance. |
| 37 | `ink_flying_white` | ╱ | Flying-white effect | PERFORMANCE | `cwsr.performance.ink_flying_white` | Medium-high. A brush/ink execution effect. It may be observed in a work image, but the notation concept describes a performance/material effect; provenance must identify whether observed or inferred. |
| 38 | `expression_peak` | ✦ | Local expressive peak | PERFORMANCE | `cwsr.performance.expression_peak` | Medium. Assign to performance as expressive execution. If used as a compositional emphasis marker independent of performance, define a separate WORK concept. |
| 39 | `page_open` | 【 | Begin page scope | MOVE OUT | Page node/container in work hierarchy | High. The score already has page hierarchy; use page object identity and structure rather than symbol registry entries. |
| 40 | `page_close` | 】 | End page scope | MOVE OUT | Page node/container in work hierarchy | High. Same as `page_open`; validate document structure. |
| 41 | `character_open` | ⟨ | Begin character scope | MOVE OUT | Character node/container in work hierarchy | High. Character occurrence is a typed score entity, not a reusable notation symbol. |
| 42 | `character_close` | ⟩ | End character scope | MOVE OUT | Character node/container in work hierarchy | High. Same as `character_open`; use hierarchy. |
| 43 | `stroke_event` | • | One declared stroke event | MOVE OUT | `event_type: "stroke"` plus stable `event_id` | High. This is an event-kind marker, not a semantic symbol. The event model already separates `event_type` and occurrence identity from symbol references. |
| 44 | `unspecified` | — | Not specified | MOVE OUT | Typed value such as `epistemic_status: "unspecified"` | High. A value/state, not a reusable glyph-bearing notation concept. Must not be treated as zero, false or absent. |
| 45 | `unknown` | ? | Unknown/not established | MOVE OUT | Typed value such as `epistemic_status: "unknown"` | High. Epistemic status metadata; keep distinct from unspecified and unverified. |
| 46 | `unverified` | ※ | Present but not verified | MOVE OUT | Typed verification/provenance status | High. Verification state, not a notation symbol. Keep distinct from unknown and unspecified. |
| 47 | `line_open` | 〈 | Begin line scope | MOVE OUT | Line node/container in work hierarchy | High. The line hierarchy should express this directly. |
| 48 | `line_close` | 〉 | End line scope | MOVE OUT | Line node/container in work hierarchy | High. Same as `line_open`; validate structure rather than resolving a symbol. |
| 49 | `components` | ⊞ | Multi-component character | WORK | `cwsr.work.components` | High. Character composition/structure. |
| 50 | `left_right` | ↔ | Left-right character structure | WORK | `cwsr.work.left_right` | High. Character component arrangement. |
| 51 | `top_bottom` | ⇵ | Top-bottom character structure | WORK | `cwsr.work.top_bottom` | High. Character component arrangement. |
| 52 | `single_component` | ○ | Single-component character | WORK | `cwsr.work.single_component` | High. Character structural classification. |
| 53 | `semi_surrounding` | ⊏ | Semi-surrounding structure | WORK | `cwsr.work.semi_surrounding` | High. Character component arrangement. |
| 54 | `tempo_mark` | ♩= | Tempo in quarter-note BPM | RHYTHM | `cwsr.rhythm.tempo_mark` | High, with unit clarification. Preserve explicit unit/BPM semantics; do not assume all CWSR time bases are musical BPM. |
| 55 | `dynamic_p` | p | Soft dynamic | PERFORMANCE | `cwsr.performance.dynamic_p` | High. Execution intensity/dynamic instruction; clarify whether authored intention or observed performance. |
| 56 | `dynamic_mp` | mp | Moderately soft dynamic | PERFORMANCE | `cwsr.performance.dynamic_mp` | High. Same as `dynamic_p`. |
| 57 | `dynamic_mf` | mf | Moderately strong dynamic | PERFORMANCE | `cwsr.performance.dynamic_mf` | High. Same as `dynamic_p`. |
| 58 | `dynamic_f` | f | Strong dynamic | PERFORMANCE | `cwsr.performance.dynamic_f` | High. Same as `dynamic_p`. |
| 59 | `beat_count` | × | Number of beats/multiplier | RHYTHM | `cwsr.rhythm.beat_count` | High. Temporal count/multiplier; schema must define whether value is count, ratio or duration multiplier. |

## 4. Summary of the first-pass disposition

| Disposition | Count | Treatment |
|---|---:|---|
| Retain as WORK candidates | 18 | Assign one WORK owner after approval; canonical IDs listed above. |
| Retain as RHYTHM candidates | 10 | Assign one RHYTHM owner after approval; canonical IDs listed above. |
| Retain as PERFORMANCE candidates | 13 | Assign one PERFORMANCE owner after approval; canonical IDs listed above. |
| Move out of symbol registry | 12 | Represent as hierarchy/container structure, event type or epistemic/verification metadata. |
| Refine/split before ownership | 6 | Do not assign canonical IDs until meaning is narrowed or split. |
| **Total** | **59** | Every current registry entry reviewed. |

The 13 PERFORMANCE candidates include `focus`, `expression_peak`, and four dynamic levels. The 18 WORK candidates include work segmentation and character/component structure. Counts are a review tally, not a registry migration operation.

## 5. Specific treatment of the 6 concepts requiring refinement

These are the principal semantic blockers to a clean one-domain-per-symbol registry:

1. **continuity** — decide whether the intended concept is continuity between work units, continuity between performance actions, or both. If both, create distinct definitions and IDs with distinct semantics.
2. **sustain** — specify whether the sustained object is temporal duration, brush pressure/gesture, or visual state.
3. **transition** — distinguish a compositional/work transition from a physical brush turn or a temporal transition.
4. **echo** — separate visual/compositional echo from repeated or imitative performance gesture.
5. **variation** — split work-form variation from rhythm/tempo variation; current definition explicitly includes both.
6. **release** — distinguish rhythmic release/resolution from physical brush/tool/pressure release. Do not conflate with `lift`.

A single symbol ID must never be assigned to two owning domains. If a concept legitimately exists in more than one domain, create separately defined domain-owned symbols and state their relationship explicitly.

## 6. Structural and epistemic items moved out of the registry

### 6.1 Hierarchical structure instead of delimiter symbols

Proposed removals from the symbol registry:

- `group_open`, `group_close`
- `page_open`, `page_close`
- `line_open`, `line_close`
- `character_open`, `character_close`

These should be expressed through typed hierarchy/container records and parent-child relationships. The schema/renderer may still emit visual brackets or boundary glyphs as a **rendering convention**, but those glyphs should not be treated as domain-owned semantic symbols or required score annotations.

### 6.2 Event kind instead of symbol

- `stroke_event` should become an event type such as `event_type: "stroke"`.
- Each stroke occurrence has its own stable `event_id`.
- A stroke occurrence may carry zero or more `symbol_uses[]`; it is not itself a symbol definition.

### 6.3 Epistemic and verification values instead of symbols

- `unspecified`: a value/state meaning the score does not specify a property.
- `unknown`: a value/state meaning the property is not known or established.
- `unverified`: a claim/value is present but verification is incomplete.

These must remain distinguishable and should be represented in typed status/provenance fields. A display renderer may choose visual marks for them, but those marks are presentation of metadata, not canonical symbol IDs.

## 7. Li Bai score references not present in the registry

The inspected Li Bai score references 20 distinct current IDs (580 occurrences). Two IDs are absent from the 59-entry registry:

| Legacy/current reference | Initial interpretation | Proposed handling | Confidence |
|---|---|---|---|
| `sequence_cross_checked` | A verification or validation result about sequence order | Move to typed validation/verification metadata, e.g. a sequence-check result with method, status and provenance. Do not add as a notation symbol unless the user establishes that it is an authored score mark. | Medium-high |
| `stroke_subtype_pending` | An unresolved stroke-taxonomy classification | Move to a typed classification state, e.g. `stroke_subtype_status: "pending"`, while keeping any known subtype separate. Do not add as a notation symbol. | Medium-high |

These are hypotheses based on their names and usage context; inspect all exact occurrences and surrounding fields before implementing the migration. Preserve the original values in a migration report or compatibility adapter until their meaning is confirmed. Do not silently drop either value.

## 8. Registry-version mismatch

The current Li Bai score declares:

- `schema_version: 0.7.0`
- `score_version: 0.8.0`
- `notation.symbol_registry_version: 0.3.3`

The inspected registry file declares `registry_version: 0.4.0`.

This review cannot establish whether the score is intentionally pinned to an earlier registry snapshot or whether its metadata is stale. Before changing the score:

1. locate the exact 0.3.3 registry snapshot or reconstruct it from version control;
2. compare all 20 referenced IDs and their definitions against that snapshot;
3. establish whether 0.4.0 is backward compatible and whether aliases/removals occurred;
4. pin each score instance to the exact registry version it was authored and validated against;
5. only update the score's registry version as part of a tested migration that also updates references and provenance.

Do not change the score's version field merely to make it match the latest file.

## 9. Proposed canonical candidate inventory

Subject to approval and refinement, the following candidates are ready for canonical ID migration:

### WORK candidates (18)
`line_boundary`, `section_boundary`, `center_axis`, `balance`, `proportion`, `white_space`, `density`, `alignment`, `contrast`, `cluster`, `spread`, `compress`, `visual_flow`, `components`, `left_right`, `top_bottom`, `single_component`, `semi_surrounding`.

### RHYTHM candidates (10)
`accent`, `beat`, `short_pause`, `long_pause`, `accelerate`, `decelerate`, `cadence`, `suspension`, `tempo_mark`, `beat_count`.

### PERFORMANCE candidates (13)
`lift`, `press`, `focus`, `brush_turn`, `brush_gesture`, `ink_wet`, `ink_dry`, `ink_flying_white`, `expression_peak`, `dynamic_p`, `dynamic_mp`, `dynamic_mf`, `dynamic_f`.

### Move out of registry (12)
`group_open`, `group_close`, `page_open`, `page_close`, `character_open`, `character_close`, `line_open`, `line_close`, `stroke_event`, `unspecified`, `unknown`, `unverified`.

### Refine before canonicalization (6)
`continuity`, `sustain`, `transition`, `echo`, `variation`, `release`.

**Tally check:** 18 + 10 + 13 + 12 + 6 = 59. This row-based tally matches the 59 entries in the audited registry. No unresolved concept is counted as a ready-to-migrate canonical symbol.

## 10. Migration and validation requirements

After the user approves the classification:

1. Correct the candidate tally and freeze one disposition for each of the 59 legacy IDs.
2. Define a complete legacy-ID alias/migration map. Every legacy ID must resolve to exactly one of:
   - one canonical domain-prefixed symbol ID;
   - a typed schema field/value or event type;
   - an explicit deprecated/unsupported status with a documented migration rule.
3. Add a required `domain` field to each retained registry symbol and validate that its ID prefix matches the owner.
4. Keep descriptive category/tags separate from `domain`.
5. Keep glyphs and renderer-specific display codes separate from canonical IDs.
6. Update the canonical score schema's dotted-ID grammar and typed `symbol_uses[]` contract in a forward schema version while preserving the existing 0.7.0 compatibility strategy.
7. Add a semantic validator for global ID uniqueness, single-domain ownership, typed references, event/domain compatibility, alias ambiguity and registry-version resolution.
8. Adapt the renderer to resolve canonical IDs and legacy aliases; render container boundaries from hierarchy rather than requiring delimiter symbols.
9. Migrate the Li Bai fixture and three performance scenarios only after their field semantics and registry pin are resolved.
10. Test legacy rendering, all aliases, unknown IDs, invalid domain prefixes, multiple symbol uses per event, events with no symbols, status metadata, stable event identity, and RSL traceability.

## 11. Scope and status

- Reviewed all 59 entries in registry version 0.4.0.
- Cross-checked the Li Bai machine score's 20 distinct symbol references and the two missing IDs.
- Recorded the score/registry version mismatch without changing either version.
- This document is a first-pass semantic review and proposes no final ownership for the six ambiguous concepts.
- No production symbol registry, schema, score instance, renderer, PDF, test or workflow was changed.
- No tests were run or claimed.
- All documentation changes target `research/three-layer-agi`; `master` remains untouched.

 
## 12. Decision update — no backward compatibility and revised ink ownership

**2026-12-22 authoritative update:** The earlier instructions in this review to preserve legacy aliases, use a compatibility adapter, or keep old IDs resolvable are superseded. Migrate old IDs directly to canonical IDs or typed non-symbol fields. Do not retain aliases or a runtime compatibility resolver. The temporary worksheet at `../migration/legacy_id_mapping_v0.1.json` is a non-runtime migration artifact and is deleted after successful verification.

The three ink entries (`ink_wet`, `ink_dry`, `ink_flying_white`) require one further ownership refinement against the established distinction: visible ink appearance in a completed work is WORK; physical ink preparation, loading, replenishment and handling are PERFORMANCE. The migration worksheet therefore proposes WORK-side visible-appearance concepts for these labels only. If a score field actually describes material condition or handling, define a distinct PERFORMANCE concept rather than reusing the WORK concept. This update does not infer a physical cause from a visible trace.

The 41 candidate IDs remain proposals, not approved production IDs. Six concepts remain unresolved as described above. No production registry, schema, score or renderer was changed by this documentation update.
