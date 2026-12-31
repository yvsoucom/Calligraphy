Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR Taxonomy

This directory contains the modular draft canonical taxonomy for one CWSR notation system. It has exactly three peer semantic domains: WORK, RHYTHM and PERFORMANCE. Canonical concept data is organized by five structural levels and those three domains.

## Entry point and organization

- `taxonomy_manifest.json` declares the three domain manifests and shared resources.
- `shared/scopes.json` defines the common five-level scope axis: stroke, character, line, page and whole work.
- `work/manifest.json`, `rhythm/manifest.json` and `performance/manifest.json` enumerate every concept partition for their respective domains.
- Every `concept_files[].path` is relative to this taxonomy root, not relative to the domain-manifest file.
- `concept_file_path_base: "taxonomy_root"` makes that path rule explicit and machine-checkable.

Canonical concept partitions follow this layout:

```text
taxonomy/
  shared/
    work/
    rhythm/
    performance/
  stroke/
    work/
    rhythm/
    performance/
  character/
    work/
    rhythm/
    performance/
  line/
    work/
    rhythm/
    performance/
  page/
    work/
    rhythm/
    performance/
  whole/
    work/
    rhythm/
    performance/
```

A concept with exactly one scope is stored under the matching level/domain directory. The scope value `whole_work` maps to directory `whole/`. A concept with more than one scope is stored exactly once under `shared/{domain}/`, retaining its complete scope array. Shared storage is not a fourth semantic domain and does not mean that a concept is applicable to every level. The loader verifies that each concept is in the partition implied by its declared scope.

## Canonical concept and symbol ownership

Each concept record owns its semantic definition, canonical domain-qualified ID, evidence, relations, review status and optional embedded symbol object. Concepts without a glyph omit `symbol`. There is no standalone canonical symbol registry, no per-domain symbol registry, no duplicated glyph inventory, no aliases and no runtime legacy-ID resolver.

Score instances reference concept IDs, not paths or copied symbol records. File organization can change without changing concept IDs. The migration preserves all 248 concept IDs and their semantic, evidence, ontology and review fields; it changes physical partitioning only.

## Current draft inventory

| Domain | Concept files | Concepts | Status |
|---|---:|---:|---|
| WORK | 14 | 179 | PROPOSED |
| RHYTHM | 6 | 37 | PROPOSED |
| PERFORMANCE | 6 | 32 | PROPOSED |
| **Total** | **26** | **248** | **PROPOSED** |

WORK partitions cover core concepts, visible stroke forms, components, character structure, line/page/whole-work composition, script-specific Kaishu stroke types, spatial geometry/grids and character-analysis models. Multi-scope WORK concepts are kept in the corresponding `shared/work/` partitions.

RHYTHM and PERFORMANCE are each distributed across the applicable level directories and their domain-specific shared partition. Their manifest entries remain authoritative for the complete file set and per-file counts.

## Five script profiles and supporting catalogues

The five profiles (楷书、行书、草书、隶书、篆书) remain supporting WORK resources under `work/script_profiles/`; they do not form additional notation domains and are not canonical concept partitions. The Kaishu stroke-type concept partition is stored at `stroke/work/stroke_types/kaishu.json`.

Script-specific component registries belong to the character WORK taxonomy under `character/work/script_catalogues/{kaishu,xingshu,caoshu,lishu,zhuanshu}/`. The GF 0014—2009 standard inventory is stored separately at `character/work/script_catalogues/gf0014/`; it is a standard-specific component inventory, not a sixth calligraphy script. All these records remain candidate research data, not automatically approved character decompositions or canonical 5×3 concepts. Their source evidence and review status must be preserved.

Script-specific stroke-realization records and exemplar character studies remain under `supporting/script_catalogues/{kaishu,xingshu,caoshu,lishu,zhuanshu}/`; they are not component registries and remain supporting script research.

Japanese Kanji and Korean Hangul resources are separated under `comparative/{japanese_kanji,korean_hangul}/`; they are comparative writing-system resources, not additional Chinese calligraphy script profiles.

Cross-script exemplar annotation batches and taxonomy migration records belong to Layer 1 research, not this Layer-2 taxonomy directory. The older monolithic `taxonomy.json`, standalone `symbols.json`, and superseded Kaishu v1.0 stroke registry are retained under `legacy/`. The Kaishu v1.0 component registry was already archived there.

`sources.json` remains the supporting WORK source register. `shared/scopes.json` remains the shared structural scope resource. Neither is a fourth domain or a concept partition.

## Loader and validation

Use `layer2_notation.notation_system.validation.taxonomy_loader` to load complete domain taxonomies. The loader reads only manifest-declared files, resolves all partition paths from the taxonomy root, checks path containment, domain ownership, canonical scope-to-directory placement, unique concept IDs and declared counts. Structural loading does not constitute expert or practitioner approval.

The taxonomy schemas mirror the five structural levels and three semantic domains under `schemas/taxonomy/{whole,page,line,character,stroke}/{work,rhythm,performance}/`. Shared contracts are in `schemas/taxonomy/shared/`. The directory `whole/` corresponds to the canonical scope value `whole_work`.

## Legacy resources

Historical flat resources are retained under `legacy/`: `taxonomy.json`, `symbols.json`, the superseded Kaishu v1.0 stroke-type registry and the earlier Kaishu v1.0 component registry. They are not canonical taxonomy inputs and are not loaded by the modular taxonomy loader. The old pre-v1.2 renderer may read `legacy/symbols.json` for historical score exports; the current v1.2.2 renderer resolves symbols from concept records.
