Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR Symbol Identifier Inventory and Domain Ownership Audit

**Status:** Initial repository inventory; semantic classification and practitioner review pending  
**Branch:** `research/three-layer-agi`  
**Audit basis:** Current branch tree and exact files listed below

## 1. Confirmed identifier policy

The user confirms that CWSR symbol identifiers must be **domain-specific and unique**.

Canonical symbol IDs identify reusable notation concepts, not score-local occurrences. Each canonical ID must:
- belong to exactly one owning notation domain;
- be globally unique across the complete CWSR symbol registry (not merely unique within a domain);
- use a stable, explicit domain prefix;
- remain independent of glyph shape, display label, short family code and renderer implementation;
- remain stable when the visual glyph is redesigned.

Initial canonical namespaces:
- `cwsr.work.*`
- `cwsr.rhythm.*`
- `cwsr.performance.*`

The domain prefix is the semantic owner, not a claim that a symbol can never be referenced by another domain. Cross-domain use, if allowed, must be explicit and validated; it must not change the symbol's owning domain.

Score-local occurrences (stroke event, character occurrence, rhythm record, performance event, phase, etc.) receive their own unique instance IDs and reference symbol IDs as types. Repeated occurrences must not reuse the symbol ID as their instance identity.

## 2. Files audited

- `layer2_notation/notation_system/taxonomy/symbols.json`
- `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_machine_score_v0.8.0.json`
- `layer2_notation/notation_instance/performance_scenarios/01_quiet_studio.json`
- `layer2_notation/notation_instance/performance_scenarios/02_large_format_live.json`
- `layer2_notation/notation_instance/performance_scenarios/03_contextual_presentation.json`
- `layer1_intelligence/notation_authoring/rendering/pdf/cwsr_score_renderer.py`
- `tests/test_cwsr_score_renderer.py`
- `tests/test_cwsr_performance_scenarios.py`
- `layer2_notation/notation_system/schemas/cwsr-score.schema.json`

## 3. Registry findings

Current registry metadata:
- Registry version: `0.4.0`
- Number of symbol entries: **59**
- Duplicate current IDs: **0**
- Current IDs are short unqualified names, e.g. `accent`, `beat`, `short_pause`, `brush_gesture`, `visual_flow`, `stroke_event`, `unverified`.

The registry has a `category` field, but it is not a canonical single-domain ownership field. Categories include values such as `rhythm`, `performance`, `structure`, `expression`, `epistemic`, and mixed categories such as `rhythm_expression`, `performance_structure`, `rhythm_performance`, `structure_rhythm`, `structure_expression` and `character_structure`.

Therefore:
- The existing category cannot safely be treated as the owning domain.
- Some entries appear to be cross-domain or generic infrastructure concepts; they require semantic review before assigning a single owner.
- Keep descriptive category/tags separate from the required canonical `domain` ownership property.
- Do not mechanically prefix every ID based only on its current category.

The current registry has no duplicate IDs, but it does not yet enforce the newly confirmed domain-specific namespace rule.

## 4. Score reference findings

The current Li Bai machine score declares:
- `schema_version: 0.7.0`
- `score_version: 0.8.0`
- `notation.symbol_registry_version: 0.3.3`

It contains 20 distinct referenced symbol IDs and 580 total symbol-reference occurrences. Its referenced IDs include:
`accent`, `cadence`, `components`, `continuity`, `dynamic_mf`, `dynamic_mp`, `dynamic_p`, `left_right`, `section_boundary`, `semi_surrounding`, `sequence_cross_checked`, `short_pause`, `single_component`, `stroke_event`, `stroke_subtype_pending`, `sustain`, `top_bottom`, `unspecified`, `unverified`, `visual_flow`.

Two referenced IDs are not present in the current 59-entry registry:
- `sequence_cross_checked`
- `stroke_subtype_pending`

This is a concrete registry/reference integrity gap. It must be resolved by determining whether each is a missing reusable symbol, a score status/value that should not be a symbol, or a legacy/deprecated token. Do not invent registry entries without semantic review.

The score's declared registry version (`0.3.3`) does not match the currently inspected registry file's version (`0.4.0`). Confirm whether this is intentional historical pinning or stale score metadata before updating it. Do not silently rewrite the score's version field.

The three separate 0.3.0-draft performance scenario files contain no `notation_symbols` references. They are not evidence of registry coverage for the unified score contract.

## 5. Renderer findings

