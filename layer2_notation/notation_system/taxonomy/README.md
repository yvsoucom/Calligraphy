Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR Taxonomy

This directory contains the modular draft canonical taxonomy for one CWSR notation system. The taxonomy has three peer semantic domains: WORK, RHYTHM and PERFORMANCE.

## Entry point and organization

- taxonomy_manifest.json declares the three domain manifests and shared resources.
- shared/scopes.json defines the common scope axis once: stroke, character, line, page and whole work.
- work/manifest.json declares WORK concept partitions and the five script profiles.
- rhythm/manifest.json declares RHYTHM concepts.
- performance/manifest.json declares PERFORMANCE concepts.

Each domain remains one logical taxonomy even when concepts are distributed across files. Its manifest is authoritative for the complete file set. A single partition is not a complete domain taxonomy.

## Concept and symbol ownership

Each concept record owns its semantic definition, canonical domain-qualified ID, evidence, relations, status and optional embedded symbol object. Concepts without a glyph omit symbol. There is no standalone canonical symbol registry, no per-domain symbol registry, no duplicated glyph inventory, no aliases and no runtime legacy-ID resolver.

Score instances reference concept IDs, not paths or copied symbol records. File organization can change without changing concept IDs.

## Current draft partition

| Domain | Concept files | Concepts | Status |
|---|---:|---:|---|
| WORK | 10 concept files | 179 | PROPOSED |
| RHYTHM | 1 | 37 | PROPOSED |
| PERFORMANCE | 1 | 31 | PROPOSED |

WORK concept files cover core concepts, stroke forms/visible ink, components, character structure, line composition, page composition, whole-work composition, script-specific Kaishu stroke types, spatial geometry/grids, and character-analysis models. The WORK manifest is authoritative for the complete file list and counts. The analysis-model partition provides reusable WORK analysis-model concepts; it does not classify individual characters or approve any decomposition. Decomposition node types are defined by the Character schema. RHYTHM and PERFORMANCE remain compact single files until independent maintenance needs justify splitting them.

## Five script profiles

The five profiles (楷书、行书、草书、隶书、篆书) are WORK profiles stored under work/script_profiles/. They do not form additional notation domains. Script-specific realization/component/exemplar catalogues elsewhere in this directory remain supporting research catalogues and are not silently promoted into the canonical concept taxonomy.

## Loader and validation

Use layer2_notation.notation_system.validation.taxonomy_loader to load complete domain taxonomies. The loader reads only manifest-declared files, checks path containment, domain ownership, unique concept IDs and declared counts. The shared taxonomy schema validates the assembled domain object; structural loading does not constitute expert or practitioner approval.

## Legacy production resources

The older taxonomy.json and symbols.json files remain legacy production resources until the coordinated score/schema/authoring/renderer migration is completed. They are not part of the modular draft taxonomy and are not loaded by the modular taxonomy loader.


## Schema organization

Taxonomy data remains organized by its three peer semantic domains. The schema architecture mirrors the five structural levels and three domains under `schemas/taxonomy/`:

- `schemas/taxonomy/{whole,page,line,character,stroke}/{work,rhythm,performance}/` contains fifteen level/domain-specific concept validators.
- `schemas/taxonomy/shared/cwsr-taxonomy-concept.schema.json` defines the shared portable concept record.
- `schemas/taxonomy/shared/cwsr-domain-taxonomy.schema.json` defines the domain-level taxonomy document envelope.

The five levels map to the canonical scope values `stroke`, `character`, `line`, `page` and `whole_work` (the directory name `whole` represents the `whole_work` scope). A concept whose declared scope includes multiple levels is validated against each applicable level/domain schema. The canonical concept record remains stored once in its existing domain partition; this schema organization does not duplicate or relocate taxonomy data or change concept IDs.
