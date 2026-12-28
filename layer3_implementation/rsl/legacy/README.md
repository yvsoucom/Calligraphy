# Archived RSL experiments

This directory contains superseded Layer-3 research artifacts retained for traceability.

- `cwsr_simulator.py`: the former CWSR-shaped simulation bridge. It is superseded by `crs/realization/simulator.py`, whose public API accepts CRS instances directly.
- `schemas/implementation-instance.schema.json`: schema used by that archived bridge.
- `generated/bed_procedural_seed.svg` and `generated/bed_procedural_seed_implementation.json`: generic procedural seed output and its metadata. These are not source-traced calligraphy geometry and must not be used as a reconstruction or evidence.

These files are not imported by the current simulator or test suite. They are kept only for historical reproducibility. Do not add new dependencies on this archive.
