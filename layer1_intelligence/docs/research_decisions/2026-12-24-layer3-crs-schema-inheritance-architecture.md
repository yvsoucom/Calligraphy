> **Terminology update (2026-12-25):** This record was originally written using CES (Calligraphy Execution Score). The approved current name is **CRS — Calligraphy Realization Specification**. References below describe the same Layer-3 contract under its new name. CRS is performer-neutral: a realization agent may be human, robotic, computational, or hybrid. CWSR v1.2.1 is unchanged.

Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Layer-3 schema architecture: CRS inheritance and realization profiles

**Date:** 2026-12-24  
**Repository:** `yvsoucom/Calligraphy`  
**Development branch:** `research/three-layer-agi`  
**Status:** Architecture decision and implementation plan; schema migration not yet performed.

## 1. Decision

Keep CWSR v1.2.1 as the authoritative Layer-2 notation schema. Do not add simulator geometry, device parameters, backend commands, or other realization-specific details to the Layer-2 schema.

Introduce a separate, versioned Layer-3 **Calligraphy Realization Specification (CRS)** contract. The CRS contract is derived from a particular immutable Layer-2 score instance and records the implementation's interpretation and realization details. It does not replace, mutate, or redefine that score.

Use a layered schema model:

1. **CRS Core schema** — a stable, implementation-neutral envelope and common execution concepts.
2. **Realization-profile schemas** — domain/backend-specific extensions that reference and extend CRS Core.
3. **Simulator/renderer contracts** — concrete input/output and capability contracts for individual engines. These may be stricter or more specialized than the CRS profile but must identify their profile and version.

This is preferred over either expanding CWSR v1.2.1 or creating unrelated, incompatible Layer-3 schemas for every simulator. It allows different implementers and simulators to share the same source score and common CRS concepts while declaring their own supported extensions.

## 2. Layer boundary

### Layer 2: notation meaning

CWSR v1.2.1 remains authoritative for the authored work and its semantic notation:

- WORK, RHYTHM and PERFORMANCE domains;
- whole-work → page → line → character hierarchy, with optional stroke-level detail;
- notation events, relations, score constraints, authored intentions and source provenance;
- explicit uncertainty, candidate status and evidence status.

Layer 2 states what is notated or intended. It should not require a specific brush model, coordinate system, trajectory generator, renderer, physical device, or simulator.

### Layer 3: interpretation and realization

Layer 3 consumes and validates a named CWSR score instance, then expands only what is required by a selected implementation. Examples include:

- resolving semantic notation into implementation actions;
- mapping source score event IDs to execution actions;
- geometric paths, control points, coordinate frames and transforms;
- brush/tool state, contact, pressure, tilt, speed and acceleration;
- material/ink/paper models and simulation parameters;
- event scheduling, temporal interpolation and synchronization;
- renderer/device settings, constraints, tolerances and output artifacts.

These are examples of implementation data, not facts to infer automatically. Every derived or selected value must carry its origin and provenance.

## 3. Inheritance and extension model

A Layer-3 profile schema should compose with CRS Core using JSON Schema `$ref` and `allOf` (or an equivalent explicit composition mechanism). It must identify:

- CRS Core schema URI and version;
- implementation-profile schema URI and version;
- source CWSR schema URI/version and source score identity;
- implementation/vendor/project ID, engine ID and engine version;
- supported capabilities and declared limitations.

An implementation profile may add required fields, stricter constraints, or domain-specific structures. It must not weaken core invariants such as source-score immutability, provenance of derived values, stable source-event references, and explicit unresolved states.

Do not create a new fork of the full CWSR schema for each simulator. Do not make the Layer-3 schema pretend that JSON Schema inheritance automatically guarantees semantic compatibility: semantic validators and conformance tests are also required.

## 4. Common CRS Core envelope

The initial CRS Core design should cover these conceptual sections:

- `ces_schema`: CRS schema family, version, and schema references.
- `ces_id`: stable identity for this compiled realization candidate.
- `source_score`: immutable source score ID, score version, CWSR schema version, canonical content hash, and resolvable source locator or embedded immutable snapshot policy.
- `interpretation`: interpreter identity/version, ruleset/knowledge-base versions, selected interpretation options, and deterministic run identity.
- `implementation`: implementer, profile, engine/simulator identity and versions, capabilities, and configuration references/hashes.
- `realization_graph`: ordered or partially ordered realization records, each linked to one or more source score element/event IDs.
- `field_provenance`: explicit, inferred, configured, generated, or unknown status; source field; rule/profile/algorithm identity and version; confidence where meaningful; source references; and transformation record.
- `variants`: distinct plausible or configured realizations when the source score admits multiple valid interpretations. Variants must not be silently collapsed.
- `artifacts`: output media/manifests, content hashes, formats, and producer identity.
- `validation`: schema and semantic conformance results, unresolved requirements, warnings, and validator versions.

The exact JSON property names and requiredness will be finalized during schema authoring. This section is a conceptual contract, not a claim that these fields are already implemented.

## 5. Source-score linkage and event traceability

A CRS must identify the exact Layer-2 score it interprets. At minimum, bind the score ID/version, CWSR schema version, and SHA-256 of canonical score content. A mutable URL alone is not sufficient.

Prefer references to source element/event IDs over copying Layer-2 content into CRS. If an implementation needs a local snapshot for reproducibility, preserve it as an immutable snapshot and verify its hash against the declared source. Never edit the score in place to fit a simulator.

Every realization record should identify the source score element(s) it realizes. One source event may expand into multiple implementation actions; several semantic events may be combined only when the mapping is explicit and reversible/auditable. A realization agent or backend must not silently omit an event it cannot realize: record unsupported, unresolved, skipped-with-reason, or rejected status as appropriate.

The hierarchy is not restricted to stroke events. Implementations must be able to map work/page/line/character events and inter-character or inter-line relations when those are relevant to a realization. A calligraphy-specific profile may additionally map optional stroke records.

## 6. Provenance and uncertainty invariants

Use the established CRS origin classes:

- `explicit`: directly specified in the Layer-2 score;
- `inferred`: resolved by a named, versioned Layer-3 knowledge rule;
- `configured`: selected by an explicit user, performer, or engine profile;
- `generated`: calculated by a deterministic implementation algorithm;
- `unknown`: not resolvable from available score, knowledge, or configuration.

Retain field-level provenance, not only a top-level note. Inferred values must identify the rule and version, supporting sources and confidence when available. Configured values must identify the profile/configuration and its version or hash. Generated values must identify the algorithm/version and relevant inputs. Unknown values remain unknown; do not replace them with plausible-looking defaults without marking the choice as configured or generated.

In particular, procedural geometry is not historical or source-observed evidence. A generated trajectory must never be relabelled as source-traced or source-verified. Multiple plausible trajectories may coexist as separate variants.

## 7. Multiple implementers and simulators

The common CRS contract enables, but does not require, every simulator to consume every possible extension.

A future implementation registry should describe each implementation's:
- implementation and profile IDs/versions;
- CRS Core and profile schema versions supported;
- supported CWSR schema versions;
- supported scripts, hierarchy levels, event/concept families and realization modalities;
- accepted coordinate systems, tool/material models and required configuration;
- unsupported features and explicit degradation/rejection policy;
- input/output formats and deterministic/reproducibility properties;
- conformance test-suite version and results.

A dispatcher can select a compatible implementation based on declared capabilities. If no implementation supports a required score feature, fail or preserve it as unresolved; do not silently discard it.

Different realization agents and backends may produce different valid CRS variants from the same CWSR score. Comparisons should distinguish differences caused by implementation profiles from differences in the authored notation. The Layer-2 source score remains common and immutable.

