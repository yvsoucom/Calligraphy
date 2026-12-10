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
