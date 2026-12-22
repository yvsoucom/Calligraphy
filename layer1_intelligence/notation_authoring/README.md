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

## Archived CWSR v1.0.0 migration-candidate authoring

- `cwsr_instance_authoring.py` is retained for validation and handling of the archived CWSR v1.0.0 migration candidate. It loads all three domain taxonomies from their manifests, checks domain-qualified concept references and version pins, and writes supplied legacy candidate content without inventing or rewriting semantic content.
- `build_score_instance()` and the `--draft` CLI create an archived v1.0.0 migration candidate from explicitly authored work metadata and `systems[].characters[]`. This is not the active v1.2.0 authoring path.
- Run from the repository root:

    python -m layer1_intelligence.notation_authoring.cwsr_instance_authoring --draft <authored-content.json> --output <score-v1.0.0.json>
    python -m layer1_intelligence.notation_authoring.cwsr_instance_authoring --score <score-v1.0.0.json>
    python -m layer1_intelligence.notation_authoring.cwsr_instance_authoring --score <score-v1.0.0.json> --output <validated-score.json>

- The old `score_symbol.py` remains a legacy v0.x authoring utility. It consumes the historical standalone symbol registry and must not be used to create CWSR v1.0.0 instances. The v1.0.0 path has no standalone symbol legend or runtime legacy-ID resolver.

## Historical and current human-readable notation rendering

Notation-document renderers belong to Layer 1 because they produce human-readable representations of authored notation, not physical calligraphy. The rendering implementations are organized under `rendering/`:

The existing generic PDF/SVG renderer paths described below support legacy and v1.0.0-era score formats. The new CWSR v1.2.0 Li Bai scenario author currently generates and validates canonical JSON instances; a v1.2.0-specific human-readable renderer integration has not yet been implemented.

- `rendering/pdf/cwsr_score_renderer.py` dispatches forward-only v1.0.0 instances to `rendering/pdf/cwsr_score_renderer_v1.py`. The v1 renderer validates the instance and resolves optional glyphs from the embedded `symbol` object of each referenced taxonomy concept. It does not load `symbols.json` or translate legacy IDs.
- The original renderer path remains available for archived pre-v1.0.0 scores; that legacy path is not the v1 notation contract.
- `rendering/svg/symbol_score_renderer.py` renders the legacy symbolic-score layout to SVG and can optionally export PDF, PNG, or JPG.
- `score_symbol.py` also contains a score-specific PDF authoring layout for its own CWSR draft format.

The canonical JSON notation instance remains authoritative. Store a generated PDF/SVG counterpart with its Layer-2 notation instance, preserving the source score ID/version and renderer provenance. Example commands from the repository root:

```bash
python -m layer1_intelligence.notation_authoring.rendering.pdf.cwsr_score_renderer \
  --score <layer2-instance>/score.json \
  --output <layer2-instance>/score.pdf

python -m layer1_intelligence.notation_authoring.rendering.svg.symbol_score_renderer \
  --score <layer2-instance>/score.json \
  --formats svg
```

The generic PDF renderer requires ReportLab and configured CJK/symbol fonts. When `--output-dir` is omitted, the symbolic SVG renderer writes beside the source score JSON in its Layer-2 instance directory. Optional PDF/PNG/JPG conversion in the symbolic SVG renderer requires CairoSVG; JPG additionally requires Pillow.

## General score authoring

- `score_authoring.py` is retained only as a legacy-format authoring utility; it does not define the new CWSR instance structure.
- Its reference is `layer2_notation/notation_instance/shu_dao_score/raw_shu_dao_score1/shu_dao_score.json`. This file is used only to follow the established Shu Dao score schema and authoring conventions (`descriptive`, `paragraph`, `Art/Whole`, `lines`, `Zhangfa`, `sequence`, `character`, `interval`, `Structure`, `composition`, `hint`, and `strokes`). Its sample text and example-specific paper, brush, ink, rhythm, and performance values are not copied as facts.
- This script is retained as a legacy Shu Dao-format authoring utility. Its output is directed to `layer2_notation/notation_instance/shu_dao_score/legacy_authored_scores/`, not the new instance area. The raw Shu Dao reference is never overwritten. Generated legacy-format output remains inside the Shu Dao archive.
- The 24-character 快雪時晴帖 draft is an archival example only. The recipient inscription 山陰張侯 is kept separate. Six editorial phrase groups are explicitly not treated as the historical lineation.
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


## CWSR v1.2.0 Li Bai scenario authoring

- `libai_jingyesi_v12_scenarios.py` is the active v1.2.0 example author. It generates three independent score instances from one shared four-line, 20-character text structure:
  1. `01_quiet_studio.json` — sequence-first, with sparse rhythm/performance annotations.
  2. `02_rhythm_authored.json` — relative duration, grouping, accents, pauses and cadence; no compulsory clock or BPM.
  3. `03_full_performance.json` — optional preparation, embodied movement, brush handling, writing, review and audience-facing presentation.
- Run from the repository root:

    PYTHONPATH=. python -m layer1_intelligence.notation_authoring.libai_jingyesi_v12_scenarios

  Use `--output-dir` to choose another output directory.
- Output defaults to `layer2_notation/notation_instance/instances/libai_jingyesi_v1.2.0_scenarios/`. Each JSON file is a separate canonical CWSR v1.2.0 score instance.
- The builder reads current taxonomy version pins and verifies required concept IDs and their declared scopes. Generated examples are explicitly authored synthetic fixtures and require `allow_proposed=True` during semantic validation while the taxonomy remains PROPOSED.
- No stroke plan, stroke geometry, physical brush trajectory, measured force, or undocumented historical performance is fabricated. The Layer-2 score records symbolic structure and authored semantic intentions; physical realization remains Layer 3.
- `cwsr_instance_authoring.py` is retained only for validating the archived v1.0.0 migration candidate against `schemas/legacy/cwsr-score-v1.0.0.schema.json`. It is not the active v1.2.0 authoring path.
