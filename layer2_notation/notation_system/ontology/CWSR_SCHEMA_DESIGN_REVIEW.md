> Historical design record. The recommendations below concern an earlier draft schema family and must not override the active CWSR v1.2.1 schema or current WORK/RHYTHM/PERFORMANCE taxonomy manifests.

# CWSR Schema Design Review: Identifiers, Time, and Phases

**Review date:** 2026-12-22  
**Current contract reviewed:** CWSR scenario schema 0.2.0-draft  
**Target for proposed refinements:** 0.3.0-draft  
**Status:** Historical design review of the 0.2.0/0.3.0-draft scenario family; not the active CWSR v1.2.1 contract.

## Scope

This review examines three open questions identified after the 0.2.0-draft scenario schema and its conformance suite passed in GitHub Actions:

1. Identifier namespace and reference scope.
2. Temporal values, clock domains, and synchronization.
3. Whether performance phases should be first-class entities.

The three current examples remain synthetic design fixtures. The conclusions below are design recommendations, not claims of practitioner consensus.

## 1. Identifier namespaces

### Decision

Keep identifiers **document-local and entity-type scoped** in the current example-family contract. Do not require global uniqueness across all CWSR documents or across the entire future CWSR ecosystem.

Within one document, an ID must be unique in its own entity collection. The same literal token may occur in different entity types only when references remain typed and unambiguous. For example, an event reference resolves only against the performance event collection; a character reference resolves only against the work-character collection.

### Rationale

- The schema and examples already use typed properties such as `actor_ref`, `rhythm_refs`, `context_ref`, `from_event`, and score associations.
- Local IDs such as `e1`, `char-1`, and `page-1` are readable and manageable in authored scores.
- Global uniqueness would impose long identifiers and cross-file coordination without helping references that are already scoped by their property and containing document.
- The current examples reuse short IDs across separate scenario documents; that is valid when the document identity is part of the reference context.

### Required constraints for a future schema revision

- Require uniqueness within each collection (events, actors, rhythm records, pages, lines, characters, phases, etc.).
- Validate every reference against the correct target collection, not against one untyped union of all IDs.
- Document that bare IDs are not globally resolvable outside their containing document.
- For cross-document references, introduce an explicit qualified-reference object or URI containing both document identity and the target entity type/ID. Do not overload the existing local-reference fields.

## 2. Temporal model and clock domains

### Decision

Keep `temporal.sequence_index` as a **logical ordering index only**. It is not elapsed time, a wall-clock timestamp, a beat number, or evidence that two events do not overlap.

Do not assign implicit meaning to the currently optional string-shaped `start` and `end` fields. Before those fields are used in non-synthetic records, replace or constrain them through a typed temporal model in a later schema revision.

### Proposed temporal concepts for 0.3.0-draft

A performance record should be able to declare a time model, with at least these distinct bases:

- **sequence_only:** only logical ordering is known; no clock values are asserted.
- **elapsed:** values are offsets from a declared performance origin, expressed with explicit units.
- **absolute:** values are timestamps in a declared time standard/time zone.
- **media_synchronized:** values are positions on a declared external media or score timeline (for example, a recording or synchronization track).

The model should state its origin/anchor, unit or timestamp format, and (where relevant) clock/time-zone or media reference. Every event time must be interpreted in that declared domain. Conversions between domains must be explicit and provenance-bearing.

Use typed quantities for elapsed durations and intervals. Use an explicit timestamp format (such as RFC 3339 date-time with offset) for absolute instants. Do not use a bare numeric value or free-form string without declaring its time basis.

### Concurrency and uncertainty

- Sequence indices establish an ordering convention, not non-overlap.
- Overlap remains represented explicitly through event relations and/or concurrency groups.
- Missing start/end values mean unknown or unrecorded, not zero duration.
- Estimated or inferred timing must retain its epistemic status and provenance.
- Music BPM remains an optional synchronization convention, not the universal CWSR clock.

### Migration caution

The three current examples contain sequence indices and one illustrative duration, but no absolute timestamps or external media clock. They do not justify selecting a universal clock or time origin. Keep them sequence-only until a real use case requires a richer time model.

## 3. Performance phases

### Decision

Introduce **optional first-class phase entities** in a future schema revision. A phase is a named, document-local grouping/segment of a performance, not a mandatory lifecycle template and not a replacement for events.

An event may reference one or more phases through a typed phase reference (the exact cardinality should be confirmed against multi-phase and overlapping examples). Phase membership must not imply a fixed order, duration, or cultural prescription.

### Proposed phase record

A future phase entity should minimally support:

