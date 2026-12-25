> **Terminology update (2026-12-25):** This record was originally written using CES (Calligraphy Execution Score). The approved current name is **CRS — Calligraphy Realization Specification**. References below describe the same Layer-3 contract under its new name. CRS is performer-neutral: a realization agent may be human, robotic, computational, or hybrid. CWSR v1.2.1 is unchanged.

# CRS source-contract audit and hierarchical execution decision

**Date:** 2026-12-24  
**Branch:** `research/three-layer-agi`  
**Status:** Initial schema draft; implementation and conformance validation remain pending.

## Scope approved

The user approved the initial four-file scope:
1. This audit and design record.
2. `layer3_implementation/crs/schemas/crs-core.schema.json`.
3. `layer3_implementation/crs/schemas/profiles/calligraphy-realization.schema.json`.
4. Append this discussion to `layer1_intelligence/docs/dialogue_log.md`.

CWSR v1.2.1 remains unchanged. `master` remains untouched.

## Source contract confirmed

The active CWSR schema is `layer2_notation/notation_system/schemas/cwsr-score-v1.2.1.schema.json`. It pins:
- `schema_id = cwsr.calligraphy_score`;
- `schema_version = 1.2.1`;
- score identity and version;
- taxonomy manifest and WORK/RHYTHM/PERFORMANCE versions.

The source hierarchy is:

```text
work
└── pages[]
    └── lines[]
        └── characters[]
            └── stroke_plan.strokes[]
```

Applicable structural scopes carry WORK, RHYTHM and PERFORMANCE information. Relations and annotations have their own IDs; performance events have event IDs and target references. The compiler must preserve these source identities and the source JSON locations, not manufacture replacement source IDs.

The sample score at `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_v1.2.1.json` is a real, large hierarchical instance. It is useful for structural contract inspection, but its Li Bai-specific content must not become a hard-coded production assumption or generic composer fixture.

## Existing simulator mismatch

The current `layer3_implementation/rsl/cwsr_simulator.py` expects the older shape `systems[].characters[].stroke_plan.stroke_events[]`. The active v1.2.1 score instead uses `work.pages[].lines[].characters[].stroke_plan.strokes[]`.

This is a mismatch in the current adapter/consumer, not a limitation of simulation or of the CWSR schema. The simulator can support the hierarchical score model. The agreed target is to keep the hierarchy through CRS compilation and execution:

```text
CWSR v1.2.1 hierarchy
        |
        v
CWSR-to-CRS compiler
        |
        v
CRS source_hierarchy (work/page/line/character/stroke)
        |
        +--> CRS realization graph (tasks linked to source node IDs)
        |
        v
CRS interpreter / planner
        |
        v
hierarchy-aware simulator protocol
        |
        v
renderer-neutral realization
        |
        +--> SVG
        +--> PNG/JPEG
```

The simulator may execute stroke-level actions, but each action retains its parent character, line, page and work context. Whole-work/page/line/character rhythm, performance, composition, spacing and layout context must not be discarded when producing stroke tasks.

## Legacy compatibility policy

A temporary legacy adapter may translate the older `systems[].characters[].stroke_events[]` input into the new internal execution representation during migration. It must:
- be isolated and explicitly labelled legacy;
- never be the canonical CRS representation;
- preserve all available legacy source identifiers and provenance;
- report information that cannot be mapped;
- be removable after callers and tests migrate.

The canonical input to the future CRS simulator is a validated CRS instance, not raw CWSR. The CWSR-to-CRS compiler and CRS interpreter remain separate components.

## Initial CRS schema boundary

### CRS Core

The initial Core schema is implementation-neutral. It defines:
- CRS identity/version and instance identity/version;
- immutable source-score identity, version, schema identity/version, SHA-256 and canonicalization declaration;
- source locator/snapshot metadata and taxonomy pins;
- compiler identity/version/ruleset;
- recursive source hierarchy nodes with source IDs and JSON pointers;
- realization tasks and dependency edges;
- task status, provenance, unresolved features and capability assessment;
- invariants that source scores remain immutable, generated values are not source evidence, and unresolved features remain explicit.

The Core does not prescribe brush physics, geometry algorithms, simulator vendor settings or image formats.

### Calligraphy realization profile

The calligraphy profile composes with CRS Core and adds:
- performer and material profile references (brush, ink, paper);
- spatial-frame metadata;
- a recursive realization hierarchy retaining work/page/line/character/stroke levels;
- stroke semantic action and optional phases;
- explicit links to source hierarchy nodes and separate trajectory references;
- provenance for derived semantic actions.

The profile does not treat a generated trajectory as historical/source evidence. Dense trajectories and simulator-specific parameters remain Layer-3 realization data, not CWSR score semantics.

## Important implementation distinctions

1. A JSON Schema validates an instance; it does not generate that instance. The CWSR-to-CRS compiler generates the CRS JSON.
2. CRS Core and the calligraphy profile describe the output contract. The CRS interpreter/planner consumes the validated CRS instance.
3. A simulator backend computes a realization through a stable protocol. A renderer converts the realization into image artifacts.
4. A simulator may decompose a semantic stroke action into phases (entry/travel/turn/pause/press/lift/exit) without falsely splitting one source stroke into multiple source strokes.
5. The hierarchy and cross-scope context are retained even if the numerical backend eventually batches or flattens low-level computation internally.

## Validation plan and limitations

Before claiming conformance:
- parse both schemas as JSON;
- validate their Draft 2020-12 meta-schemas;
- validate a minimal valid CRS Core fixture and a valid calligraphy-profile fixture;
- reject missing source hashes, malformed source IDs/pointers, invalid task status/provenance and incomplete calligraphy profile references;
- verify profile composition with the Core schema;
- add semantic checks for unique node/task IDs, parent-child consistency, source-node reference resolution, task dependency resolution and acyclic execution dependencies;
- test a fixture that preserves all five CWSR levels and verifies parent context remains available to stroke realization tasks.

The JSON Schema alone cannot establish cross-reference integrity or graph acyclicity; those require semantic validation. No compiler, interpreter, simulator migration, renderer integration or end-to-end image generation is claimed by these schema drafts.

## Files and scope

Created:
- `layer3_implementation/crs/schemas/crs-core.schema.json`
- `layer3_implementation/crs/schemas/profiles/calligraphy-realization.schema.json`

Created this decision record and appended the dialogue entry. No CWSR files, existing RSL schema, simulator code, dependencies, font assets or master-branch files were changed.


## Schema-composition implementation note

The calligraphy profile composes against the reusable `$defs/coreContract` in CRS Core. The standalone Core schema and the composed profile close evaluated properties with Draft 2020-12 `unevaluatedProperties: false`; this avoids the common extension problem where a base schema's `additionalProperties: false` rejects legitimate properties added by a profile. Both schema documents parse as JSON. Formal Draft 2020-12 meta-schema validation and valid/invalid fixture conformance tests remain outstanding.
