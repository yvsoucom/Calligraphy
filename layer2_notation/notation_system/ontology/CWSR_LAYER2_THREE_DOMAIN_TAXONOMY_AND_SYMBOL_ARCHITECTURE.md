Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR Layer-2 Three-Domain Taxonomy and Symbol Architecture

**Date:** 2026-12-22  
**Branch:** `research/three-layer-agi`  
**Status:** Target architecture and migration plan; not yet a production migration  
**Scope:** Layer-2 reusable CWSR notation-system taxonomy and symbol definitions

## 1. Decision: one CWSR system, three domain modules

CWSR remains **one notation system** with three coordinated domain modules:

1. **WORK** — the written work and its observable/compositional organization.
2. **RHYTHM** — temporal organization, duration, pace, pause, grouping and cadence.
3. **PERFORMANCE** — the embodied artistic event, brush/body actions, tools/materials, phases and expression.

These are not three unrelated notation systems and are not the five calligraphy scripts. They are three semantic domains within CWSR. Each domain has its own taxonomy and symbol vocabulary, while sharing common identity, evidence, versioning and relation rules.

The five calligraphy scripts—楷书、行书、草书、隶书、篆书—are **WORK script profiles**, not peer domains. A script profile may also point to PERFORMANCE conventions or RHYTHM observations, but those remain separately typed concepts.

## 2. Layer-2 audit baseline

The existing `layer2_notation/notation_system/taxonomy/` directory currently mixes:

- `taxonomy.json`: one provisional taxonomy v0.3.0 containing five scripts, five composition levels, three dimensions, stroke/character/line/page/whole-work vocabularies, and rhythm/performance vocabularies;
- `symbols.json`: one provisional symbol registry v0.4.0 with 59 entries, unqualified IDs and mixed `category` values;
- five qualitative script profiles under `scripts/`;
- script-specific stroke-realization, component and exemplar-character candidate catalogues;
- `sources.json` and documentation.

The existing taxonomy uses five composition scales—stroke, character, line, page and whole work—and describes structure, rhythm and performance at those scales. The target model should preserve this useful multi-scale dimension. It should not flatten the five scales into the three domains or mistake the five scripts for the three domains.

The previous baseline audit also found:
- 18 first-pass WORK candidates, 10 RHYTHM candidates, 13 PERFORMANCE candidates, 12 move-out candidates and six ambiguous concepts among the 59 symbols; these are provisional review dispositions, not approved final assignments;
- two score-referenced IDs absent from the 59-entry registry (`sequence_cross_checked` and `stroke_subtype_pending`), with 84 occurrences each in the Li Bai score;
- stale version pins across registry, notation manifest and README;
- renderer, schema, SVG, test-fixture and legacy Shu Dao consumers that require coordinated review.

No file should be moved or ID rewritten until consumer mappings are complete.

## 3. Taxonomy and symbols must be separate but linked

Do not combine taxonomy family definitions and glyph-bearing symbol definitions into one undifferentiated list.

### Taxonomy records answer

- What domain, family, category and concept is this?
- What does the concept mean, and what is its scope?
- What are its parent/child and related-concept relationships?
- Which scripts, composition levels, contexts and evidence types apply?
- Is the concept accepted, provisional, ambiguous, deprecated or out of scope?

### Symbol records answer

- Which stable notation token represents a concept?
- What is its canonical globally unique ID?
- What are its display label/glyph and score syntax?
- What data type, parameters, constraints and scope does it permit?
- Which taxonomy concept does it encode?
- What version and compatibility aliases apply?

Not every taxonomy concept needs a dedicated glyph. Some concepts are expressed through typed values, metadata, relations or structured records. Conversely, a glyph must never be treated as its semantic definition. A score occurrence is a use of a symbol and belongs to the Layer-2 notation instance, not the reusable registry.

## 4. Proposed Layer-2 directory structure

Target structure (illustrative; directory creation and file moves follow the migration gates below):

