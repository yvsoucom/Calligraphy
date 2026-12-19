# Notation Instances

This directory contains concrete notation data authored or collected using a declared notation-system version.

## Contents

- `character_library/` — character-level notation data and reusable character examples.
- `examples/` — small illustrative source and notation examples.
- `instances/` — concrete multi-character, script-specific, or work-level notation instances.
- `raw_score/` — source/raw score data and clearly labelled legacy Shu Dao examples; see [`raw_score/README.md`](raw_score/README.md).
- `scores/` — canonical machine-readable symbolic scores and any existing human-readable renderings.
- `shu_dao_score/` — preserved legacy Shu Dao score data and associated artifacts.

## Reference-source policy

Do **not** create a per-instance `references/` directory or duplicate Layer-1 source images in Layer 2.

Original calligraphy images, rubbings, manuscripts, source records, rights information, and research materials belong in Layer 1, primarily under:

- `layer1_intelligence/knowledge/sources/calligraphy/`
- `layer1_intelligence/knowledge/reference_data/`
- `layer1_intelligence/notation_authoring/reference_data/` where the material is specific to an authoring workflow.

A Layer-2 instance records traceability in its own provenance/metadata fields. Where applicable, include a stable `source_id`, source role, canonical Layer-1 relative path or public URL, rights/license information, retrieval date, and SHA-256. Prefer stable source IDs and repository-relative paths over copied files or machine-specific absolute paths. A reference path identifies evidence; it does not mean the source image is part of the notation instance.

## Score authority and derived representations

A notation instance should declare the notation-system identifier and version it uses. The machine-readable notation is the authoritative representation when the instance explicitly declares JSON as canonical. A PDF or SVG generated from that JSON is a derived human-readable rendering and must not silently modify the source notation. If a human-authored score is the original source, record that authority explicitly rather than assuming JSON is always canonical.

Keep authored/source notation distinct from generated machine-level performance data in Layer 3. Layer-3 CES and realization outputs are not Layer-2 notation instances.
