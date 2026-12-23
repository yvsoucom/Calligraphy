# Cross-script component and constituent record model

**Version:** 1.0.0 (proposed)  
**Layer:** Layer 2 symbolic knowledge and notation records  
**Scope:** Han, Japanese Kana and Korean Hangul

## Purpose

This model separates three things that must not be collapsed:

1. **Identity** — the reusable abstract constituent (a Han component, Kana grapheme, or Hangul Jamo).
2. **Form** — a script-, region-, orthography-, period-, position-, style- or exemplar-qualified written form.
3. **Occurrence** — the use of an identity/form inside a specific character, grapheme sequence or Hangul syllable block.

The same JSON Schema envelope is used across the three families, but conditional rules constrain the constituent kind to the relevant family. This is a shared data contract, not a claim that the three scripts have the same linguistic or graphic structure.

## Files

- `../../schemas/component-records.schema.json` — Draft 2020-12 schema; top-level accepts one identity, form or occurrence record and exposes each definition under `$defs`.
- `family_profiles.json` — family-specific model boundaries and implementation status.
- `han/kaishu_pilot.json` — first staged pilot profile.
- Existing `../work/components.json` remains the CWSR WORK *concept partition* (10 abstract taxonomy concepts). It is not a canonical inventory of component identities and is not replaced by this record model.

## ID namespaces

- Identity: `cwsr.constituent.<stable-id>`
- Form: `cwsr.form.<stable-id>`
- Occurrence: `cwsr.occurrence.<stable-id>`

Do not reuse one ID across identity, form and occurrence. Do not use a glyph string as a stable ID.

## Family semantics

### Han

`script_family: han`, `constituent_kind: han_component`. This family covers Chinese Hanzi, Japanese Kanji and Korean Hanja, but each form must carry its own script profile and regional/orthographic/historical context. Shared identity is allowed only when supported; do not equate a Unicode unification decision with identical calligraphic form or segmentation.

### Kana

`script_family: kana`, `constituent_kind: kana_grapheme`. Keep Hiragana, Katakana and historical Kana profiles distinct. Small Kana, dakuten/handakuten, combined sequences and cursive ligatures are represented through occurrences, composition relations or form records as appropriate, not as Han components.

### Hangul

`script_family: hangul`, `constituent_kind: hangul_jamo` or `hangul_compound_jamo`. The occurrence host can be a `hangul_syllable_block`; positional slots (choseong, jungseong, jongseong) are recorded on occurrences. Syllable-block spatial composition does not establish temporal writing order.

## Evidence and ordering

Evidence is claim-specific. Decomposition, form, historical correspondence, semantic/phonetic role, composition, stroke order and calligraphic execution are separate claim types. Record source applicability and uncertainty. Occurrence ordering uses explicit pairwise constraints, not an invented total order. A derived constraint must identify its rule and remain marked as derived.

Static images can support visible-form or decomposition hypotheses, but cannot establish temporal stroke order or physical brush trajectories. Layer 2 records symbolic identities, forms, relations and evidence; Layer 3 owns geometry and execution.

## Initial implementation: Chinese Kaishu

`han/kaishu_pilot.json` selects the existing `kaishu` WORK script profile and Yan Zhenqing's 《多寶塔碑》 as the first staged exemplar. It links to `han/kaishu_registry.json`, an empty registry scaffold with separate identity, form and occurrence collections. No component records have been populated yet. Exact witness/source alignment, rights review and claim-level evidence must precede catalogue acceptance.

Kana and Hangul are schema-compatible from the start, but their catalogues are explicitly not implemented by this pilot.

## Status and migration boundary

All records created under this model begin as proposed/candidate material until reviewed. This addition does not modify the active CWSR score schema, character notation-record schema, composer, resolver, renderer, existing component concept partition, or prior per-script candidate registries. Existing records are not silently migrated. Before operational use, a semantic validator must resolve identity/form/occurrence references, ensure referenced records share compatible family/profile scope, check host-unit and composition consistency, validate order-constraint graphs, and distinguish source-backed from rule-derived claims. JSON Schema validation alone cannot establish those cross-record invariants.