```text
layer2_notation/notation_system/
├── notation.json
├── taxonomy/
│   ├── README.md
│   ├── shared/
│   │   ├── concepts/
│   │   ├── classification_rules/
│   │   ├── evidence_policy/
│   │   └── source_catalogue.json
│   ├── domains/
│   │   ├── work/
│   │   │   ├── taxonomy.json
│   │   │   ├── families/
│   │   │   │   ├── stroke_forms/
│   │   │   │   ├── components/
│   │   │   │   ├── character_structure/
│   │   │   │   ├── line_composition/
│   │   │   │   ├── page_composition/
│   │   │   │   ├── whole_work/
│   │   │   │   └── visible_ink_features/
│   │   │   ├── script_profiles/
│   │   │   │   ├── kaishu.json
│   │   │   │   ├── xingshu.json
│   │   │   │   ├── caoshu.json
│   │   │   │   ├── lishu.json
│   │   │   │   └── zhuanshu.json
│   │   │   └── exemplars/
│   │   ├── rhythm/
│   │   │   ├── taxonomy.json
│   │   │   └── families/
│   │   │       ├── temporal_events/
│   │   │       ├── duration_and_interval/
│   │   │       ├── pace_and_tempo/
│   │   │       ├── accentuation/
│   │   │       ├── pause_and_suspension/
│   │   │       ├── grouping_and_continuity/
│   │   │       └── cadence_and_release/
│   │   └── performance/
│   │       ├── taxonomy.json
│   │       └── families/
│   │           ├── session_and_phase/
│   │           ├── body_and_gesture/
│   │           ├── brush_actions/
│   │           ├── brush_orientation_and_pressure/
│   │           ├── tools_and_materials/
│   │           ├── ink_handling/
│   │           ├── expression/
│   │           └── presentation_and_context/
│   └── cross_domain/
│       └── relations.json
├── symbols/
│   ├── README.md
│   ├── registry.json
│   ├── domains/
│   │   ├── work/symbols.json
│   │   ├── rhythm/symbols.json
│   │   └── performance/symbols.json
│   ├── relations/
│   │   └── cross_domain_symbol_links.json
│   └── compatibility/
│       ├── legacy_aliases.json
│       └── migration_dispositions.json
└── ontology/
    └── (research, design and audit documents)
```

The global `symbols/registry.json` is an index of domain registries, not a second copy of all definitions. Each domain registry owns its symbol records. Cross-domain relation files link IDs; they do not duplicate definitions. If repository conventions favor one physical global file, it may instead be a single registry partitioned by a required `domain` field, but domain ownership and validation remain mandatory.

## 5. Standard hierarchy: domain → family → category → concept

Use the following conceptual levels:

1. **Domain:** WORK, RHYTHM or PERFORMANCE.
2. **Family:** a broad semantic branch within the domain.
3. **Category:** a more specific class within a family.
4. **Concept:** the atomic meaning being classified.
5. **Symbol (optional):** a reusable notation token that encodes a concept.
6. **Occurrence:** a use of the symbol/concept in one score instance.

A taxonomy concept may have no symbol if it is represented by a value or structured record. Do not create a glyph for every category simply to make the registry look complete.

### WORK family examples

| Family | Candidate categories/concepts |
|---|---|
| Stroke forms | basic stroke families; compound forms; script-specific realizations; stroke endings and connections |
| Components | components; radicals/indexing components; semantic/phonetic components; scriptal variants |
| Character structure | single/compound; left-right; top-bottom; enclosure; proportion; balance; white space |
| Line composition | character sequence; line axis; spacing; connection; visual flow |
| Page composition | columns; margins; density; blank-space network; signature/seal placement |
| Whole work | format; textual architecture; sections; inscriptions; macro-composition |
| Visible ink features | visible concentration, dilution, moisture, dryness, texture and dry-brush traces |

### RHYTHM family examples

| Family | Candidate categories/concepts |
|---|---|
| Temporal events | onset, boundary, beat/marker, event ordering |
| Duration and interval | duration, gap, interval, overlap |
| Pace and tempo | steady pace, acceleration, deceleration, tempo change |
| Accentuation | emphasis, accent distribution, intensity pattern |
| Pause and suspension | brief/extended pause, suspension, rest |
| Grouping and continuity | grouping, repetition, continuity/discontinuity, temporal pattern |
| Cadence and release | cadence, phrase ending, temporal release |

