# CES-to-CRS terminology and contract migration

**Date:** 2026-12-25  
**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Status:** Approved and applied in this branch; no changes to `master`.

## Decision

The provisional name CES (previously expanded as “Calligraphy Execution Score”) is replaced by **CRS — Calligraphy Realization Specification**. Layer 3 is architecturally named the **Realization Layer**.

CRS is performer-neutral. A realization agent may be a human calligrapher, a robot, a computer-based engine, or a hybrid arrangement. Software engines may interpret, plan, simulate, render, or coordinate realization, but computer execution is not a prerequisite or the definition of realization.

## Workflow

`CWSR score → CRS compiler → CRS instance → realization agent (human / robot / computer / hybrid) → realized result`

Simulation and rendering are optional realization backends. CWSR v1.2.1 remains the authoritative, immutable Layer-2 notation contract.

## Contract changes

- Active directory: `layer3_implementation/ces/` → `layer3_implementation/crs/`.
- Core schema: `ces-core.schema.json` → `crs-core.schema.json`.
- Core schema identifier: `crs.realization_specification`.
- Core schema version: `0.2.0`.
- Root contract fields: `crs_schema_id`, `crs_schema_version`, and `realization_graph`.
- Core definitions: `realizationGraph` and `realizationTask`.
- Calligraphy profile identifier: `crs.profile.calligraphy`.
- Fixture identifier and filename use the `crs-` prefix and `.crs.json` suffix.
- The Li Bai fixture retains the original CWSR source-score reference, source hierarchy, source-node IDs, and provenance relationships.

## Validation and limitations

The migration validates JSON parsing, core-schema local definition references, profile-to-core references, fixture root identifiers, source-node reference resolution, task dependency resolution, and preservation of source hierarchy counts. This is not a claim of full JSON Schema Draft 2020-12 meta-schema validation or simulator conformance. The existing RSL simulator remains a prototype/legacy consumer until a dedicated CRS adapter and end-to-end conformance tests are implemented.

The existing filesystem directory `layer3_implementation/` is retained for path stability; “Realization Layer” is the architecture name. Historical CES terminology is documented as superseded, not erased from historical discussion.
