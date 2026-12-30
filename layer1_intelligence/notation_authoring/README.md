Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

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

## Legacy authoring archive

Superseded or example-specific authoring utilities have been moved to `legacy/` and are retained for reproducibility, not as active authoring interfaces. See [legacy/README.md](legacy/README.md) for the inventory and rationale.

- `legacy/cwsr_instance_authoring.py` — archived CWSR v1.0.0 migration-candidate validator/builder; its schema is under `schemas/legacy/`.
- `legacy/score_symbol.py` — old symbolic-score utility dependent on the retired standalone `symbols.json` registry.
- `legacy/score_authoring.py` — Wang Xizhi 快雪時晴帖 authoring in the historical Shu Dao JSON format.
- `legacy/rawscoregen.py` and `legacy/raw_score_gen/` — preliminary image-extraction/orchestration workflow. Extracted candidates are not validated notation or historically authoritative transcription.

Do not use these modules for new work. New CWSR v1.2.2 documents must use `general_cwsr_composer.py`.

## Historical and current human-readable notation rendering

Notation-document renderers belong to Layer 1 because they produce human-readable representations of authored notation, not physical calligraphy. The rendering implementations are organized under `rendering/`:

The PDF renderer now supports three distinct input generations: archived pre-v1.0.0 scores, forward-only v1.0.0 instances, and canonical CWSR v1.2.1 instances. The v1.2.1 path compiles the `work.pages[].lines[].characters[]` hierarchy and resolves concept glyphs from the manifest-loaded domain taxonomies.

- `rendering/pdf/cwsr_score_renderer.py` dispatches v1.2.1 instances to `rendering/pdf/cwsr_score_renderer_v1_2_1.py` and v1.0.0 instances to `rendering/pdf/cwsr_score_renderer_v1.py`. Both current paths resolve optional glyphs from taxonomy concepts and do not load the retired standalone symbol registry.
- The original renderer path remains available for archived pre-v1.0.0 scores and reads the archived `taxonomy/legacy/symbols.json` registry; that legacy path is not the v1.2.2 notation contract.
- `rendering/svg/symbol_score_renderer.py` renders the legacy symbolic-score layout to SVG and can optionally export PDF, PNG, or JPG.
- `legacy/score_symbol.py` contains a score-specific PDF authoring layout for its own historical CWSR draft format.
- `legacy/score_json/` contains the archived Shu Dao JSON score generator and character-template loader. Compatibility re-exports remain under `score_json/`.

The canonical JSON notation instance remains authoritative. Store a generated PDF/SVG counterpart with its Layer-2 notation instance, preserving the source score ID/version and renderer provenance. The v1.2.1 PDF contains synchronized page-overview, multi-character line-score and stroke-by-stroke views. The detailed view has exactly one row per stroke, with separate Structure/WORK, RHYTHM and PERFORMANCE columns, scope-labelled work/page/line/character context, and compact evidence/authorship. A taxonomy/provenance key follows the table. Example commands from the repository root:

```bash
python -m layer1_intelligence.notation_authoring.rendering.pdf.cwsr_score_renderer \
  --score <layer2-instance>/score.json \
  --output <layer2-instance>/score.pdf

python -m layer1_intelligence.notation_authoring.rendering.svg.symbol_score_renderer \
  --score <layer2-instance>/score.json \
  --formats svg
```

The generic PDF renderer requires ReportLab and configured CJK/symbol fonts. When `--output-dir` is omitted, the symbolic SVG renderer writes beside the source score JSON in its Layer-2 instance directory. Optional PDF/PNG/JPG conversion in the symbolic SVG renderer requires CairoSVG; JPG additionally requires Pillow.

## Supporting resources and extraction

- `legacy/raw_score_gen/` — image-based raw stroke extraction utilities retained for historical reproduction.
- `legacy/rawscoregen.py` — the archived orchestration entry point for reference-image extraction and old score-authoring workflows. Their output is preliminary extracted data, not validated notation or historically authoritative stroke transcription.
- Shared calligraphy source witnesses, rights/provenance metadata, and source-specific research assets are maintained in `layer1_intelligence/knowledge/sources/calligraphy/`, `layer1_intelligence/knowledge/reference_data/`, and other designated Layer-1 reference-data locations. Notation authoring consumes these shared Layer-1 sources rather than copying them into each Layer-2 score instance.
- Every authored Layer-2 instance should preserve source traceability in its provenance metadata: stable source ID, source role, Layer-1 relative path or public URL, rights/license, retrieval date, and checksum when available. Do not use machine-specific absolute paths.