### PERFORMANCE family examples

| Family | Candidate categories/concepts |
|---|---|
| Session and phase | session lifecycle, preparation, writing phase, review, closure |
| Body and gesture | posture, arm/hand/body movement, gesture |
| Brush actions | contact, lift, entry, return, exit, turning, connecting |
| Brush orientation and pressure | 中锋、侧锋; 提按; pressure intention or measured pressure |
| Tools and materials | acquire/handle/set down tools; prepare/apply/replenish materials |
| Ink handling | ink loading, water/material preparation, brush replenishment |
| Expression | expressive intention/quality, restraint, vigor, tension |
| Presentation and context | audience interaction, demonstration, display, cultural context where attributed |

These family names are an initial organizing proposal, not a claim that the vocabularies are exhaustive or all terms are already approved.

## 6. Multi-scale scope is orthogonal to domain

Retain the five composition levels as a shared scope axis:

- stroke;
- character;
- line;
- page;
- whole work.

A domain concept can apply at one or more levels. For example, a pause may occur between strokes, characters, lines or larger sections; a WORK concept such as white-space distribution may apply at character, line or page scale. Domain answers **what kind of meaning**; composition level answers **at what scale**.

Avoid encoding the five levels as families under each domain. Store them as a controlled scope vocabulary referenced by concepts and symbols.

## 7. Cross-domain links: one definition, multiple facets

Every symbol definition has exactly one owning domain. When a concept has both a physical-process facet and an observable-result facet, define distinct domain concepts and link them.

Examples:
- PERFORMANCE `brush.entry.concealed` may produce or correlate with WORK `stroke.start.concealed_appearance`.
- PERFORMANCE `brush.pressure.modulate` may produce or correlate with WORK `stroke.width_variation`.
- PERFORMANCE `brush.turn` may produce or correlate with WORK `stroke.corner_or_curve_feature`.
- RHYTHM `pause` can be related to a PERFORMANCE pause event, but a score's notated rest, an intended pause and an observed pause remain distinct typed records.

Use explicit relation types such as `may_produce_visible_result`, `observable_as`, `realizes`, `constrains`, `correlates_with` and `is_evidence_for`. Relations must carry evidence status and must not imply that a visible trace uniquely proves a physical action.

For brush terms:
- PERFORMANCE owns the action/method meanings of 藏锋、露锋、中锋、侧锋、回锋、出锋、提按、转锋.
- WORK owns separately defined visible stroke-start, contour, width, terminal or turning features where supported by a witness.
- Do not duplicate one overloaded definition or infer the action solely from a rubbing or finished image.

Visible ink appearance belongs to WORK; physical ink loading/material handling belongs to PERFORMANCE.

## 8. Canonical ID and symbol record conventions

Canonical IDs should be globally unique and domain-qualified, for example:

- `cwsr.work.stroke.form.heng`
- `cwsr.work.character.structure.left_right`
- `cwsr.rhythm.pause.short`
- `cwsr.performance.brush.action.press`

These are illustrative only; do not register them until concepts, families and legacy mappings are reviewed. A symbol record should include at minimum:

- `id`, `domain`, `concept_id`, `family_id`, `category_id`;
- preferred label, multilingual labels and definition;
- glyph/display form and score syntax (if a symbol is needed);
- allowed scope/composition levels;
- parameters, value types, units and constraints (if applicable);
- status, version, evidence/source references;
- aliases and migration disposition.

A concept record should not require a glyph. Event types, entity types, structural containers, occurrence IDs, verification states and epistemic states should not be forced into the symbol registry merely because they appear in score data.

## 9. Existing files: proposed disposition

