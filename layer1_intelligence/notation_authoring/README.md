# Notation Authoring

This package is responsible for creating, editing, organizing, and validating concrete notation artifacts using an identified notation-system version.

## Responsibilities

- Author and revise notation scores and notation instances.
- Associate each artifact with the notation-system identifier and version it follows.
- Check authored artifacts against the selected system's grammar and constraints.
- Preserve source references, provenance, editorial decisions, and validation status.
- Prepare notation artifacts for storage in Layer 2 and interpretation by Layer 3.

## Boundary

This package uses a notation system; it does not independently redefine that system. If authoring reveals a limitation, it may submit a documented proposal to `notation_system_develop/`. Any accepted system change must be versioned, and existing artifacts must retain the version against which they were authored.

## Planned interfaces

Detailed authoring models, agents, import/export workflows, and tests remain to be designed. This directory establishes the package boundary only.

## Supporting resources and extraction

- `raw_score_gen/` — image-based raw stroke extraction utilities used as an input to score authoring.
- `rawscoregen.py` — the Layer-1 orchestration entry point for reference-image extraction and score-authoring workflows. Their output is preliminary extracted data, not validated notation or historically authoritative stroke transcription.
- `reference_data/` and `reference_resources/` are intended locations for authoring references when those directories are present in the repository.
