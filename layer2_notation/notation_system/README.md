# Notation System

This directory contains the abstract, reusable CWSR notation-system definition, schemas, grammar, legends, ontology specifications, taxonomy and validation tools. Concrete notation instances belong in ../notation_instance/; reviewed releases belong in ../registered_notation/.

## CWSR taxonomy

The forward-only taxonomy draft is manifest-driven:
- taxonomy/taxonomy_manifest.json is the top-level entry point.
- taxonomy/work/manifest.json, taxonomy/rhythm/manifest.json and taxonomy/performance/manifest.json define the three peer domains.
- Shared scope definitions are stored once under taxonomy/shared/.
- WORK owns the five script profiles under taxonomy/work/script_profiles/.

A concept owns its canonical domain-qualified ID and optional embedded symbol object. Score instances reference concept IDs; renderers resolve glyph metadata from the concept. There is no standalone canonical symbol registry, duplicate symbol inventory, legacy alias table or runtime legacy-ID resolver in the target model.

The modular draft taxonomy contains 119 WORK, 37 RHYTHM and 31 PERFORMANCE concepts. All remain PROPOSED; this packaging update does not imply expert approval or completion of score migration.

## CWSR score schema versions

- `schemas/cwsr-score-v1.2.0.schema.json` is the current forward-only hierarchical score contract. Its semantic checks are implemented in `validation/score_semantic_validator.py`.
- `schemas/cwsr-domain-taxonomy.schema.json` remains active for the modular taxonomy.
- `schemas/cwsr-character-notation-record.schema.json` remains a separate active character-record contract; it is not the whole-work score schema.
- Superseded CWSR score/performance/character-composition schemas are archived under `schemas/legacy/`. They are historical references only and are not active validation targets.

The legacy directory contains the former `cwsr-score.schema.json`, score v1.0.0 and v1.1.0, performance-example schemas 0.2.0 and 0.3.0, and the standalone character-composition schema v1.0. These files were moved without changing their contents. New score instances must target v1.2.0; do not add compatibility aliases or runtime legacy-ID resolution.

## Legacy taxonomy and production resources

The older `notation.json`, `taxonomy/taxonomy.json` and `taxonomy/symbols.json` resources remain in the legacy production path pending coordinated migration of scores, authoring, renderers, validators and consumers. They are intentionally not deleted by the taxonomy packaging update.

## Character notation records

- schemas/cwsr-character-notation-record.schema.json defines the structure-first, sequence-second character record.
- validation/character_record.py checks cross-field invariants that JSON Schema cannot express, including event coverage, component membership and component-local order relative to the authoritative whole-character sequence.
- Layer 2 records symbolic stroke identity and evidence only; geometry and physical brush trajectories remain outside this character record.
