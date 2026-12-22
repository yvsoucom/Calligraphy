# Notation Instances

This directory contains the active Layer-2 notation instances plus explicitly identified historical fixture collections.

## Active structure

- `instances/libai_jingyesi_v1.2.1_scenarios/` — three canonical CWSR v1.2.1 Li Bai 《静夜思》 scenario JSON instances. The scenarios share the same four-line, 20-character structure and differ only in explicitly authored RHYTHM/PERFORMANCE content. They contain no fabricated gap relations.
- `performance_scenarios/` — historical synthetic 0.3.0-draft design fixtures. Their schema is archived under `notation_system/schemas/legacy/`; the complete unittest suite retains them only as legacy regression inputs. They are not consumed by the general composer and are not active CWSR v1.2.1 instances. A future cleanup should move them under `legacy/` and update the test path atomically.

## Legacy archive

Superseded score artifacts, the unreviewed v0.1.0 five-script exemplar draft batch, and the former Shu Dao archive are under `legacy/`. They are historical only and must not be used for new authoring or rendering. See `legacy/README.md` for the archive inventory.

## Reference and provenance policy

Do not create per-instance `references/` directories or duplicate source images in Layer 2. Original calligraphy images, rubbings, manuscripts, source records, rights information, and research materials belong in Layer 1. New Layer-2 instances link to Layer-1 evidence through stable source IDs and repository-relative paths or public URLs, with source role, rights/license, retrieval date, and SHA-256 where available.

## Score representation

Each instance declares its notation-system identifier and version. Machine-readable JSON is canonical; PDF/SVG/PNG/JPG are derived presentations, not independent sources of truth. Layer-3 geometry, trajectories, brush realization and generated artwork do not belong here.

## Migration policy

CWSR v1.2.1 is the active score schema. v1.2.0 is retired from active authoring. Historical v1.2.0 files are preserved under `legacy/cwsr_v1_2_0_scenarios/`; migrated v1.2.1 JSONs preserve source content and provenance and do not invent spatial or temporal relations.