The Layer-1 PDF renderer:
- loads `symbols.json` and resolves glyphs by exact registry ID;
- emits structural IDs such as `group_open`, `group_close`, `page_open`, `page_close`, `line_open`, `line_close`, `character_open`, `character_close`, `stroke_event` and `cadence`;
- contains legacy token-to-ID mappings:
  - `RHYTHM.ACCENT` → `accent`
  - `RHYTHM.CONTINUE` → `continuity`
  - `RHYTHM.PAUSE` → `short_pause`
  - `RHYTHM.SUSTAIN` → `sustain`
  - `COMPOSITION.FLOW` → `visual_flow`
  - `COMPOSITION.SECTION` → `section_boundary`
- currently treats these as unqualified IDs and has no canonical domain ownership validation.

The schema's current symbol pattern `^[a-z][a-z0-9_]*$` rejects dotted canonical IDs. Schema, registry and renderer must therefore be migrated together, with explicit aliases for existing IDs and a tested compatibility period.

## 6. Initial ownership review — provisional, not approved

The following is a first-pass semantic grouping to guide expert review, not an automatic migration map:

- **Likely work domain:** `components`, `left_right`, `top_bottom`, `single_component`, `semi_surrounding`, `center_axis`, `balance`, `proportion`, `white_space`, `density`, `alignment`, `contrast`, `cluster`, `spread`, `compress`, `visual_flow`, `variation`, `echo`.
- **Likely rhythm domain:** `accent`, `beat`, `short_pause`, `long_pause`, `accelerate`, `decelerate`, `sustain`, `cadence`, `suspension`, `release`, `tempo_mark`, `beat_count`.
- **Likely performance domain:** `lift`, `press`, `transition`, `focus`, `brush_turn`, `brush_gesture`, `ink_wet`, `ink_dry`, `ink_flying_white`, `expression_peak`.
- **Needs explicit ownership decision:** `continuity`, `section_boundary`, `line_boundary`, `group_open`, `group_close`, `page_open`, `page_close`, `line_open`, `line_close`, `character_open`, `character_close`, `stroke_event`, `unspecified`, `unknown`, `unverified`, `dynamic_p`, `dynamic_mp`, `dynamic_mf`, `dynamic_f).

Some of these may prove to be structural delimiters, epistemic/status markers or shared generic constructs rather than symbols owned by one of the three domains. The final design should decide whether such constructs belong to a domain, become typed metadata/status values outside the symbol registry, or use a separate explicitly governed shared namespace. Do not create a fourth domain namespace without a deliberate architecture decision.

## 7. Required follow-up before registry edits

1. Review every one of the 59 entries and assign exactly one semantic owner, or explicitly classify it as non-symbol metadata/shared infrastructure and move it out of the domain symbol registry if appropriate.
2. Decide the treatment of structural delimiters, status markers and cross-domain concepts.
3. Define canonical ID grammar, e.g. `^cwsr\.(work|rhythm|performance)\.[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*$`, subject to final naming review.
4. Add explicit `domain` to each registry entry and validate that its ID prefix matches that field.
5. Create a complete legacy-ID → canonical-ID alias map; aliases must be unique and must not shadow canonical IDs.
6. Resolve the two unregistered Li Bai score references and the registry-version mismatch.
7. Update the score schema, registry resolver, renderer, fixtures and tests as one coordinated migration.
8. Add tests for global uniqueness, domain ownership, alias resolution, unknown IDs, invalid prefix/domain pairs, and legacy score rendering.
9. Only after the above is approved should score instances be rewritten to canonical IDs.

## 8. Scope and status

This audit is an inventory and preliminary classification only. No symbol ID, registry entry, schema, score instance, renderer, PDF, test or workflow was modified. No test pass is claimed. All work remains on `research/three-layer-agi`; `master` remains untouched.

 
## 9. Decision update — direct replacement, no aliases or compatibility resolver

**2026-12-22 authoritative update:** The earlier recommendations in this inventory to create aliases, resolve old IDs during a compatibility period, or preserve old score formats at runtime are superseded. The project decision is direct migration to canonical domain-qualified IDs with **no backward compatibility**. Do not add legacy IDs to taxonomy `aliases`, do not implement an old-ID resolver, and do not require post-migration consumers to accept old IDs.

The temporary worksheet is `../migration/legacy_id_mapping_v0.1.json`; it is not a runtime registry and will be removed after verified migration. The new normative architecture is Section 12 of `CWSR_LAYER2_THREE_DOMAIN_TAXONOMY_AND_SYMBOL_ARCHITECTURE.md`.

The current count and score snapshot remain unchanged. No production IDs or score occurrences have been rewritten in this update.
