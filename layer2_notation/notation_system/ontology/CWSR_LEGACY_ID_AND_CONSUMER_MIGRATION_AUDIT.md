Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR Legacy-ID and Consumer/Path Migration Audit

**Date:** 2026-12-22  
**Branch:** `research/three-layer-agi`  
**Status:** Repository consumer inventory and temporary migration worksheet created; semantic approval and production migration pending  
**Scope:** Existing CWSR taxonomy/symbol definitions, score IDs, score schemas, authoring/rendering code, validators, fixtures, manifests and documentation

## 1. Executive result

The current design cannot be migrated by changing `symbols.json` alone. The old registry is consumed by Layer-1 score authoring and the PDF renderer; its IDs are constrained by the score schema; the notation manifest duplicates symbol definitions and pins a registry path/version; score fixtures and older Shu Dao score formats have different data shapes.

The target decision is now:
- one CWSR notation system with WORK, RHYTHM and PERFORMANCE domain taxonomies;
- each taxonomy concept contains its optional `symbol` definition;
- no separate canonical symbol registry;
- direct replacement of old IDs, with **no backward compatibility**, no legacy aliases and no runtime old-ID resolver;
- one temporary mapping worksheet, not loaded by runtime code, removed after verified migration.

The normative architecture update is in `CWSR_LAYER2_THREE_DOMAIN_TAXONOMY_AND_SYMBOL_ARCHITECTURE.md`, Section 12.

## 2. Repository scan scope

Inspected the recursive Git tree for `research/three-layer-agi` and reviewed 136 relevant text/source/data/documentation candidates under Layer 1 authoring, Layer 2 notation system and notation instances, Layer 3 implementation, tests and tools. Also directly inspected the active Li Bai machine score, historical score fixtures, Shu Dao score examples, the symbol registry, notation manifest, score schema, renderer and the existing symbol-ID classification documents.

The scan distinguishes actual ID/registry/path dependencies from incidental word matches in prose or domain knowledge. A textual occurrence of a word such as `press` or `balance` is not automatically a symbol-ID reference; its field semantics must be reviewed before migration.

## 3. Legacy registry and score-reference snapshot

### 3.1 Registry

- Source: `layer2_notation/notation_system/taxonomy/symbols.json`
- Registry version: `0.4.0`
- Entries: **59**
- IDs are unqualified and use a mixed `category` field rather than a required single-domain owner.
- The registry is referenced as the canonical symbol source by the current notation manifest and runtime consumers.

### 3.2 Li Bai score occurrences

The active score `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_machine_score_v0.8.0.json` contains **580** `notation_symbols[]` occurrences across **20** distinct IDs:

| Legacy ID | Occurrences |
|---|---:|
| `stroke_event` | 195 |
| `unverified` | 111 |
| `sequence_cross_checked` | 84 |
| `stroke_subtype_pending` | 84 |
| `sustain` | 12 |
| `dynamic_p` | 12 |
| `components` | 8 |
| `accent` | 8 |
| `dynamic_mp` | 6 |
| `dynamic_mf` | 6 |
| `left_right` | 5 |
| `continuity` | 5 |
| `top_bottom` | 7 |
| `visual_flow` | 4 |
| `cadence` | 3 |
| `short_pause` | 8 |
| `single_component` | 4 |
| `semi_surrounding` | 1 |
| `section_boundary` | 1 |
| `unspecified` | 16 |

The two score-only IDs `sequence_cross_checked` and `stroke_subtype_pending` are not present in the 59-entry registry; each occurs 84 times. Their meanings must be moved to properly typed validation/classification fields if confirmed by exact occurrence review. They must not be silently discarded or registered as symbols by guesswork.

Other inspected score snapshots:
- Li Bai v0.5 fixture: 412 occurrences, 18 distinct IDs; it does not contain the two score-only IDs.
- Li Bai v0.8.0 candidate fixture: 580 occurrences, 20 distinct IDs, matching the active v0.8.0 score snapshot.
- 隶书 practice fixture: 75 occurrences across 12 IDs.
- Legacy Shu Dao JSON examples use a different `descriptive / paragraph / Art/Whole / lines` shape and do not contain `notation_symbols[]`; their legacy fields and renderer path still require review.

### 3.3 Version mismatch

The active Li Bai score declares `notation.symbol_registry_version: 0.3.3`, while the inspected standalone registry is version `0.4.0`. The notation manifest also declares a `0.3.3` symbol registry path/version. Do not silently rewrite the version pin. During migration, establish the source snapshot/provenance and issue a new score/notation version as part of the coordinated conversion.

