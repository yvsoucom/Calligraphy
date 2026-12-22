> Historical research note. Do not use this migration map as current schema guidance. The active contract is `layer2_notation/notation_system/schemas/cwsr-score-v1.2.1.schema.json`; current taxonomy and validation entry points are documented in `layer2_notation/notation_system/README.md` and `taxonomy/README.md`.

# CWSR Unified Score Schema Migration Map

**Status:** Historical migration proposal; superseded by the implemented CWSR v1.2.1 schema and forward-only policy.  
**Target branch:** `research/three-layer-agi`  
**Historical canonical source at time of proposal:** `schemas/cwsr-score.schema.json` (0.7.0 contract; now superseded)  
**Historical semantic reference:** `cwsr-performance-example-0.3.0.schema.json` (separate draft; not the current score contract)

## 1. Migration objective and constraints

Evolve the existing hierarchical CWSR score contract into one unified score document with three coordinated notation domains: work, rhythm and performance. The existing 0.7.0 hierarchical representation remains the canonical structural backbone. The 0.3.0-draft schema contributes concepts and semantics; it does not replace the canonical schema and must not become a competing root contract.

Preserve, unless a documented compatibility decision says otherwise:
- `schema_id: cwsr.calligraphy_score`, score identity and score-version distinction;
- work metadata and the renderer-facing `systems[]`, `pages[].lines[]`, or `lines[]` hierarchy;
- page/line/character occurrence structure and canonical `stroke_plan.stroke_events[]`;
- ordinal `sequence_index` for stroke order;
- existing rhythm/performance annotations and explicit gaps;
- the renderer's current ability to compile sequence-only scores without absolute timestamps.

The JSON Schema dialect (`$schema: draft/2020-12`), schema contract version (`schema_version`) and individual score version (`score_version`) are separate version concepts and must remain separate.

## 2. Field and concept migration map

| Existing 0.7.0 area | 0.3.0-draft concept | Unified-contract treatment |
|---|---|---|
| `schema_id`, `schema_version`, `score_id`, `score_version` | `cwsr_example_version`, `example_id` | Retain canonical identity/version fields. Do not import the draft's root version field. Add an explicit record/instance status only if it is useful and consistently defined. |
| `work.title`, `work.text` | `notation_domains.work.work_id`, `structure.pages[].lines[].characters[]` | Retain current work metadata and hierarchy. Add stable occurrence IDs and explicit structural metadata where missing; do not duplicate the same hierarchy under a second `notation_domains.work` tree. |
| `systems[]`, `pages[]`, `lines[]`, character and stroke plan definitions | page/line/character IDs and ordering | Preserve the current hierarchy and renderer contract. Normalize IDs and references in place; avoid parallel structures that can drift. |
| `notation.dimensions` | explicit work/rhythm/performance domain split | Retain as a declared capability/coverage summary if useful, but make the three domain objects explicit and authoritative. Document whether dimensions lists are descriptive or normative. |
| character/line/stroke `rhythm` annotations | `rhythm.work_rhythm[]` and `rhythm.performance_rhythm[]` | Adapt embedded annotations into references or normalized rhythm records. Preserve work-intended rhythm separately from performance timing. Avoid two competing authoritative values for one event. |
| character/line/stroke `performance` annotations | `performance.events[]`, participants, context and relations | Retain concise local annotations only as compatibility/display summaries where needed. Make the performance event stream the authoritative representation for session-level and cross-hierarchy actions. |
| `gap` / `gap_after` objects | compositional rest, pause, interval and transition records | Keep spatial/structural gap semantics in work structure. Link rhythm records to gaps when a temporal rest or interval is intended. Do not equate visual spacing with elapsed time or an observed performer pause. |
| `sequence_index` | sequence ordering and temporal event ordering | Keep ordinal sequence as the default ordering mechanism. Do not require timestamps for ordinary ordered events. Define explicit ordering scope and tie/overlap semantics where concurrency is allowed. |
| `verification_status`, `dimensionState.status`, `evidence` | `epistemic_status`, `value_status`, provenance | Map meaning explicitly. Do not collapse verification, epistemic origin and value availability into one status field. Preserve unknown, unspecified, editorial choice, observation and inference as distinct states. |
| free-form evidence and metadata | structured `provenance[]` | Add structured source type, source ID, locator and retrieval metadata. Keep provenance optional where no source exists; never fabricate a source to satisfy validation. |
| no canonical phase collection | optional `performance.phases[]`, event phase membership | Add optional phases and typed membership/reference links. Permit overlapping phases and events; do not impose a universal lifecycle or ceremony. |
| no canonical time model | `time_model`: sequence-only, elapsed, absolute, media-synchronized | Add an optional explicit time model. Default to sequence-only. Require units/origin/clock/media definitions only when the selected basis needs them. Missing time is not zero, simultaneity or invalidity. |
| no first-class typed relation graph | event relations, cross-domain associations and `applies_to` / `between_events` | Add typed, document-local references with target-kind/domain validation. Keep performance events parallel to the work hierarchy and associate them only where meaningful. |
| `notation_symbols[]` | reusable semantic symbol IDs | Adopt domain-prefixed canonical IDs. Keep symbol-type IDs distinct from score-local occurrence IDs. Validate symbol existence and owning domain. |