- `phase_id`: unique within the performance's phase collection.
- `label`: a human-readable name.
- `description`: optional explanation.
- `sequence_index`: optional ordering hint, not a timestamp.
- Optional temporal bounds using the declared performance time model.
- Optional epistemic status and provenance when the phase boundary/name is observed, inferred, authored, or generated.

Events should refer to phase IDs using a dedicated property such as `phase_refs`; this is preferable to overloading `event_scope: phase`. The meaning of `event_scope` should remain the level at which an event applies, while phase membership expresses which larger segment contains or groups the event.

### Semantic safeguards

- A performance may have no explicit phases.
- Phases may be authored, observed, inferred, or generated; their epistemic status must be explicit when relevant.
- Do not prescribe universal phases such as opening, preparation, execution, and closing.
- Do not assume phases are always sequential or mutually exclusive; overlapping phases may be needed in live or collaborative performance.
- A phase does not replace session lifecycle events or writing lifecycle events.
- Cultural/ceremonial phases must remain attributed to their documented context.

## 4. Versioning and implementation boundary

Keep the current schema and three examples at **0.2.0-draft** while these recommendations are reviewed. If accepted, implement them together in a new **0.3.0-draft** schema/example revision, with migration notes and tests for:

1. Collection-local ID uniqueness and typed reference resolution.
2. Qualified cross-document references, if introduced.
3. Sequence-only records and each supported time basis.
4. Invalid or mismatched clock-domain values.
5. Optional phases, event-to-phase references, and overlapping phase membership.
6. Preservation of epistemic status and provenance for timestamps and phase boundaries.

Do not integrate the renderer against provisional timestamp or phase semantics. The renderer should consume a stable contract and should not infer clock semantics or phase boundaries from event order.

## 5. Current validation boundary

The existing GitHub Actions run for the 0.2.0-draft correction commit completed successfully: all 93 repository tests passed, including all four CWSR scenario conformance tests. That result validates the current 0.2.0-draft contract and repository suite; it does not validate the proposed 0.3.0-draft design in this note.

No schema, scenario JSON, glyph registry, renderer, score output, PDF, or test code is changed by this design review. All documentation updates target `research/three-layer-agi`; `master` remains untouched.


## 6. Coordinated 0.3.0-draft migration (2026-12-22)

The recommendations above have been carried into a coordinated 0.3.0-draft example-family contract. The 0.2.0 schema remains available as a historical version; the three current examples and focused tests now target 0.3.0-draft.

### Implemented contract

- IDs remain document-local and entity-type-scoped. Tests require uniqueness within work, page, line, character, actor, event, rhythm and phase collections; typed references resolve only against their intended collection.
- Each performance declares one `time_model`: `sequence_only`, `elapsed`, `absolute`, or `media_synchronized`. Elapsed models declare unit and origin; absolute models declare RFC 3339 and explicit-offset policy; media-synchronized models declare media reference and timeline unit. Tests reject clock-domain mixing and verify all four model shapes.
- Optional phase entities carry local ID, label, epistemic status and provenance. Events use `phase_refs`; multi-phase membership is allowed and tested. No universal phase sequence is prescribed.
- The quiet-studio and contextual-presentation examples remain sequence-only. The large-format live example declares elapsed seconds from a session-start origin to preserve its illustrative three-second pause, and demonstrates overlapping writing/audience-engagement phase membership.

### Interpretation and limitations

All examples remain synthetic fixtures. The elapsed pause is illustrative, not an observed measurement. The absolute and media-synchronized models are schema-supported and covered by synthetic conformance tests, but are not asserted by the three scenario records. Phase membership is a grouping relation; it does not establish precise phase boundaries or temporal overlap intervals. The test suite enforces semantic compatibility that JSON Schema alone cannot conveniently express across sibling objects.

Renderer integration, glyph registry changes, score/PDF changes and practitioner review remain deferred. The 0.2.0 schema and earlier CI result do not validate this 0.3.0-draft revision.

 
## Decision update — forward-only canonical IDs

The earlier schema-migration suggestions that assume legacy aliases or a backward-compatibility period are superseded. The target schema accepts canonical dotted, domain-qualified IDs only. Old identifiers are migrated directly to canonical IDs or replaced with typed hierarchy/event/epistemic fields; post-migration validation must reject old IDs. The temporary worksheet `../migration/legacy_id_mapping_v0.1.json` is not loaded by validators or runtime code and is removed after migration verification.

See Section 12 of `CWSR_LAYER2_THREE_DOMAIN_TAXONOMY_AND_SYMBOL_ARCHITECTURE.md` and `CWSR_LEGACY_ID_AND_CONSUMER_MIGRATION_AUDIT.md`. No schema implementation was changed by this note.
