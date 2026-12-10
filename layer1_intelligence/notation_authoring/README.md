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

## Score authoring

- score_authoring.py converts a provenance-bearing source score into two synchronized Layer-2 artifacts: canonical machine-readable CWSR JSON and a human-readable PDF with notation symbols.
- JSON is authoritative. PDF is a generated view for reading, review, printing, and annotation.
- The authoring tool validates character count, editorial grouping, and stable symbol IDs. Unknown stroke, line-layout, page-composition, and performance details remain explicitly untranscribed.
- Default example: the 24-character main letter text of Wang Xizhi's Kuai Xue Shi Qing Tie (快雪時晴帖). The four-character recipient inscription 山陰張侯 remains separate.

Run from the repository root:

    python -m layer1_intelligence.notation_authoring.score_authoring

Optional arguments: --input, --symbols, --output-dir, and --output-stem. The PDF renderer requires ReportLab. Both outputs are written under layer2_notation/notation_instance/scores/ by default.

## Supporting resources and extraction

- `raw_score_gen/` — image-based raw stroke extraction utilities used as an input to score authoring.
- `rawscoregen.py` — the Layer-1 orchestration entry point for reference-image extraction and score-authoring workflows. Their output is preliminary extracted data, not validated notation or historically authoritative stroke transcription.
- `reference_data/` and `reference_resources/` are intended locations for authoring references when those directories are present in the repository.
