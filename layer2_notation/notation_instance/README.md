Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Notation Instances

This directory is the active Layer-2 home for concrete notation instances and reusable scenario fixtures.

## Active structure

- `instances/` — active location for rights-cleared, provenance-reviewed notation instances. No source-grounded Li Bai or Yan Zhenqing score is currently published here; prior score instances containing non-MIT or uncleared source-derived stroke data were removed in the 2026-12-29 license audit.
- The MIT-selected CJK decomposition source snapshot remains in Layer 1 as an eligible source for future structure-only character instances. Stroke plans must be authored from MIT/public-domain sources or explicitly supplied and attributed by a human; missing licensed data must remain unresolved rather than inferred.
- `performance_scenarios/` — reusable performance-context scenario fixtures used by the scenario tests and authoring workflow.

## Legacy archive

Superseded score artifacts, the former Li Bai 《静夜思》 experiments, the unreviewed v0.1.0 five-script exemplar draft batch, and the former Shu Dao archive are under `legacy/`. They are historical only and must not be used for new authoring or rendering. See `legacy/README.md` for the archive inventory.

## Reference and provenance policy

Do not create per-instance `references/` directories or duplicate source images in Layer 2. Original calligraphy images, rubbings, manuscripts, source records, rights information, and research materials belong in Layer 1. New Layer-2 instances link to Layer-1 evidence through stable source IDs and repository-relative paths or public URLs, with source role, rights/license, retrieval date, and SHA-256 where available.

## Score representation

Each instance declares its notation-system identifier and version. Machine-readable JSON is canonical; PDF/SVG/PNG/JPG are derived presentations, not independent sources of truth. Layer-3 geometry, trajectories, brush realization and generated artwork do not belong here.

## Migration policy

CWSR v1.2.1 is the active score schema. v1.2.0 is retired from active authoring. Historical v1.2.0 files are preserved under `legacy/cwsr_v1_2_0_scenarios/`. Li Bai-specific examples are archived and are not approved as canonical or source-authoritative references.