## 3. Three coordinated domains

The unified score should expose three semantically distinct domains in one document:

### Work domain
Owns the authored work and its structural organization: work identity, pages, lines, character occurrences, stroke plans, layout, order and work-level relations. Layer 2 records semantic structure and source-backed stroke order; detailed geometry and trajectory remain Layer 3.

### Rhythm domain
Owns shared temporal vocabulary and records, including grouping, accent, compositional rest, intended pause, observed pause, tempo, duration, interval, recurrence and suspension. Each record states what it applies to and whether it is work-level intention, performance-level intention, observation, inference or realization.

### Performance domain
Owns the session/event structure: optional phases, actors, tools/materials, spaces, actions, context, relations, provenance and work associations. It is not nested under each character or stroke. A session-level movement or preparation event may have no character association.

The domains may reference one another through typed links. Domain separation is semantic; it does not require three separate schemas or three separate score files.

## 4. Temporal and epistemic rules

- `sequence_only` is the default and needs no timestamps.
- `elapsed` is used only when measured or authored elapsed durations are meaningful; units and origin must be explicit.
- `absolute` is used only for real-world clock instants with an explicit clock/time-zone policy.
- `media_synchronized` is used only when synchronized media is relevant and its timeline origin/format is declared.
- Relative rhythm can be qualitative or relational; it does not need to be converted into seconds or beats.
- A compositional rest, intended performer pause, observed pause and generated interval are different semantic record types.
- Authored intention, documented observation, retrieved source knowledge, inference, synthetic fixture and Layer-3 realization remain distinguishable.
- Layer-3 geometry, kinematics and generated timing must not be represented as historical observation.

## 5. Identifier and reference migration

### Symbol IDs

Use stable canonical namespaces:
- `cwsr.work.*`
- `cwsr.rhythm.*`
- `cwsr.performance.*`

Illustrative IDs:
- `cwsr.work.stroke.start`
- `cwsr.rhythm.rest`
- `cwsr.performance.gesture`

A symbol ID identifies a reusable notation concept/type. It is not the unique ID of a character occurrence, stroke occurrence, rhythm record, performance event or phase.

### Score-local entity IDs

Every score-local entity that can be referenced must have a unique, document-local ID and a declared entity kind/domain. References must resolve within the score unless a future external-reference mechanism is explicitly introduced. Enforce uniqueness across the document, not merely within each array.

### Compatibility finding requiring implementation

The current 0.7.0 schema's `$defs.symbolIds.items.pattern` is `^[a-z][a-z0-9_]*$`, which rejects dotted domain-prefixed IDs. The migration must replace this with a reviewed grammar that accepts the canonical namespace while still rejecting malformed IDs. Audit existing registry entries and score references before changing the pattern.

The current renderer also contains legacy symbol-token mappings and expects registry lookup by exact ID. Before adopting new IDs, define an explicit alias/deprecation map from legacy IDs to canonical IDs, update registry and renderer resolution together, and test that old scores remain renderable during the compatibility window. Never silently reinterpret an ID or use a display glyph/code as its semantic identity.

### Typed-reference validation

JSON Schema alone may not be sufficient to enforce all cross-document uniqueness, reference resolution and target-domain constraints. Use schema validation for local shape and a dedicated semantic validator for:
- global uniqueness of score-local IDs;
- reference existence and expected target type;
- symbol registry existence;
- symbol namespace/domain matching the referencing entity;
- valid phase membership and permitted overlap;
- temporal reference consistency and time-basis requirements.

For example, a performance event must not use a `cwsr.work.*` symbol where a performance-domain symbol is required, unless a future explicit cross-domain symbol-use rule permits it.

## 6. Compatibility and versioning strategy