## 4. Direct production consumers and required changes

| Consumer | Current dependency | Required migration |
|---|---|---|
| `layer1_intelligence/notation_authoring/score_symbol.py` | `DEFAULT_SYMBOLS` points to `taxonomy/symbols.json`; score builder reads `registry["symbols"]` and emits a copied symbol legend. | Load the three domain taxonomy files; retrieve optional embedded `symbol` metadata from concept records; emit canonical concept IDs. Do not create a second copied registry. |
| `layer1_intelligence/notation_authoring/rendering/pdf/cwsr_score_renderer.py` | `SYMBOL_REGISTRY` points to `symbols.json`; glyph resolution loads the standalone list. It also has `LEGACY_SYMBOL_IDS` text-token conversion and synthesizes structural/status symbol IDs for event kinds. | Resolve embedded symbol metadata by canonical concept ID. Remove legacy token conversion. Render page/line/character/group structure from typed hierarchy; render epistemic/verification state from typed fields, not symbol IDs. |
| `layer2_notation/notation_system/schemas/cwsr-score.schema.json` | `$defs.symbolIds` uses `^[a-z][a-z0-9_]*$`, which rejects dotted domain-qualified IDs. Multiple score locations reference this definition. | Define dotted canonical-ID syntax and validate concept references, domain ownership and optional symbol use. Replace old status/container IDs with typed schema fields. |
| `layer2_notation/notation_system/notation.json` | Contains a duplicated `visual_symbols` array described as a legacy compatibility copy; declares `taxonomy_registry.path` and `symbol_registry.path`; rules require glyphs to resolve through `taxonomy/symbols.json`. | Remove duplicated symbol definitions and the standalone registry path. Point the manifest to the three domain taxonomy files and describe embedded optional symbols. Update score rules to refer to concept IDs. |
| `layer2_notation/notation_system/legends/cwsr_calligraphy_symbol_legend_v0.5.json` and `grammars/cwsr_calligraphy_score_grammar_v0.5.json` | Independent legend/grammar documents contain symbol inventories and syntax conventions. | Review as presentation/grammar specifications; they must not become a competing canonical semantic registry. |
| `layer2_notation/notation_system/taxonomy/README.md` and `layer2_notation/README.md` | Describe the old separate taxonomy/symbol arrangement. | README updated to point to concept-owned optional symbols and the no-compatibility policy; production inventory remains marked legacy until migration. |
| Validators and tests | Domain taxonomy validators, score schema tests, renderer tests and fixtures refer to current structures and/or old IDs. | Update together; add tests for dotted ID syntax, one-owner rule, concept/symbol links, typed metadata, occurrence preservation and no old-ID acceptance. |

### 4.1 Additional semantic consumers

Layer-1 knowledge records, script profiles, Layer-3 gesture/performance/physics modules, RSL documentation and historical Shu Dao examples contain terms that overlap with old symbol labels (for example `press`, `lift`, `transition`, `balance`, `variation`, `components`). Many are domain vocabulary or descriptive data rather than references to the registry. They must be reviewed field-by-field; do not apply global text replacement.

## 5. Documentation and test surface

The following documents/fixtures are part of the migration surface and must be reconciled with the normative Section 12 policy:

- `layer2_notation/notation_system/ontology/CWSR_SYMBOL_ID_DOMAIN_INVENTORY.md`
- `layer2_notation/notation_system/ontology/CWSR_SYMBOL_SEMANTIC_CLASSIFICATION_REVIEW.md`
- `layer2_notation/notation_system/ontology/CWSR_THREE_DOMAIN_TAXONOMY_BASELINE_AUDIT.md`
- `layer2_notation/notation_system/ontology/CWSR_SCHEMA_DESIGN_REVIEW.md`
- `layer2_notation/notation_system/ontology/CWSR_UNIFIED_SCORE_SCHEMA_MIGRATION_MAP.md`
- `layer2_notation/notation_system/ontology/CWSR_EVENT_IDENTITY_AND_SYMBOL_REFERENCE_SPEC.md`
- `layer1_intelligence/notation_authoring/rendering/pdf/HUMAN_SCORE_LAYOUT_SPEC.md`
- `layer2_notation/notation_instance/performance_scenarios/README.md`
- `tests/test_cwsr_score_renderer.py`, `tests/test_character_notation_record.py`, `tests/test_kaishu_taxonomy_validation.py`, performance and interpretation tests, and all three score fixtures.

