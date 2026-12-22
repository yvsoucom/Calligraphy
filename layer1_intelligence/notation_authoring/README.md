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


## CWSR v1.2.0 Li Bai scenario fixtures

- `libai_jingyesi_v12_scenarios.py` is a **poem-specific regression fixture generator**, not the general-purpose authoring engine. Its poem text, lineation, Kaishu selection, three scenarios, concept IDs and annotations are deliberately hard-coded to exercise the v1.2.0 schema and semantic validator.
- It generates three examples:
  1. `01_quiet_studio.json` — sequence-first, with sparse rhythm/performance annotations.
  2. `02_rhythm_authored.json` — relative duration, grouping, accents, pauses and cadence; no compulsory clock or BPM.
  3. `03_full_performance.json` — optional preparation, embodied movement, brush handling, writing, review and audience-facing presentation.
- Run from the repository root:

    PYTHONPATH=. python -m layer1_intelligence.notation_authoring.libai_jingyesi_v12_scenarios

- These fixtures remain useful regression examples. Do not extend this file into a collection of poem-specific production generators. New user works should be authored through the planned general-purpose CWSR composer.

## General-purpose CWSR v1.2.0 composer — implemented

The required authoring system is a reusable notation composer, analogous to a musician composing a score from an idea and musical knowledge. Its inputs include user text/work content, script, optional style/calligrapher/exemplar, composition preferences, optional rhythm/performance intentions, and source/evidence constraints.

The general pipeline must parse the user's text, resolve script and style independently, retrieve applicable Layer-1 knowledge, compose the most detailed knowledge-supported WORK/RHYTHM/PERFORMANCE notation, preserve provenance and uncertainty, validate against the manifest-pinned CWSR v1.2.0 contract, and serialize the canonical Layer-2 instance.

The same engine must handle different texts, scripts and styles without editing its source code. If character or stroke knowledge is missing, it must report the gap or leave that level unresolved rather than inventing a sequence or physical execution. Layer 3 remains responsible for implementation-specific geometry and realization.

**Implemented entry point:** general_cwsr_composer.py is the reusable CWSR v1.2.0 authoring pipeline. It accepts arbitrary user text, a script profile, optional style/exemplar, composition preferences, and optional explicitly authored RHYTHM/PERFORMANCE objects. It preserves supplied line breaks and punctuation, creates work/page/line/character nodes, pins loaded taxonomy versions, validates the result against both the JSON Schema and semantic contract, and writes canonical JSON plus an optional knowledge-coverage report.

Run from the repository root:

    PYTHONPATH=. python -m layer1_intelligence.notation_authoring.general_cwsr_composer --request request.json --output score.json --coverage-report coverage.json

The request JSON uses AuthoringRequest fields. For example:

    {
      "text": "春眠不觉晓，\n处处闻啼鸟。",
      "script_profile": "kaishu",
      "style": "颜体",
      "exemplar": "颜真卿《多宝塔碑》",
      "language": "zh-Hans",
      "composition": {"orientation": "vertical", "density": "open"}
    }

Knowledge retrieval is conservative: the selected script's institutional reference-catalog entries and matching style/exemplar references are reported as contextual evidence; matching character records are reported as review candidates, not automatically treated as verified facts. The first implementation deliberately emits character-level scores and does not synthesize stroke sequences or geometry from ambiguous records. A human-reviewed knowledge resolver is still required before stroke plans can be emitted. Script and style are separate inputs; style/exemplar intent is preserved in work information attributes. RHYTHM/PERFORMANCE can be supplied as explicit canonical v1.2.0 objects and are not inferred from text. The three Li Bai examples now call this common composer for their shared text structure and remain scenario-specific regression fixtures.

Tests are in tests/test_general_cwsr_composer.py. The archived v1.0.0 authoring module and legacy Shu Dao utilities retain their separate historical roles. See [the general-purpose authoring architecture decision](../docs/research_decisions/2026-12-22-general-purpose-cwsr-authoring-composer-design.md) for design, boundaries and remaining work.