## 8. Audit of the current Layer-3 schema and code

The current `layer3_implementation/rsl/schemas/implementation-instance.schema.json` is already a separate Layer-3 schema and therefore provides a useful starting point. It currently has a calligraphy-shaped `characters/events/geometry` structure, source-score metadata, backend metadata, simulation artifacts and provenance-policy flags.

It is not yet a sufficient multi-implementer CRS contract:

- it is not clearly versioned as a CRS Core versus a calligraphy/backend profile;
- `backend` and `simulation_artifacts` are unconstrained objects;
- `additionalProperties: true` is used broadly, so important structures are weakly constrained;
- source-event linkage and a general realization graph are not established;
- field-level provenance is not consistently required for every derived execution value;
- it assumes a character/stroke-oriented structure and does not express the full CWSR hierarchy or general score-event mapping;
- it does not declare a formal implementation capability contract.

The existing `interpretation.py`, `performance.py`, `instance.py`, `rsl/cwsr_simulator.py`, and `real_calligraphy/` code should therefore be audited against the CRS Core boundary before changing their public APIs. Preserve working code and tests; migrate incrementally with adapters rather than performing a speculative bulk rewrite.

## 9. Planned repository organization

The target organization is:

```text
layer3_implementation/
  crs/
    schemas/
      crs-core.schema.json
      profiles/
        calligraphy-realization.schema.json
    validators/
    adapters/
    registry/
      implementations.json
  interpreters/
  knowledge/
  simulators/
  renderers/
  real_calligraphy/
  rsl/
```

This is a proposed destination, not an instruction to move existing modules immediately. First map imports, tests, current data shapes and consumers. Keep repository-wide tests and tools at the root. Keep generated realization artifacts in the shared `outputs/real_calligraphy/<realization_id>/` workspace, not in Layer 2 or in the source schema directories.

The existing `rsl/schemas/implementation-instance.schema.json` should be retained during migration. Once a replacement profile schema is implemented and compatibility tests pass, mark the old schema as superseded or move it to a clearly named legacy location; do not silently break existing RSL records.

## 10. Implementation sequence and validation gates

1. Inventory current Layer-3 modules, schemas, sample implementation instances, tests, and consumers.
2. Map each current field to CRS Core, a calligraphy profile, simulator-specific configuration, or obsolete/duplicated data.
3. Define and review CRS Core JSON Schema and semantic invariants.
4. Define the first calligraphy realization profile as an extension of CRS Core.
5. Add a converter/adapter from a validated CWSR v1.2.1 score instance to CRS; preserve source hashes and event mappings.
6. Validate the same score against at least two independent implementation profiles or simulator configurations to demonstrate that the Layer-2 score remains unchanged.
7. Add negative tests for missing source IDs, hash mismatch, untraceable realization records, unmarked generated geometry, unsupported score events, and invalid provenance.
8. Integrate the CRS adapter with the existing calligraphy simulator and RSL only after schema and semantic conformance pass.
9. Record exact CI results; do not claim validation based on schema parsing alone.

## 11. Non-goals and safeguards

- Do not expand CWSR v1.2.1 with simulator-specific geometry or hardware fields.
- Do not treat one simulator's data model as the universal Layer-3 schema.
- Do not require every Layer-3 implementation to use identical internal geometry or physics.
- Do not let a Layer-3 inference rewrite the Layer-2 score.
- Do not convert procedural output into historical evidence.
- Do not claim the CRS schema, adapter, registry, or multi-simulator conformance has been implemented until those artifacts and tests exist.

## 12. Immediate next task

Perform a detailed Layer-3 inventory and call-graph/data-flow audit. Identify current schema consumers, sample instance formats, duplicated fields, and the exact mapping from CWSR v1.2.1 source IDs/events to current implementation records. Use that audit to draft CRS Core and the first calligraphy profile without breaking existing simulator behavior.