## 6. Provisional ID disposition

The existing semantic review provides 41 proposed canonical mappings, 12 structural/event/status items to move out of the symbol registry, and six concepts requiring semantic refinement. This audit also applies the established WORK/PERFORMANCE distinction to the three ink labels:

- `ink_wet`, `ink_dry`, `ink_flying_white` are provisionally mapped to WORK-side *visible appearance* concepts, not PERFORMANCE material-handling actions. If a score intends actual ink/material state or handling, it needs a distinct PERFORMANCE concept with evidence.
- The six ambiguous concepts remain unmapped: `continuity`, `sustain`, `transition`, `echo`, `variation`, `release`.
- The 12 move-out items are hierarchy/container, event-kind or typed epistemic/verification metadata, not domain-owned symbols.

The candidate canonical IDs are not approved production IDs. The worksheet labels them `proposed`; human/domain review is still required.

## 7. Temporary mapping worksheet

Created:

`layer2_notation/notation_system/migration/legacy_id_mapping_v0.1.json`

It contains **61 entries**: all 59 registry IDs plus the two unregistered score IDs. It records candidate IDs, candidate domains, proposed move-out representations, review status, rationale and Li Bai v0.8.0 occurrence counts.

The worksheet:
- is a temporary migration artifact only;
- must not be loaded by runtime code;
- is not an alias table or compatibility resolver;
- contains no claim that candidate IDs have already been accepted;
- is removed in a separate cleanup commit after all data and consumers have migrated and passed validation.

## 8. Migration sequence

1. Review/approve the 41 proposed mappings, six semantic refinements, three ink appearance mappings and two score-only IDs.
2. Define `work_taxonomy.json`, `rhythm_taxonomy.json`, `performance_taxonomy.json` with optional embedded `symbol` objects.
3. Implement the revised score schema and typed event/status fields.
4. Update authoring, renderer, manifest, grammar/legend, validators, Layer-3 consumers and documentation.
5. Migrate the active score and every fixture/instance directly to canonical IDs or typed non-symbol fields; preserve all occurrences, order, parameters and provenance.
6. Remove old-ID conversion and all old registry path dependencies. Verify that old IDs are rejected after migration.
7. Run all relevant tests and compare rendered outputs; inspect score counts and semantic equivalence.
8. Delete `symbols.json` and the temporary mapping worksheet only after successful verification. Preserve the pre-migration commit in Git history; do not build runtime backward compatibility.

## 9. Work not performed

- No production ID has been changed.
- No score occurrence has been rewritten or removed.
- No production taxonomy or schema has been replaced.
- No authoring code, renderer, validator or test has been modified.
- No compatibility resolver has been added.
- The temporary worksheet is a proposal/audit input, not a completed mapping approval.
- All changes are on `research/three-layer-agi`; `master` remains untouched.


### 3.4 Duplicate legacy stroke-event field discovered

A deeper occurrence-context inspection found that the two score-only IDs are repeated across a deprecated duplicate field:

- `systems[].characters[].stroke_events[]`: **42** stroke records.
- `systems[].characters[].stroke_plan.stroke_events[]`: **153** canonical stroke records.
- All 42 `stroke_id` values in the deprecated field also occur in the canonical `stroke_plan.stroke_events[]` field, with identical `notation_symbols[]` arrays; no mismatched duplicate records were found.
- Each duplicate record contains `stroke_event`, `sequence_cross_checked` and `stroke_subtype_pending`.

Therefore the 84 raw occurrences of each score-only ID consist of 42 canonical occurrences plus 42 duplicate legacy-field occurrences. Likewise, the 195 raw `stroke_event` occurrences consist of 153 canonical events plus 42 duplicates.

The current schema already describes `stroke_events` as a deprecated compatibility field and identifies `stroke_plan.stroke_events` as canonical. Under the user's no-backward-compatibility decision, remove the deprecated `stroke_events[]` field during migration; retain the canonical 153 stroke records. The 580 raw `notation_symbols[]` occurrences include 126 duplicated symbol occurrences in those 42 legacy records. Removing the duplicate records leaves **454** canonical/other notation-symbol occurrences before replacing event-kind and status symbols with typed fields.

The combined string `verification_status: "sequence_cross_checked_stroke_subtype_pending"` appears on these records. The temporary map now proposes separate typed fields—candidate `sequence_verification_status: "cross_checked"` and `stroke_subtype_status: "pending"`—but both remain unresolved until their intended semantics are confirmed. This is not approval to apply those field names mechanically.

 
## 10. Draft target taxonomy/schema implementation (2026-12-22)