| Existing path/file | Target treatment |
|---|---|
| `taxonomy/taxonomy.json` | Preserve as legacy v0.3.0 baseline; decompose its content into shared scope, WORK, RHYTHM and PERFORMANCE taxonomies only after field-by-field mapping. |
| `taxonomy/symbols.json` | Preserve v0.4.0 as legacy compatibility baseline; classify all 59 entries and create three domain registries only after consumer mapping. |
| `taxonomy/scripts/*.json` | Move/port to `taxonomy/domains/work/script_profiles/` after validator and path consumer updates. |
| Kaishu 32 stroke forms | WORK stroke-form candidates; retain the 8 brush-vocabulary terms and pressure concepts in PERFORMANCE; preserve ink appearance/process split. |
| Five script component/stroke/exemplar files | Place under WORK families/script profiles/exemplars with their current provisional statuses and source provenance. |
| `taxonomy/sources.json` | Consolidate into shared source catalogue after checking references and schema compatibility. |
| `ontology/*.md` | Keep as design/audit documentation; do not move conceptual analysis into runtime JSON by copy/paste. |
| `taxonomy/README.md` | Become an index explaining the new taxonomy tree and linking to the symbol architecture. |

Do not delete or overwrite v1.0/v1.1 catalogues. Preserve historical versions and candidate status. The 32 Kaishu named stroke forms are not the same inventory level as the eight pedagogical 永字八法 categories.

## 10. Migration gates — no blind file moves

Before any production path move or ID migration:

1. Inventory every repository consumer of `taxonomy.json`, `symbols.json`, `sources.json`, script profiles and each script catalogue: Python imports, path literals, JSON schema references, validators, tests, renderers, examples, documentation, GitHub workflows and score instances.
2. Produce an old-path → new-path map and old-ID → canonical-ID/alias/disposition map.
3. Confirm score occurrences, especially all 580 `notation_symbols[]` entries in the Li Bai machine score and the 168 occurrences of the two currently unregistered IDs.
4. Design a compatibility period: old imports/paths continue to resolve through adapters or compatibility manifests until all consumers migrate.
5. Implement schemas and validators for domain ownership, family/category references, unique IDs, symbol-to-concept links, cross-domain relations and allowed scopes.
6. Update renderers, authoring tools, schemas, examples and tests as a coordinated change.
7. Validate old scores without loss, run all taxonomy/script/score/rendering tests, and compare rendered outputs.
8. Only then deprecate old root files. Retain a documented migration map and historical release snapshots.

A failed migration must leave the existing baseline and score data intact.

## 11. Current implementation status

This document defines the target architecture. It does not itself move files, create a new production registry, change IDs, alter score pins, update runtime imports or change renderer behavior. Existing v0.3.0 taxonomy and v0.4.0 symbol registry remain the current working baseline.

All implementation is restricted to `research/three-layer-agi`; `master` remains untouched.


---

## 12. Normative decision update — concept and optional symbol are co-located

**Decision date:** 2026-12-22  
**Status:** Approved project direction; production migration pending  
**Precedence:** This section supersedes conflicting statements in Sections 3, 4, 8, 9 and 10 above.

### 12.1 One taxonomy record owns the concept and its optional symbol

The canonical organization is **one concept record with an optional embedded `symbol` field**. Do not maintain a parallel symbol registry or separate domain symbol registries as a second source of truth.

The target Layer-2 layout is:

```text
layer2_notation/notation_system/
├── taxonomy/
│   ├── README.md
│   ├── work_taxonomy.json
│   ├── rhythm_taxonomy.json
│   └── performance_taxonomy.json
├── schemas/
├── grammars/
├── legends/                 # presentation/reading guidance, not a competing registry
├── ontology/                # design, audit and research documents
└── migration/               # temporary migration work artifacts only
```

Each concept record contains its semantic identity and, only when useful, an optional symbol definition:

- canonical `id`, domain, family/category, names and definition;
- scope, constraints, evidence, provenance and review status;
- relations to other concepts;
- optional `symbol` object with glyph/display form, rendering hints and notation-specific parameters.

A concept without a glyph omits `symbol`. Multiple valid forms may use a structured `symbols[]` or variants field within the same concept record. A glyph is not the concept's meaning. Score occurrences remain in notation instances and refer to canonical concept IDs; they do not copy reusable symbol definitions.

