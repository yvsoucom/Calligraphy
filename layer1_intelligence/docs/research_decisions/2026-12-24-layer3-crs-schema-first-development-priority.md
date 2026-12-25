> **Terminology update (2026-12-25):** This record was originally written using CES (Calligraphy Execution Score). The approved current name is **CRS — Calligraphy Realization Specification**. References below describe the same Layer-3 contract under its new name. CRS is performer-neutral: a realization agent may be human, robotic, computational, or hybrid. CWSR v1.2.1 is unchanged.

# Layer-3 CRS schema as an extension of CWSR v1.2.1

**Date:** 2026-12-24  
**Repository:** `yvsoucom/Calligraphy`  
**Development branch:** `research/three-layer-agi`  
**Status:** Architecture decision; schema implementation not yet started

## User clarification and decision

The first development task is to develop the Layer-3 Calligraphy Realization Specification (CRS) schema, inheriting from / extending the established CWSR v1.2.1 schema.

**Decision:** CRS is a separate Layer-3 schema that composes with and explicitly references CWSR v1.2.1. It does not replace, fork, or modify CWSR v1.2.1. CWSR remains the authoritative Layer-2 notation score; CRS defines the realization-oriented representation that consumes that score.

This schema-first step should precede simulator rewrites, broad package moves, or adoption of new simulation dependencies. It establishes the stable contract against which the interpreter, realization planner, simulator backends, renderers and future independent implementers can be developed.

## Layer responsibilities

- **Layer 2 — CWSR v1.2.1:** implementation-independent notation score using WORK, RHYTHM and PERFORMANCE. It describes the work and its structure, temporal organization, and authored performance intentions.
- **Layer 3 — CRS:** realization-oriented extension. It identifies and preserves the exact source CWSR score and expands its semantic content into a structured execution/realization plan.
- **Simulation backends:** execute a CRS realization using a declared performer, brush, ink, paper and simulator model.
- **Renderers:** convert renderer-neutral realization outputs into SVG, PNG, JPEG or other artifacts.

The same CWSR score should be realizable by multiple CRS-compatible agents and backends without changing the source score. Agent- and backend-specific details belong in declared CRS profiles or capability contracts, not in CWSR.

## Schema architecture to develop

1. **CRS Core**
   - Schema identity, version and compatibility declaration.
   - Immutable source-score reference: score identifier, exact CWSR schema version, source instance version, canonical content hash and retrievable immutable snapshot/locator.
   - Stable source-element and source-event links.
   - Execution/realization records, status, ordering and dependency relationships.
   - Field-level provenance, derivation method, confidence, unresolved/candidate state and alternatives.
   - Explicit capability/unsupported-feature reporting; unsupported source events must not be silently dropped.

2. **Calligraphy execution profile**
   - A composable profile layered on CRS Core for calligraphic execution.
   - Performer/profile selection; semantic gesture and phases; brush/tool identity and state; ink and water state; paper/material profile; temporal plan; spatial constraints and derived trajectory references.
   - Preserve the distinction between score-authored intentions and implementation-derived execution values.
   - Keep pressure, contact/width, ink density and material transfer as distinct concepts.

3. **Simulator and renderer contracts**
   - Separate capability declarations and input/output contracts for simulator backends.
   - Renderer-neutral realization output, with independent SVG and raster adapters.
   - Backend-specific settings must not become mandatory CRS Core fields.

Use JSON Schema composition (for example, `allOf` or a clearly defined profile reference) plus semantic validators and conformance tests. Avoid a separate full schema fork for every simulator. A profile may add domain-specific constraints without changing the CRS Core contract.

## Required invariants

- CWSR v1.2.1 remains unchanged and authoritative for Layer-2 score semantics.
- Every CRS realization record must be traceable to its source score element/event, or explicitly marked as an implementation-level addition with its own provenance.
- Source score identity/version/hash must be recorded so execution can be reproduced against the exact input.
- Do not collapse WORK, RHYTHM and PERFORMANCE into generic execution parameters.
- Preserve score hierarchy and inter-character/inter-line events where present.
- Distinguish authored, source-verified, rule-derived, configured, simulated and rendered values.
- Retain uncertainty, unresolved fields and alternative realizations. Do not fabricate historical facts or silently choose an unsupported interpretation.
- Geometry may be derived in Layer 3; dense trajectories are not the primary Layer-2 notation.
- A CRS implementation must report unsupported or partially realized source features rather than silently omitting them.

## Recommended implementation order

1. Inspect and freeze the current CWSR v1.2.1 schema and representative valid score instances; record the exact schema path/version and baseline validation behavior.
2. Draft CRS Core schema and its semantic constraints.
3. Draft the calligraphy execution profile as a composition with CRS Core.
4. Define source-score adapter/compiler contracts and canonical source hashing.
5. Add positive and negative schema fixtures, semantic validation tests, traceability tests and unsupported-feature tests.
6. Define simulator capability and renderer-neutral realization contracts.
7. Only then adapt the existing Shu Dao/CWSR simulator incrementally, preserving it as a baseline backend and adding regression tests before replacing behavior.

## Scope and status

This records the agreed first priority and architecture direction. It does **not** claim that CRS schemas, validators, adapters or tests have already been implemented. No simulator code, CWSR v1.2.1 schema, dependencies or package layout are changed by this decision record. Work remains on `research/three-layer-agi`; `master` remains untouched pending explicit review and authorization.