1. Keep the existing 0.7.0 schema and representative score fixture as baseline test inputs.
2. Introduce the evolved canonical contract under a new forward `schema_version`; do not call it 0.3.0 and do not change the JSON Schema dialect identifier.
3. Prefer additive optional fields first. Preserve old required fields and renderer paths during the compatibility window.
4. If normalization changes are needed, implement a tested adapter that converts legacy 0.7.0 inputs into the new internal model without mutating the source document.
5. Define an explicit migration tool only after field mappings and defaults are reviewed. Do not invent missing rhythm, performance, provenance or time data during migration.
6. Document deprecated fields and a removal policy. In particular, retain the documented compatibility behavior for legacy character-level `stroke_events` while `stroke_plan.stroke_events` remains canonical.
7. Decide and document whether old scores validate directly against the new schema or validate through a legacy schema/adapter. Do not claim backward compatibility without tests.

## 7. Required validation and renderer gates

Before changing production score instances or glyphs, add tests for:

- current 0.7.0 fixture validation and unchanged legacy rendering;
- unified-schema validation for all three 《静夜思》 scenarios;
- identical work hierarchy/content across the three scenarios;
- sequence-only rendering with no absolute timestamps;
- rhythm-rich rendering with relative grouping, accents, rests and optional durations;
- performance-rich rendering with session events, phases, relations and cross-domain associations;
- missing/unknown/unspecified values without fabricated defaults;
- provenance and epistemic-status consistency;
- global entity-ID uniqueness and typed reference resolution;
- symbol namespace grammar, registry resolution and domain ownership;
- legacy symbol aliases and renderer compatibility;
- valid overlap/concurrency without forced total ordering;
- invalid time-model combinations and missing required units/origins for non-sequence modes.

Only after these gates pass should the three score instances and renderer output be treated as migrated. Keep glyph artwork/design changes separate from this schema and semantic migration.

## 8. Recommended implementation order

1. Audit current 0.7.0 fixtures, registry IDs and renderer symbol handling; produce a complete legacy-ID inventory.
2. Review and approve this migration map, including field ownership and the precise canonical root layout.
3. Finalize entity-ID grammar, symbol-ID grammar, alias map and typed-reference rules.
4. Evolve the canonical schema additively with a new forward version.
5. Implement semantic validation beyond JSON Schema where required.
6. Build and validate the three 《静夜思》 instances against the same canonical schema.
7. Adapt the Layer-1 renderer and add backward-compatibility/rendering tests.
8. Run full repository tests and CI; inspect generated outputs and confirm no unintended fixture/PDF changes.
9. Only then consider glyph registry updates and later reference-work integration.

## 9. Scope boundary

This document is a migration specification, not an implementation. It does not itself change the canonical schema, 0.3.0 draft, registry, score instances, renderer, PDFs, tests or workflows. All subsequent implementation must remain on `research/three-layer-agi`; `master` remains untouched.

## 10. Event identity and symbol-use contract

See the detailed design specification in [CWSR Event Identity and Symbol Reference Specification](CWSR_EVENT_IDENTITY_AND_SYMBOL_REFERENCE_SPEC.md).

The unified contract should distinguish:
- stable score-local occurrence identity (`event_id`);
- current local order (`sequence_index`);
- zero or more typed reusable symbol references (`symbol_uses[].symbol_ref`);
- an optional generated sequence-plus-symbol `display_id`;
- the event's hierarchical parent/location, which is a locator rather than its immutable identity.

The detailed specification also defines revision stability, legacy `stroke_id` compatibility, migration from `notation_symbols[]`, Layer-3 registry resolution, derived lookup indexes and required semantic tests. These are proposed design rules; no production schema or score has yet been migrated.

 
## Decision update — replace legacy IDs directly

This document's earlier alias/compatibility assumptions are superseded. The approved migration is forward-only: rewrite every legacy score ID to a canonical domain-qualified ID or a typed non-symbol field. Do not add aliases or a runtime compatibility resolver. Keep `../migration/legacy_id_mapping_v0.1.json` only as a temporary, non-runtime worksheet and delete it after all score and consumer migrations are verified.

The current score occurrence counts and version pins remain audit baselines; do not change them until the coordinated migration. See the authoritative Section 12 in `CWSR_LAYER2_THREE_DOMAIN_TAXONOMY_AND_SYMBOL_ARCHITECTURE.md` and the consumer audit `CWSR_LEGACY_ID_AND_CONSUMER_MIGRATION_AUDIT.md`.