### 12.2 No backward compatibility for legacy IDs

Legacy IDs are to be **replaced directly** with canonical IDs or with their proper typed non-symbol representation. The delivered post-migration format will not accept old IDs.

Do not add:
- `aliases` containing old IDs to taxonomy records;
- a runtime old-ID resolver;
- a permanent compatibility registry;
- a requirement to read or render pre-migration score formats.

The old registry and affected scores remain unchanged while the migration is being prepared. Once the coordinated migration is verified, remove the old standalone `symbols.json` and obsolete duplicated registry data. Git history is the historical record; it is not a runtime compatibility mechanism.

### 12.3 Temporary mapping file

Before production changes, create a temporary, version-controlled mapping artifact under:

`layer2_notation/notation_system/migration/legacy_id_mapping_v0.1.json`

It records every legacy registry ID and every score-only unregistered ID, its proposed canonical ID or typed destination, disposition, evidence, rationale and affected score occurrences. It is a migration worksheet only: no production code may load it to resolve IDs.

Keep it through review, implementation and verification. Remove it in a separate cleanup commit only after every affected score, schema, authoring tool, renderer, validator, test, example, manifest and document has been migrated and the checks pass. Its prior contents remain available in Git history.

### 12.4 Mapping statuses and semantic safeguards

The temporary map distinguishes:
- `proposed`: candidate canonical ID requiring review/approval;
- `needs_semantic_review`: meaning or domain ownership is not sufficiently narrow;
- `move_out_candidate`: represent as hierarchy, event type or typed status rather than a symbol;
- `unresolved`: evidence is insufficient to decide.

A proposed ID is not a production ID until the concept definition and ownership are approved. Do not force ambiguous concepts into one domain. Split genuinely different meanings into separately defined concepts before assigning IDs.

The visible-appearance/process distinction applies to ink:
- observable ink appearance in a completed work belongs to WORK;
- physical ink preparation, loading, replenishment and handling belong to PERFORMANCE.
A legacy label such as wet/dry/flying-white must be interpreted from its score field and evidence; do not infer a physical process from a visible trace.

### 12.5 Coordinated migration gates

1. Freeze the temporary mapping worksheet for all 59 registry IDs plus unregistered score IDs.
2. Review proposed mappings, especially the six previously ambiguous concepts and the ink-appearance entries.
3. Define the three domain taxonomy JSON structures with optional embedded `symbol` objects.
4. Update score schema ID patterns and typed metadata fields; dotted canonical IDs must validate.
5. Update score-authoring code, PDF/SVG renderers, notation manifest, grammar/legend references, validators, tests, fixtures, scenario examples, Layer-3 consumers and documentation.
6. Rewrite every score occurrence directly to its canonical ID or typed non-symbol field. Preserve occurrence count, ordering, parameters, provenance and meaning.
7. Remove runtime legacy token translation, alias handling, duplicated symbol arrays and old registry path references.
8. Verify all score fixtures, schema validation, render output and semantic equivalence; only then delete the temporary mapping file and obsolete registry in cleanup commits.

The migration is not complete while any production score or consumer still requires an old ID. No backward-compatibility layer is to be introduced.

### 12.6 Current status

The repository audit and temporary mapping worksheet are preparatory artifacts. No production ID, score occurrence, taxonomy record, schema, renderer or runtime consumer has yet been migrated. The existing `taxonomy.json` v0.3.0 and `symbols.json` v0.4.0 remain untouched until the coordinated migration is ready. All changes target `research/three-layer-agi`; `master` remains untouched.

 
### 12.7 Draft target artifacts now created (2026-12-22)

The first forward-only target artifacts have now been created on `research/three-layer-agi`:

- `taxonomy/work/manifest.json` — 119 draft concepts in seven family-oriented partitions;
- `taxonomy/rhythm/manifest.json` — 37 draft concepts in one compact partition;
- `taxonomy/performance/manifest.json` — 31 draft concepts in one compact partition;
- `taxonomy/taxonomy_manifest.json` — top-level domain and shared-resource index;
- `taxonomy/shared/scopes.json` — shared five-level scope axis.
- `schemas/cwsr-domain-taxonomy.schema.json` — shared domain taxonomy record schema;
- `schemas/cwsr-score-v1.0.0.schema.json` — forward-only score schema draft;
- `notation-v1.0.0.json` — forward-only notation manifest.

