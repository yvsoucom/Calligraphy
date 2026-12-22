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

## Legacy production path

The older notation.json, taxonomy/taxonomy.json and taxonomy/symbols.json resources remain in the legacy production path pending coordinated migration of scores, schemas, authoring, renderers, validators and consumers. They are intentionally not deleted by the taxonomy packaging update.

## Character notation records

- schemas/cwsr-character-notation-record.schema.json defines the structure-first, sequence-second character record.
- validation/character_record.py checks cross-field invariants that JSON Schema cannot express, including event coverage, component membership and component-local order relative to the authoritative whole-character sequence.
- Layer 2 records symbolic stroke identity and evidence only; geometry and physical brush trajectories remain outside this character record.
