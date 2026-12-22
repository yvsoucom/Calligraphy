# Notation Instances

This directory is the active Layer-2 home for future authored notation instances.

## Current structure

- `instances/` — active Layer-2 score instances. The `libai_jingyesi_v1.2.1_scenarios/` directory groups three independent CWSR v1.2.1 score JSONs for comparative scenario testing; each JSON remains a separate canonical instance. Add a human-readable counterpart only when generated and validated.
- `shu_dao_score/` — preserved legacy Shu Dao archive. Treat its contents as historical source/legacy material; do not silently rewrite or normalize it.

All previous non-legacy active subdirectories (character library, demonstration examples, earlier score drafts, and raw-score examples) have been removed from the working tree. They remain recoverable from Git history but are not active project instances.

## Reference and provenance policy

Do not create per-instance `references/` directories or duplicate source images in Layer 2. Original calligraphy images, rubbings, manuscripts, source records, rights information, and research materials belong in Layer 1. New Layer-2 instances must link to Layer-1 evidence through stable source IDs and repository-relative paths or public URLs, with source role, rights/license, retrieval date, and SHA-256 where available.

## Score representation

Each future instance must declare its notation-system identifier and version. Its metadata must explicitly identify the authoritative representation. If machine-readable JSON is canonical, a PDF/SVG generated from it is a derived human-readable rendering; if a human-authored document is authoritative, record that instead. Layer-3 CES and realization outputs do not belong here.


## Li Bai 《静夜思》 CWSR v1.2.1 scenario set

The three generated examples share the same four lines and all 20 character occurrences:
- `instances/libai_jingyesi_v1.2.1_scenarios/01_quiet_studio.json`
- `instances/libai_jingyesi_v1.2.1_scenarios/02_rhythm_authored.json`
- `instances/libai_jingyesi_v1.2.1_scenarios/03_full_performance.json`

They differ only in authored RHYTHM and PERFORMANCE annotations. They are synthetic design fixtures, not historical descriptions of Li Bai's own calligraphy. The v1.2.1 schema and manifest-driven semantic validator are authoritative; the older 0.3.0 performance scenario examples remain historical fixtures under their existing names and are not silently migrated.
