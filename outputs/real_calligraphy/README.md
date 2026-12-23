Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Repository real-calligraphy outputs

This repository-level directory is reserved for artifacts produced by executing a Layer-3 Calligraphy Execution Score (CES) through `layer3_implementation/real_calligraphy/` or another realization backend. It is deliberately outside the three layers so UNH-AGI orchestration and other project-level consumers can locate generated results through a stable shared path.

## Ownership and boundary

- Layer 2 owns the authoritative notation definition and notation instance.
- Layer 3 owns the CES, realization process, and generated media; the repository root provides the shared artifact workspace.
- These outputs are derived realization artifacts. They are not Layer-2 notation instances and must not overwrite the source score.
- This output area is distinct from `layer3_implementation/rendering/pdf/`, which renders notation score sheets rather than executing calligraphy.

## Intended layout

Each run receives a unique, stable realization ID:

```text
real_calligraphy/
└── <realization_id>/
    ├── realization.json
    ├── ces.json
    ├── output.svg
    └── [optional PNG, PDF, animation, or other media]
```

The exact media files depend on the backend and requested export formats. Do not create placeholder files for formats that were not generated.

## Required provenance

The `realization.json` manifest should record:

- realization ID and creation timestamp;
- source notation instance ID, version, and content hash;
- CES ID, schema/version, and content hash;
- realization engine and version, plus relevant dependency versions;
- brush, material, performer, rendering and other selected configuration;
- random seed when stochastic behavior is used;
- output filenames, media types, and SHA-256 hashes;
- CES field provenance references for inferred, configured, and generated values;
- validation status, warnings, and errors.

Keep the exact CES used for execution in the package, or record an immutable reference and hash that resolves to it. Preserve each run; a changed score, CES, engine version, seed, or configuration should result in a distinct realization identity rather than silently replacing an earlier output.

## Version-control policy

This is a repository-level runtime output area, not a source-of-truth area. Normally keep generated run media out of Git because it can be large and reproducible. Commit schemas, manifest definitions, small deterministic test fixtures, and deliberately selected reference outputs only. A generated file should never be treated as validated merely because it exists.

## Implementation status

This README establishes the ownership, target layout, and provenance contract. It does not claim that the complete CES compiler/executor or manifest writer is already implemented.
