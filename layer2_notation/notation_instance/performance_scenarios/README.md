# CWSR Performance Scenario Examples (Draft)

**Version:** 0.3.0-draft  
**Branch:** `research/three-layer-agi`

Three synthetic machine-readable examples exercise the coordinated work, rhythm, and performance notation domains:

1. `01_quiet_studio.json` — private studio writing, without an assumed audience or ceremony.
2. `02_large_format_live.json` — public large-format writing, concurrent movement, audience interaction, and a pause.
3. `03_contextual_presentation.json` — structured, explicitly context-bound presentation; not a universal ritual.

## Shared representation contract

- Work structure remains canonical: `work → pages → lines → characters`.
- Rhythm is a distinct domain with separate `work_rhythm` and `performance_rhythm` collections.
- Performance is a parallel event stream linked to work elements through explicit score associations.
- Event type (`event_type`), semantic scope (`event_scope`), temporal data (`temporal`), epistemic status, provenance, and normative status are separate.
- Event relations use `relation_type`, `from_event`, and `to_event`; all endpoints must resolve to event IDs in the same performance record.
- Actor, rhythm, work/page/line/character, and event references use document-local, entity-type-scoped IDs; each typed collection is unique, and typed references resolve only against the corresponding collection.
- Work-level intended rhythm is not interchangeable with performance timing. Prescribed, intended, observed, inferred, Layer-3-realized, unknown, and synthetic-fixture information must remain distinguishable.
- `performance.time_model` declares `sequence_only`, `elapsed`, `absolute`, or `media_synchronized`; event clock values must match that declared domain. `sequence_index` remains ordinal only.
- `phases` is an optional collection. Events may reference one or more phases through `phase_refs`; phases are not a universal lifecycle and may overlap.
- Context-specific `normative_status` is distinct from epistemic status.
- No generated trajectory, measured brush pressure, or historical fact is inferred from these examples.

## JSON Schema and tests

The Draft 2020-12 schema is:

`layer2_notation/notation_system/schemas/cwsr-performance-example-0.3.0.schema.json`

Run the focused conformance tests:

```bash
python -m unittest discover -s tests -p "test_cwsr_performance_scenarios.py" -v
```

The test suite uses the repository's existing `jsonschema` CI dependency and checks schema conformance, per-collection ID uniqueness, typed reference integrity, time-basis consistency, synthetic epistemic labeling, concurrency, and overlapping phase membership.

## Status and limitations

These are invented design fixtures, not recordings, practitioner protocols, or approved cultural practices. The 0.3.0 schema is a draft contract for this example family, not yet a universal finalized CWSR score schema. Practitioner review and future compatibility review remain necessary.

Do not use these examples to finalize glyphs or modify `symbols.json`.


### 0.2.0-draft conformance corrections (2026-12-22)

The quiet-studio writing-begin event now uses the schema-defined `refs` array for its score association. The contextual-presentation example retains `illustrative_assumption` as a distinct `practice_context.source_status`, rather than misclassifying it as event epistemic status. The schema explicitly permits that source-status value and defines `context_ref` on events. The reference-integrity test resolves every event `context_ref` against `performance.context.practice_context.context_id`. The JSON Schema dialect remains Draft 2020-12; this identifies the external specification, not the date of the CWSR schema.


## 0.3.0-draft migration

The 0.3.0-draft schema supersedes 0.2.0-draft for the current examples while retaining the older schema as a historical version. Every performance record declares `time_model`; sequence-only records cannot carry clock/duration values, elapsed records use an explicit unit and origin, absolute instants use RFC 3339 with explicit offsets, and media positions require a media reference and timeline unit. Optional phases have document-local IDs, labels, epistemic status and provenance. Events may reference multiple phases. Tests enforce typed local IDs/references and time-domain consistency.

## Further schema design review

The follow-up review of identifier scope, time/clock semantics, and optional performance phases is recorded in `layer2_notation/notation_system/ontology/CWSR_SCHEMA_DESIGN_REVIEW.md`. These are recommendations for a future 0.3.0-draft revision; the passing 0.2.0-draft contract remains unchanged.