Each of the 41 proposed symbol-bearing mappings has a concept record with its optional embedded `symbol` object. A further 97 draft concepts were seeded from the existing v0.3.0 taxonomy's work/rhythm/performance feature material. All target concept records remain `PROPOSED`; this is a structural draft, not expert approval of every semantic definition.

The v1.0.0 score schema accepts dotted domain-qualified concept IDs, replaces the symbol-registry version pin with per-domain taxonomy versions, separates sequence-verification and stroke-subtype status fields, and rejects the deprecated duplicate `character.stroke_events` field. The new notation manifest no longer contains the duplicated `visual_symbols` list or a standalone symbol-registry path.

The old production `taxonomy.json`, `symbols.json`, `notation.json`, score schema, score instances, authoring code, renderer and validators remain unchanged. No score data migration or runtime consumer migration has been performed yet. The new schema/manifest are forward-only drafts and do not read old IDs.

 
### 12.8 Context-specific refinement of two ambiguous IDs (2026-12-22)

A field-level inspection of the Li Bai v0.8.0 score found:
- All 12 `sustain` occurrences are character-level `symbolic_character.rhythm_token = RHYTHM.SUSTAIN`. This supports a score-context-specific RHYTHM proposal, `cwsr.rhythm.sustain`, which does not imply a physical brush hold.
- Four `continuity` occurrences are line-level and paired with `symbolic_line.rhythm = RHYTHM.CONTINUE`; this supports `cwsr.rhythm.continuity` for those four occurrences.
- The fifth `continuity` occurrence is whole-work level and remains unresolved between WORK visual continuity and PERFORMANCE gesture continuity. The legacy ID is therefore still marked `needs_semantic_review`; migration must split by occurrence context if the domain review confirms the four line-level cases.
- `transition`, `echo`, `variation` and `release` do not occur in this Li Bai score and remain unresolved pending review of other score instances and their semantic definitions.

The RHYTHM draft now has 34 concepts (12 symbol-bearing); the three domain files total 140 concepts (43 symbol-bearing). All remain `PROPOSED`.

 
### 12.9 Aspect-specific treatment of verification and unspecified states (2026-12-22)

The 111 Li Bai `unverified` markers occur on distinct stroke records whose `verification_status` is already `primary_feature_transcribed` and whose source is `moe_gf0023_2020`. Do not replace this record-level status with a generic `unverified` value. The legacy marker may refer to an additional aspect, such as exemplar-specific realization; the exact aspect requires review. The forward-only score schema therefore allows `primary_feature_transcribed` and an optional `exemplar_realization_status` field, without asserting that this interpretation has been approved.

All 16 Li Bai `unspecified` markers duplicate typed `unspecified` states already present on the gap's rhythm, performance, spacing and overall status fields. During migration, remove the redundant symbol occurrence but preserve those typed values.


## 16. WORK-side visible features needed to simulate brush-method results

The eight brush terms 藏锋、露锋、中锋、侧锋、回锋、出锋、提按、转锋 retain PERFORMANCE ownership when they denote physical brush methods, orientation or pressure actions. However, WORK must separately encode the visible result because a renderer needs target geometry and appearance, not only a description of the action.

The WORK taxonomy now proposes six distinct stroke-level observable features: `stroke.start_appearance`, `stroke.terminal_appearance`, `stroke.contour_profile`, `stroke.width_profile`, `stroke.turning_geometry`, and `stroke.axis_trace`. These describe visible morphology and geometry, not the physical cause. Their relationships to PERFORMANCE concepts are cross-domain correspondences, not shared IDs or semantic duplication:

| PERFORMANCE method | Separate WORK-side observation | Important limitation |
|---|---|---|
| 藏锋 / 露锋 | 起笔外观 | A visible start shape does not uniquely prove the entry method. |
| 中锋 / 侧锋 | 笔画轮廓、笔画轴迹 | Contour and apparent axis do not reveal the actual brush-tip orientation with certainty. |
| 回锋 / 出锋 | 收笔外观 | Terminal morphology does not uniquely identify the finishing action. |
| 提按 | 笔画宽度变化 | Width is an observable result, not a calibrated pressure measurement. |
| 转锋 | 笔画转折形态 | Turn geometry does not uniquely establish the physical turning technique. |

For simulation, Layer 3 may use WORK as the desired visual target/constraint and PERFORMANCE as a process description or candidate generation strategy. Either domain may be incomplete: image reconstruction can describe WORK without knowing PERFORMANCE, while procedural calligraphy simulation benefits from both. No physical action should be inferred solely from a static image, rubbing or visible contour. The six new WORK concepts are PROPOSED and remain subject to expert/source review.


### 12.8 Modular domain manifests and physical organization (2026-12-22)

The physical organization is refined from three flat domain files to three domain directories. This refinement does not change concept identity, ownership, definitions or optional embedded symbols.

- taxonomy/taxonomy_manifest.json is the entry point and declares exactly WORK, RHYTHM and PERFORMANCE plus shared resources.
- Each domain directory has a manifest.json listing every concept partition and its role/count.
- Shared scope definitions are stored once in taxonomy/shared/scopes.json.
- WORK concepts are partitioned by substantial semantic families; RHYTHM and PERFORMANCE remain single concept files while their current sizes remain manageable.
- The five script profiles are stored under taxonomy/work/script_profiles/; they remain WORK profiles, not peer domains.
- Concept references use stable domain-qualified IDs only. File paths are packaging metadata.
- A manifest-driven loader assembles the complete domain object and rejects duplicate IDs, wrong-domain records, path escapes and count mismatches.
- No concept is copied into multiple canonical partitions. Optional symbol objects remain embedded in their owning concept records.

The current domain manifests report 119 WORK, 37 RHYTHM and 31 PERFORMANCE concepts, all still PROPOSED. This packaging change is not completion of the separate legacy score/runtime migration. Legacy taxonomy.json, symbols.json, active score instances and production consumers remain unchanged pending that coordinated migration.


### 12.9 Canonical taxonomy data partitioned by five structural levels and three domains (2026-12-30)

The approved physical data layout now mirrors the five CWSR structural levels and three semantic domains. This implementation supersedes the earlier domain-only physical partition descriptions above; those earlier sections remain historical design notes.

- The only semantic domains remain WORK, RHYTHM and PERFORMANCE.
- Single-scope concepts are stored under `taxonomy/{stroke,character,line,page,whole}/{work,rhythm,performance}/`; `whole/` represents the canonical scope value `whole_work`.
- Multi-scope concepts are stored exactly once under `taxonomy/shared/{work,rhythm,performance}/`, preserving their full scope arrays.
- The shared five-level scope-axis resource remains `taxonomy/shared/scopes.json`; it is not a fourth semantic domain.
- The WORK script profiles remain supporting resources under `taxonomy/work/script_profiles/`; the 32 Kaishu stroke-type concepts are in `taxonomy/stroke/work/stroke_types/kaishu.json`.
- The three domain manifests enumerate all canonical concept partitions using paths relative to the taxonomy root. The loader enforces path containment, domain ownership, scope-to-directory placement, unique IDs and declared counts.

The approved migration covers 248 concepts: WORK 179, RHYTHM 37 and PERFORMANCE 32, distributed across 26 canonical partition files. Every concept ID and its existing semantic definition, ontology, typed relations, evidence/provenance, review status and optional symbol are preserved; this is a physical organization change, not semantic enrichment or approval. The concept-by-concept mapping is recorded in `layer1_intelligence/docs/research_decisions/2026-12-30-taxonomy-data-5x3-migration-map.json`.

The implementation is delivered as one atomic commit on `research/three-layer-agi`; `master` remains untouched. Test and CI status must be reported from the workflow run for that commit, not inferred from this design record.