## Archived Li Bai 《静夜思》 experiments

Superseded Li Bai JSON requests and scenario/test fixtures are archived under `legacy/` for historical inspection and reproducibility. The single explicitly selected UTF-8 request `requests/libai_jingyesi_kaishu.txt` remains active only as the input to the dedicated regeneration workflow; it is ordinary text passed to the general composer, not a poem-specific composer mode. Do not import archived fixture generators or use archived artifacts as evidence for stroke order, style, rhythm, or performance.

## General-purpose CWSR v1.2.1 composer

The composer is a reusable authoring engine, not a collection of work-specific templates. Its public natural-language entry point is `compose(text: str)`. A UTF-8 request file is read as text and passed to the same entry point as an in-memory brief.

### Human request format

The shortest valid request file is simply the work text:

```text
一
二
三
```

The composer applies the documented generic default script (Kaishu). No scenario is required. It does not invent RHYTHM or PERFORMANCE annotations.

When a work needs additional direction, add a short prose brief followed by `---TEXT---` and the work text. Optional labelled details include `Title:`, `Creator:`, `Language:`, `Script:`, `Style:`, `Exemplar:`, `Mode:`, `Score ID:`, and `Score Version:`. Optional multiline sections include `Authoring intent:`, `Composition:`, `Rhythm:`, `Performance:`, and `Evidence limits:`. Omit every field that is not relevant. For example:

```text
Please prepare a source-transcription study. The line break is editorial,
not a claim about the source object's physical layout.
Title: Yan Family Temple Stele — opening excerpt
Creator: Yan Zhenqing (traditional attribution; transmission caveats apply)
Script: Kaishu
Evidence limits: Do not infer historical brush events, rhythm, pressure,
speed, trajectory, or calligrapher-specific stroke order from text alone.
---TEXT---
唐故通議大夫行薛王友柱國贈秘書少監國子祭酒
太子少保顏君廟碑銘并序
```

The free prose is retained as authoring intent. Explicit script names may be inferred from the brief; if omitted, Kaishu is used and reported as a default. Scenario/mode is optional metadata only: it never triggers a hidden artistic template. Optional `Composition:`, `Rhythm:`, and `Performance:` sections accept ordinary human prose and are preserved as requested intent in the score. They are not misrepresented as canonical taxonomy annotations or verified historical facts; conversion into WORK/RHYTHM/PERFORMANCE notation requires explicit authoring or reviewed evidence.

### Command line

Run from the repository root:

```bash
PYTHONPATH=. python -m layer1_intelligence.notation_authoring.general_cwsr_composer \
  --request layer1_intelligence/notation_authoring/requests/minimal_text_only.txt \
  --output score.json
```

The legacy structured JSON request loader remains available for compatibility, but new human-authored requests should use plain UTF-8 text. The parser records whether the script was explicit, inferred from the brief, or defaulted. Missing optional fields remain omitted rather than being populated with invented values.

### Evidence and validation

The composer pins the loaded WORK/RHYTHM/PERFORMANCE taxonomy versions, preserves provenance and uncertainty, builds the whole-work/page/line/character/optional-stroke hierarchy, and validates the score against the JSON Schema and semantic contract. Knowledge candidates are not automatically promoted to verified facts. A genuinely unresolved required stroke sequence must not be fabricated or silently omitted. Candidate/verified sequence status remains subject to the explicit review policy and schema/validator support.

General composer tests are in `layer1_intelligence/notation_authoring/tests/test_general_cwsr_composer.py`. Superseded utilities remain under [legacy/](legacy/README.md). See [the general-purpose authoring architecture decision](../docs/research_decisions/2026-12-22-general-purpose-cwsr-authoring-composer-design.md) for the broader architecture.

## Request-driven authoring

The general composer accepts user-provided text and a declared script profile, optional style/exemplar, composition preferences, and explicit evidence-backed annotations. Regression tests should use neutral synthetic inputs or independently source-verified reference works. Example-specific requests belong in `legacy/` unless they are explicitly approved, provenance-checked active examples.
