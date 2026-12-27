Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Notation Instances

This directory is the active Layer-2 home for concrete notation instances and reusable scenario fixtures.

## Active structure

- `instances/` — active, provenance-reviewed notation instances. The current source-grounded canonical example is Yan Zhenqing's 顏氏家廟碑 opening excerpt.
- `libai_jingyesi_kaishu_v1.2.1.json` remains at its historical path as a protected comparison baseline, not an active canonical reference. It retains the earlier 42-stroke source geometry and must not be used as the new Layer-2 geometry policy.
- `libai_jingyesi_kaishu_v1.2.1.geometry_free_candidate.json` is a separate general-composer research candidate. It preserves the 153 stroke identities/order while excluding execution-level paths, medians and coordinates. It is not authoritative until separately reviewed.
- `performance_scenarios/` — reusable performance-context scenario fixtures used by the scenario tests and authoring workflow.

## Legacy archive

Superseded score artifacts, the former Li Bai 《静夜思》 experiments, the unreviewed v0.1.0 five-script exemplar draft batch, and the former Shu Dao archive are under `legacy/`. They are historical only and must not be used for new authoring or rendering. See `legacy/README.md` for the archive inventory.

## Reference and provenance policy

Do not create per-instance `references/` directories or duplicate source images in Layer 2. Original calligraphy images, rubbings, manuscripts, source records, rights information, and research materials belong in Layer 1. New Layer-2 instances link to Layer-1 evidence through stable source IDs and repository-relative paths or public URLs, with source role, rights/license, retrieval date, and SHA-256 where available.

## Score representation

Each instance declares its notation-system identifier and version. Machine-readable JSON is canonical; PDF/SVG/PNG/JPG are derived presentations, not independent sources of truth. Layer-3 geometry, trajectories, brush realization and generated artwork do not belong here.

## Migration policy

CWSR v1.2.1 is the active score schema. v1.2.0 is retired from active authoring. Historical v1.2.0 files are preserved under `legacy/cwsr_v1_2_0_scenarios/`. Li Bai-specific examples are archived and are not approved as canonical or source-authoritative references.