Created the initial forward-only target artifacts:

| Artifact | Purpose | Current contents |
|---|---|---|
| `taxonomy/work_taxonomy.json` | WORK domain concepts | 77 concepts |
| `taxonomy/rhythm_taxonomy.json` | RHYTHM domain concepts | 32 concepts |
| `taxonomy/performance_taxonomy.json` | PERFORMANCE domain concepts | 29 concepts |
| `schemas/cwsr-domain-taxonomy.schema.json` | Shared concept-record schema | Domain-qualified IDs, optional embedded symbols, no aliases/resolver |
| `schemas/cwsr-score-v1.0.0.schema.json` | Forward-only score schema | Dotted concept IDs, taxonomy version pins, typed stroke verification, rejects duplicate legacy stroke field |
| `notation-v1.0.0.json` | Forward-only notation manifest | Domain taxonomy paths and embedded-symbol model; no duplicated symbol list or standalone registry |

The 41 candidate mappings marked `proposed` in the temporary worksheet now have corresponding concept records with embedded optional symbols. Another 97 concepts were seeded from existing v0.3.0 taxonomy feature/relationship vocabularies. All remain `PROPOSED`; the records are not treated as expert-approved semantics.

Added `tests/test_cwsr_domain_taxonomies.py` with standard-library structural checks for unique domain-qualified IDs, optional embedded symbols, no aliases/runtime resolution, dotted score IDs, and rejection of the duplicate stroke field.

The target files are intentionally versioned separately from the current production manifest/schema. The legacy score, old taxonomy/registry, original schema, `notation.json`, authoring code, PDF renderer, validators and fixtures have not yet been migrated. This phase does not claim that old IDs have been replaced in any production score.

 
## 11. Contextual review of ambiguous IDs in Li Bai v0.8.0

Inspected every Li Bai v0.8.0 occurrence of the six IDs previously marked for semantic refinement. Only `continuity` and `sustain` occur in this score.

- `sustain`: all 12 occurrences are in `systems[].characters[].symbolic_character.rhythm_token` with value `RHYTHM.SUSTAIN`. A score-context-specific proposal `cwsr.rhythm.sustain` was added to the RHYTHM taxonomy with a definition that explicitly does not imply a physical brush hold. The temporary mapping status is now `proposed`.
- `continuity`: four of five occurrences are at line/system level and corroborated by `symbolic_line.rhythm = RHYTHM.CONTINUE`. A context-specific proposal `cwsr.rhythm.continuity` was added to the RHYTHM taxonomy for those four occurrences. The fifth occurrence is at `art_whole.notation_symbols`; its associated whole-work PERFORMANCE model does not disambiguate gesture continuity from visual/work continuity. The legacy ID remains `needs_semantic_review` and the fifth occurrence is unresolved.
- `transition`, `echo`, `variation` and `release` have zero occurrences in the active Li Bai v0.8.0 score. Their legacy definitions remain semantically overloaded across domains; no new canonical concepts were forced.

Updated RHYTHM taxonomy count: 34 concepts, 12 symbol-bearing. Updated three-domain total: 140 concepts, 43 symbol-bearing. All are still `PROPOSED`; no production score was rewritten.

 
## 12. Context review of `unverified` and `unspecified`

A further field-level inspection of the 111 Li Bai `unverified` markers found that all 111 are on distinct canonical stroke records with:
- `verification_status = "primary_feature_transcribed"`;
- `source_reference.source_id = "moe_gf0023_2020"`;
- `stroke_variant = null`.

Thus the old `unverified` marker must not overwrite the record-level `verification_status`. It appears to describe an additional unverified aspect (potentially exemplar-specific calligraphic realization), but that aspect still requires domain confirmation. The temporary worksheet now marks `unverified` as `needs_semantic_review` and records the exact context. The v1.0.0 schema now permits `primary_feature_transcribed` as a record-level status and provides an optional typed `exemplar_realization_status` field; this is a schema capability, not an assertion that every one of the 111 records has that exact unresolved aspect.

All 16 Li Bai `unspecified` markers occur on `gap_after` records where rhythm, performance, spacing and gap status are already explicitly typed as `unspecified`. The old symbol is redundant in those contexts and should be removed during migration while retaining all typed status values.

Updated temporary mapping status tally: 42 proposed, 11 move-out candidates, 6 needing semantic review, 2 unresolved.
