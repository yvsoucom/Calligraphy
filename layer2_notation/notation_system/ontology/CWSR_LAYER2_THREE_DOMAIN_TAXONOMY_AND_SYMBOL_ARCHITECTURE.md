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
