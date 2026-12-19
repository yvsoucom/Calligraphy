# Notation Authoring

This package is responsible for creating, editing, organizing, and validating concrete notation artifacts using an identified notation-system version.

## Responsibilities

- Author and revise notation scores and notation instances.
- Associate each artifact with the notation-system identifier and version it follows.
- Check authored artifacts against the selected system's grammar and constraints.
- Preserve source references, provenance, editorial decisions, rights information, and validation status.
- Prepare notation artifacts for storage in Layer 2 and interpretation by Layer 3.

## Boundary

This package uses a notation system; it does not independently redefine that system. If authoring reveals a limitation, it may submit a documented proposal to `notation_system_develop/`. Any accepted system change must be versioned, and existing artifacts must retain the version against which they were authored.

## Score symbol generation

- `score_symbol.py` generates the Wang Xizhi 24-character 快雪時晴帖 CWSR symbol-score example.
- Its JSON output is canonical; its PDF is a synchronized human-readable view.
- Run from the repository root:

    python -m layer1_intelligence.notation_authoring.score_symbol

- Optional arguments: `--input`, `--symbols`, `--output-dir`, and `--output-stem`. The PDF renderer requires ReportLab.

## General score authoring

- `score_authoring.py` authors **Wang Xizhi's 快雪時晴帖** as the example score.
- Its reference is `layer2_notation/notation_instance/shu_dao_score/raw_shu_dao_score1/shu_dao_score.json`. This file is used only to follow the established Shu Dao score schema and authoring conventions (`descriptive`, `paragraph`, `Art/Whole`, `lines`, `Zhangfa`, `sequence`, `character`, `interval`, `Structure`, `composition`, `hint`, and `strokes`). Its sample text and example-specific paper, brush, ink, rhythm, and performance values are not copied as facts.
- The authoring output is a new JSON score and a human-readable PDF in `layer2_notation/notation_instance/scores/`. The raw Shu Dao reference is never overwritten.
- The 24-character main text is authored as 快雪時晴帖. The recipient inscription 山陰張侯 is kept separate. Six editorial phrase groups are explicitly not treated as the historical lineation.
- The source is reported as four lines, but exact character-to-line mapping remains untranscribed. The JSON uses one sequence container only to satisfy the baseline data shape; it is not a historical line assignment.
- Stroke sequence, geometry, character structure, page layout, rhythm, brush, ink, and performance fields remain explicitly untranscribed until supported by source-witness evidence. Do not copy defaults from the Shu Dao sample as if they described 快雪時晴帖.

Run from the repository root:

    python -m layer1_intelligence.notation_authoring.score_authoring

Optional arguments: `--reference-json`, `--output-dir`, and `--output-stem`. ReportLab is required for PDF generation.

## Supporting resources and extraction

- `raw_score_gen/` — image-based raw stroke extraction utilities used as an input to score authoring.
- `rawscoregen.py` — the Layer-1 orchestration entry point for reference-image extraction and score-authoring workflows. Their output is preliminary extracted data, not validated notation or historically authoritative stroke transcription.
- Shared calligraphy source witnesses, rights/provenance metadata, and source-specific research assets are maintained in `layer1_intelligence/knowledge/sources/calligraphy/`, `layer1_intelligence/knowledge/reference_data/`, and other designated Layer-1 reference-data locations. Notation authoring consumes these shared Layer-1 sources rather than copying them into each Layer-2 score instance.
- Every authored Layer-2 instance should preserve source traceability in its provenance metadata: stable source ID, source role, Layer-1 relative path or public URL, rights/license, retrieval date, and checksum when available. Do not use machine-specific absolute paths.
