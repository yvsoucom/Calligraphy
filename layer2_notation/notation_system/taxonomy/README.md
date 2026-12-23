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

Each concept record owns its semantic definition, canonical domain-qualified ID, evidence, relations, status and optional embedded symbol object. The `symbol` property is available uniformly to concepts in all three domains, but remains optional: add a glyph wherever it gives a clear, stable and useful notation cue; omit it for concepts that are better represented by typed values, relations, measurements, descriptive attributes or evidence records. Do not invent glyphs merely to maximize a count. There is no standalone canonical symbol registry, no per-domain symbol registry, no duplicated glyph inventory, no aliases and no runtime legacy-ID resolver.

Score instances reference concept IDs, not paths or copied symbol records. File organization can change without changing concept IDs.

## Current draft partition

| Domain | Concept files | Concepts | Status |
|---|---:|---:|---|
| WORK | 7 family partitions | 119 | PROPOSED |
| RHYTHM | 1 | 37 | PROPOSED |
| PERFORMANCE | 1 | 31 | PROPOSED |

WORK partitions are grouped by core concepts, stroke forms/visible ink, components, character structure, line composition, page composition and whole-work composition. RHYTHM and PERFORMANCE remain compact single files until independent maintenance needs justify splitting them.

## Five script profiles

The five profiles (楷书、行书、草书、隶书、篆书) are WORK profiles stored under work/script_profiles/. They do not form additional notation domains. Script-specific realization/component/exemplar catalogues elsewhere in this directory remain supporting research catalogues and are not silently promoted into the canonical concept taxonomy.

## Loader and validation

Use layer2_notation.notation_system.validation.taxonomy_loader to load complete domain taxonomies. The loader reads only manifest-declared files, checks path containment, domain ownership, unique concept IDs and declared counts. The shared taxonomy schema validates the assembled domain object; structural loading does not constitute expert or practitioner approval.

## Legacy production resources

The older `taxonomy.json` and the v0.4.0 standalone symbol registry are retained under `legacy/` for pre-v1.2.1 score reproduction only. The compatibility renderer and legacy score-symbol utility point to the archived registry. Neither the modular taxonomy loader nor the active v1.2.1 renderer loads it; new concepts own their optional glyph metadata directly.
