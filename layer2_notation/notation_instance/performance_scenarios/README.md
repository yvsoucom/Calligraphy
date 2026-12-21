# CWSR Performance Scenario Examples (Draft)

**Version:** 0.1.0-draft  
**Branch:** `research/three-layer-agi`

Three synthetic machine-readable examples exercise the coordinated work, rhythm, and performance notation domains:

1. `01_quiet_studio.json` — private studio writing, without an assumed audience or ceremony.
2. `02_large_format_live.json` — public large-format writing, concurrent movement, audience interaction, and a pause.
3. `03_contextual_presentation.json` — structured, explicitly context-bound presentation; not a universal ritual.

## Representation rules demonstrated

- Work structure remains canonical: `work → pages → lines → characters`.
- Rhythm is a distinct domain with separate work-level and performance-level references.
- Performance is a parallel event stream linked to work elements where useful.
- Event type, scope, temporal position, epistemic status, provenance, and contextual/normative status are separate.
- Intended, observed, prescribed, unknown, and unspecified timing are not interchangeable.
- Concurrent events use a shared `concurrency_group` and/or an `overlaps` relation.
- No generated trajectory, measured brush pressure, or historical fact is inferred.
- `normative_status` is separate from `epistemic_status`.

## Validation status

These are invented design examples, not recordings or approved protocols. They support manual semantic review and future JSON Schema design. Event IDs and fields remain draft. They have not been validated by a formal JSON Schema, application code, practitioner interviews, or CI conformance tests.

Do not use these examples to finalize glyphs or modify `symbols.json`.
