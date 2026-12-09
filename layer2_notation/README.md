# Layer 2 — Notation

Layer 2 owns the canonical notation definition and authored notation artifacts used by the Calligraphy project.

## Contents

- `notation.json` — notation vocabulary and structural definition.
- `raw_score/` — source/raw score data used as input to notation authoring and downstream processing.
- `scores/` — symbolic calligraphy scores authored with the notation system.
- `instances/` — concrete, versioned notation instances, including page and script-specific drafts.
- `output/scores/` — generated renderings of scores (SVG, PDF, PNG, JPG). This directory is created by the renderer when needed and generated files are not canonical score sources.

## Boundaries

Layer 1 (`layer1_intelligence/`) researches and evolves notation systems and provides notation-authoring workflows. The resulting canonical specification and authored notation data live here in Layer 2. Layer 3 (`layer3_implementation/`) interprets these artifacts and produces machine-oriented performance instances; it must not silently modify the source notation.

Keep authored source JSON separate from generated visual output. Preserve notation-system identifiers/versions, provenance, and validation status in each authored artifact.
