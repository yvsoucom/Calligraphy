> **Terminology update (2026-12-25):** This record was originally written using CES (Calligraphy Execution Score). The approved current name is **CRS — Calligraphy Realization Specification**. References below describe the same Layer-3 contract under its new name. CRS is performer-neutral: a realization agent may be human, robotic, computational, or hybrid. CWSR v1.2.1 is unchanged.

Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Layer-3 Rendering and CRS Directory Reorganization — 2026-12-19

**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Scope:** incremental directory migration; `master` is intentionally untouched.

## Decisions

1. The generic hierarchical CWSR PDF score-sheet compiler is a Layer-3 rendering implementation, not a Layer-2 notation definition or Layer-1 authoring tool.
2. The legacy symbolic score SVG/PDF/PNG/JPG renderer is also a Layer-3 rendering implementation.
3. Layer 2 remains authoritative for notation definitions and machine-readable score instances. PDFs/SVGs produced by renderers are derived outputs and must not become authoritative notation sources.
4. Keep root `tests/`, `benchmarks/`, and `tools/` as repository-wide collections. Root `tools/` may temporarily contain compatibility entry points; new layer-specific implementation belongs in its owning layer.
5. Do not perform bulk Layer-1 knowledge or Layer-2 score moves until imports, schemas, references, provenance, and tests have been mapped.

## Changes made

- Added `layer3_implementation/rendering/pdf/` and moved the canonical CWSR score-sheet renderer implementation to `cwsr_score_renderer.py`.
- Added `layer3_implementation/rendering/svg/` and moved the canonical symbolic score renderer implementation to `symbol_score_renderer.py`.
- Kept `tools/render_cwsr_score.py` and `tools/render_symbol_score.py` as compatibility wrappers for existing imports and CLI invocations.
- Updated the CWSR renderer's symbol-registry path for its new package depth.
- Redirected CI's CWSR PDF render command to the Layer-3 module and standardized its output destination to `layer2_notation/notation_instance/outputs/pdf/`. The renderer creates the output directory when needed.
- Updated project and architecture documentation to distinguish source score instances from rendered outputs.
- Added the Layer-3 realization-knowledge and Calligraphy Realization Specification (CRS) pipeline contract to `THREE_LAYER_ARCHITECTURE.md`.

## CRS architecture

The target pipeline is:

`Layer 1 semantic authoring → Layer 2 notation validation/storage → Layer 3 interpretation and realization-knowledge resolution → CRS compilation/validation → real_calligraphy realization → SVG/output → RSL evaluation and reviewed feedback`.

Every CRS field must identify its origin:
- `explicit`: present in the Layer-2 score;
- `inferred`: resolved by a named, versioned Layer-3 knowledge rule;
- `configured`: selected by an explicit user/performer/engine profile;
- `generated`: calculated by a deterministic implementation;
- `unknown`: not resolvable from current evidence and configuration.

Derived fields should retain source field, rule ID/version, confidence and transformation provenance. Unknown values must remain unknown. Multiple plausible realizations should be represented as separate variants where meaningful.

## Not yet completed

- `knowledge.py`, `interpretation.py`, `performance.py`, and `instance.py` remain at the Layer-3 package root pending a call-graph and schema review. In particular, the current geometry compiler in `instance.py` must not be assumed to be the final CRS compiler.
- `real_calligraphy/` and `rsl/` remain in place; their interfaces must be checked against CRS before further moves.
- Layer-1 overlapping knowledge directories and Layer-2 legacy score hierarchies remain unmoved until consumer/reference migration plans are complete.
- Taxonomy validator scripts remain in root `tools/` for now; their canonical validation logic already lives under Layer 2.
- No historical score, reference image, SVG, or PDF artifact was deleted.

## Validation status

The GitHub Actions workflow was triggered by the commits. At the time this record was written, the runs were still queued/in progress; no passing test result is claimed here. The compatibility wrappers preserve the previous import paths, but successful execution must be confirmed by CI before considering this migration validated.


## Real-calligraphy output ownership

Layer 3 explicitly owns generated real-calligraphy realization artifacts. The shared repository-level output workspace is `outputs/real_calligraphy/<realization_id>/`. The `outputs/` directory is outside the three implementation layers so UNH-AGI and other project-level orchestration can consume generated artifacts without coupling to Layer 3's internal package layout. Producer-specific subdirectories preserve ownership. It remains separate from Layer-2 notation instances and from notation-score-sheet rendering.

Each realization package should preserve its CRS (or immutable CRS reference and hash), source notation-instance identity/version/hash, engine and dependency versions, selected configuration, output media inventory and hashes, timestamp, and validation status. Inferred/configured/generated CRS values retain their field-level provenance. Repeated runs or different configurations receive distinct realization IDs; existing outputs are not silently overwritten.

The output directory is a runtime artifact area. Do not commit bulky generated outputs by default; commit schemas, manifests, small deterministic fixtures, and intentionally selected reference outputs. This decision defines the target directory and provenance contract; it does not claim that a complete CRS executor or output-manifest writer has already been implemented.


## Superseding layer-boundary decision (2026-12-19)

The earlier decision in this record to place notation score-sheet renderers in Layer 3 is superseded. The correct boundary is based on the artifact being generated:

- **Layer 1 owns notation-document generation.** Both `cwsr_score_renderer.py` (hierarchical CWSR PDF score sheet) and `symbol_score_renderer.py` (symbolic notation score exported as SVG/PDF/PNG/JPG) render human-readable representations of notation. They now live under `layer1_intelligence/notation_authoring/rendering/`.
- **Layer 2 stores the notation instance and its human-readable counterpart.** The canonical machine-readable score remains authoritative; a PDF/SVG is a derived document associated with the same instance package.
- **Layer 3 owns actual calligraphy realization only.** It interprets notation, resolves justified realization details, compiles CRS, and generates physical/digital calligraphy media through `real_calligraphy/` (such as calligraphy SVG, PNG, or JPEG). It does not own notation score-sheet rendering.

The implementations were copied into the Layer-1 package with the symbol-registry path adjusted for the new package depth. Root `tools/render_cwsr_score.py` and `tools/render_symbol_score.py` remain compatibility entry points, but now import from Layer 1. The CWSR renderer tests import the canonical Layer-1 module directly. The old `layer3_implementation/rendering/` package has been removed after migration.

This superseding change preserves the shared artifact distinction: notation documents belong with Layer-2 instances; realized calligraphy artifacts belong in the repository-level `outputs/real_calligraphy/<realization_id>/` workspace.
