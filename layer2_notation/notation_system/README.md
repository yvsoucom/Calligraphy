# Notation System

This directory contains the abstract, reusable notation-system definition: symbols, vocabulary, grammar, structural levels, rhythm/performance semantics, constraints, and version information.

- `notation.json` is the current canonical working specification moved from the former Layer-2 root.
- Research and proposed changes are developed in Layer 1.
- This working definition is not automatically a formally registered release.
- Concrete scores and works belong in `../notation_instance/`.
- Reviewed, validated, frozen releases belong in `../registered_notation/`.

A notation instance should identify the notation-system name and version it conforms to. Do not silently change the interpretation of previously authored instances when this working specification evolves.

## Taxonomy and symbol registry

The controlled CWSR classification and symbol vocabulary are maintained in [`taxonomy/`](taxonomy/): `taxonomy.json` defines the calligraphy taxonomy and `symbols.json` defines stable semantic symbol IDs and their display glyphs. These registries are provisional and versioned independently. The legacy `visual_symbols` field in `notation.json` remains temporarily for compatibility.

## Character notation records

- [schemas/cwsr-character-notation-record.schema.json](schemas/cwsr-character-notation-record.schema.json) defines the structure-first, sequence-second character record.
- [validation/character_record.py](validation/character_record.py) checks cross-field invariants that JSON Schema cannot express, including event coverage, component membership, and component-local order relative to the authoritative whole-character sequence.
- The global sequence may interleave events from different components. Component order is a consistency view, not a recipe for concatenating components.
- Layer 2 records symbolic stroke identity and evidence only; geometry and physical brush trajectories remain outside this character record.
