Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Notation Instances

This directory is the active Layer-2 home for concrete notation instances and reusable scenario fixtures.

## Active structure

- `instances/` — active location for rights-cleared, provenance-reviewed notation instances. `instances/characters/` stores one canonical `cwsr.character` JSON record per exact glyph; these are reusable character knowledge instances, not score occurrences. The initial structure-only batch contains 17 candidate decompositions imported from the MIT-selected CJK Decomposition Data snapshot. No source-grounded Li Bai or Yan Zhenqing calligraphy score is published here.
- The MIT-selected CJK decomposition source snapshot remains in Layer 1 as the source for structure-only character instances. Validate and regenerate Layer-2 records with `python -m layer2_notation.notation_instance.import_character_instances`. Stroke plans must be authored from MIT/public-domain sources or explicitly supplied and attributed by a human; missing licensed data must remain unresolved rather than inferred.
- `performance_scenarios/` — reusable performance-context scenario fixtures used by the scenario tests and authoring workflow.

## Legacy archive

Superseded score artifacts, the former Li Bai 《静夜思》 experiments, the unreviewed v0.1.0 five-script exemplar draft batch, and the former Shu Dao archive are under `legacy/`. They are historical only and must not be used for new authoring or rendering. See `legacy/README.md` for the archive inventory.

## Reference and provenance policy

Do not create per-instance `references/` directories or duplicate source images in Layer 2. Original calligraphy images, rubbings, manuscripts, source records, rights information, and research materials belong in Layer 1. New Layer-2 instances link to Layer-1 evidence through stable source IDs and public URLs, with source role, license notes and the SHA-256 of the imported source snapshot where available. The importer preserves source operator tokens verbatim; it does not infer IDS mappings, component semantics, stroke order, calligraphic form, RHYTHM or PERFORMANCE.

## Score representation

Each instance declares its notation-system identifier and version. Machine-readable JSON is canonical; PDF/SVG/PNG/JPG are derived presentations, not independent sources of truth. Layer-3 geometry, trajectories, brush realization and generated artwork do not belong here.

## Migration policy

CWSR v1.2.1 is the active score schema. v1.2.0 is retired from active authoring. Historical v1.2.0 files are preserved under `legacy/cwsr_v1_2_0_scenarios/`. Li Bai-specific examples are archived and are not approved as canonical or source-authoritative references.
