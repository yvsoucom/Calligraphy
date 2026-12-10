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

## Score symbol generation

- `score_symbol.py` generates the Wang Xizhi 24-character 快雪時晴帖 CWSR symbol-score example.
- Its JSON output is canonical; its PDF is a synchronized human-readable view.
- Run from the repository root:

    python -m layer1_intelligence.notation_authoring.score_symbol

- Optional arguments: `--input`, `--symbols`, `--output-dir`, and `--output-stem`. The PDF renderer requires ReportLab.

## General score authoring

- `score_authoring.py` is the general reference-based authoring workflow.
- Its default inputs are both references in `layer2_notation/notation_instance/shu_dao_score/raw_shu_dao_score1/`: `shu_dao_score.json` (machine-readable raw score) and `shu_dao_score.pdf` (visual reference).
- It creates a separate working package under `layer2_notation/notation_instance/shu_dao_score/authored_shu_dao_score1/`, with a JSON provenance package and a PDF review copy. It does not overwrite the raw references.
- The raw JSON is preserved in the authored package with SHA-256 provenance. The PDF is recorded and hashed as a visual reference; the script checks that it exists but does not parse or certify its contents.
- Source annotations remain `UNREVIEWED` until compared with the PDF and reviewed. Historical attribution, stroke order, structure, line layout, rhythm, and performance claims must not be treated as validated merely because they appear in the raw JSON.

Run from the repository root:

    python -m layer1_intelligence.notation_authoring.score_authoring

Optional arguments: `--source-json`, `--source-pdf`, `--output-dir`, and `--output-stem`. Both workflows require ReportLab for PDF generation.

## Supporting resources and extraction

- `raw_score_gen/` — image-based raw stroke extraction utilities used as an input to score authoring.
- `rawscoregen.py` — the Layer-1 orchestration entry point for reference-image extraction and score-authoring workflows. Their output is preliminary extracted data, not validated notation or historically authoritative stroke transcription.
- `reference_data/` and `reference_resources/` are intended locations for authoring references when those directories are present in the repository.
