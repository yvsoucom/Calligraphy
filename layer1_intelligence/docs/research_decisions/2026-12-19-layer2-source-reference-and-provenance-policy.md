Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Layer-2 Source References and Instance Provenance — 2026-12-19

**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Scope:** clarify source ownership and traceability; `master` remains untouched.

## Decision

Layer-2 notation instances do not contain duplicated source images and do not use per-instance `references/` directories.

- Layer 1 owns source witnesses, reference images, acquisition records, rights/license information, and research notes.
- Layer 2 owns the notation instance and its formal notation data.
- Layer 3 owns realization knowledge, CES compilation, rendering, and execution outputs.

A Layer-2 instance links to Layer-1 evidence through provenance metadata. Prefer stable source IDs and repository-relative Layer-1 paths (or public URLs), and record the source role, rights/license, retrieval date, and SHA-256 when available. Do not record machine-specific absolute paths.

## Canonical score and human-readable representation

The machine-readable notation is authoritative only when the instance explicitly declares it canonical. A PDF/SVG generated from that notation is a derived rendering and must not silently alter the source score. If a human-authored score is the original authority, metadata must say so rather than assuming JSON is always canonical.

## Repository inspection

The current `research/three-layer-agi` tree contains no Layer-2 per-instance `references/` directory, so there was no existing reference directory to delete. The existing Layer-1 source corpus and Layer-2 score files were preserved. This change updates the architecture and directory documentation to make the ownership rule explicit.

## Files updated

- `layer2_notation/notation_instance/README.md`
- `layer2_notation/README.md`
- `THREE_LAYER_ARCHITECTURE.md`
- `layer1_intelligence/notation_authoring/README.md`

## Validation and migration boundary

This is a documentation and data-ownership policy change. No score JSON, source image, PDF, SVG, or legacy Shu Dao artifact was moved or deleted. A later per-instance directory migration must first map all consumers, generators, CI paths, score versions, and canonical/derived representation relationships; it must preserve existing data and update tests and references atomically.
