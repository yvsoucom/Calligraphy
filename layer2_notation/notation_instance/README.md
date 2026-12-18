# Notation Instances

This directory contains concrete data authored or collected using a notation system. The existing Layer-2 content has been moved here without changing its data.

- `character_library/` — character-level notation data.
- `examples/` — small authored/source examples.
- `instances/` — concrete multi-character, script-specific or work-level notation instances.
- `raw_score/` — source/raw score data and clearly labelled legacy Shu Dao examples; see [`raw_score/README.md`](raw_score/README.md).
- scores/ — canonical machine-readable symbolic scores and their human-readable PDF renderings. JSON is authoritative; PDF is a synchronized presentation artifact.
- `shu_dao_score/` — Shu Dao score data and associated artifacts.

A notation instance should declare the notation-system identifier and version it uses. Keep authored/source notation distinct from generated machine-level performance data in Layer 3. Generated PDFs/SVGs are renderings, not substitutes for their canonical JSON source.
