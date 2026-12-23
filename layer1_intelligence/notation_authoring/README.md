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

Do not use these modules for new work. New CWSR v1.2.1 documents must use `general_cwsr_composer.py`.

## Historical and current human-readable notation rendering

Notation-document renderers belong to Layer 1 because they produce human-readable representations of authored notation, not physical calligraphy. The rendering implementations are organized under `rendering/`:

The PDF entry point supports three input generations: archived pre-v1.0.0 scores, forward-only v1.0.0 instances, and canonical CWSR v1.2.1 instances. The v1.2.1 path compiles the `work.pages[].lines[].characters[]` hierarchy and resolves concept glyphs from the manifest-loaded domain taxonomies.

- `rendering/pdf/cwsr_score_renderer.py` dispatches active v1.2.1 instances to `rendering/pdf/cwsr_score_renderer_v1_2_1.py`. Its v1.0.0 compatibility branch imports `rendering/pdf/legacy/cwsr_score_renderer_v1.py`; this is historical only. Pre-v1.0.0 rendering remains in the dispatcher as a compatibility fallback and is not a current notation contract.
- `rendering/svg/symbol_score_renderer.py` renders the legacy symbolic-score layout to SVG and can optionally export PDF, PNG, or JPG.
- `legacy/score_symbol.py` contains a score-specific PDF authoring layout for its own historical CWSR draft format.
- `legacy/score_json/` contains the archived Shu Dao JSON score generator and character-template loader. Compatibility re-exports remain under `score_json/`.

The canonical JSON notation instance remains authoritative. Store a generated PDF/SVG counterpart with its Layer-2 notation instance, preserving the source score ID/version and renderer provenance. The v1.2.1 PDF is one integrated recursive view: WORK → PAGE → LINE → character-aligned multi-row table. Each character occurrence occupies exactly one column; CHARACTER, RHYTHM, PERFORMANCE and one or more STRUCTURE rows align beneath those same columns. Additional items create additional rows, not additional character columns. The taxonomy/provenance key is supporting legend material, not a separate score view. Example commands from the repository root:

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


## CWSR v1.2.1 Li Bai text-request regression driver

- `libai_jingyesi_v1_2_1_scenarios.py` is a thin regression-test driver, not a score generator or authoring engine.
- It accepts only human-readable `.txt` request files and loops over exactly three checked-in requests:
  1. `examples/requests/libai_jingyesi_quiet_studio.txt`
  2. `examples/requests/libai_jingyesi_rhythm_authored.txt`
  3. `examples/requests/libai_jingyesi_full_performance.txt`
- Each request declares its own `scenario:` value. The driver parses that file with `load_text_request`, verifies the expected scenario, and calls `compose_score` exactly once for that file. The general composer owns all WORK/RHYTHM/PERFORMANCE score construction and validation; the driver contains no poem text, taxonomy concept IDs, or scenario annotation logic.
- One request produces one Layer-2 JSON score. Run from the repository root:

    PYTHONPATH=. python -m layer1_intelligence.notation_authoring.libai_jingyesi_v1_2_1_scenarios

- These remain regression examples for the general composer. New user works should be authored through `general_cwsr_composer.py`, not by adding poem-specific branches to this driver.

## General-purpose CWSR v1.2.1 composer — implemented

The required authoring system is a reusable notation composer, analogous to a musician composing a score from an idea and musical knowledge. Its inputs include user text/work content, script, optional style/calligrapher/exemplar, composition preferences, optional rhythm/performance intentions, and source/evidence constraints.

The general pipeline must parse the user's text, resolve script and style independently, retrieve applicable Layer-1 knowledge, compose the most detailed knowledge-supported WORK/RHYTHM/PERFORMANCE notation, preserve provenance and uncertainty, validate against the manifest-pinned CWSR v1.2.1 contract, and serialize the canonical Layer-2 instance.

The same engine must handle different texts, scripts and styles without editing its source code. If character or stroke knowledge is missing, it must report the gap or leave that level unresolved rather than inventing a sequence or physical execution. Layer 3 remains responsible for implementation-specific geometry and realization.

**Implemented entry point:** general_cwsr_composer.py is the reusable CWSR v1.2.1 authoring pipeline. It accepts arbitrary user text, a script profile, optional style/exemplar, composition preferences, and optional explicitly authored RHYTHM/PERFORMANCE objects. It preserves supplied line breaks and punctuation, creates work/page/line/character nodes, pins loaded taxonomy versions, validates the result against both the JSON Schema and semantic contract, and writes canonical JSON plus an optional knowledge-coverage report.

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

Knowledge retrieval is conservative: the selected script's institutional reference-catalog entries and matching style/exemplar references are reported as contextual evidence; matching character records are reported as review candidates, not automatically treated as verified facts. The first implementation deliberately emits character-level scores and does not synthesize stroke sequences or geometry from ambiguous records. A human-reviewed knowledge resolver is still required before stroke plans can be emitted. Script and style are separate inputs; style/exemplar intent is preserved in work information attributes. RHYTHM/PERFORMANCE can be supplied as explicit canonical v1.2.1 objects and are not inferred from text. The three Li Bai examples now call this common composer for their shared text structure and remain scenario-specific regression fixtures.

Tests are in tests/test_general_cwsr_composer.py. Superseded authoring utilities are preserved under [legacy/](legacy/README.md), outside the active authoring path. See [the general-purpose authoring architecture decision](../docs/research_decisions/2026-12-22-general-purpose-cwsr-authoring-composer-design.md) for design, boundaries and remaining work.


## Human-readable CWSR request files and scenario selection

The general composer accepts a JSON request or a human-readable `.txt` request. For new scenario-based authoring, prefer one text file per request. The request file itself must contain an explicit `scenario:` field; the parser extracts it into `AuthoringRequest.scenario`. The composer does not infer a scenario from prose, accept a separate scenario argument, or generate multiple scenarios in one call.

Supported scenario values are:

- `quiet_studio`
- `rhythm_authored`
- `full_performance`

Each call processes exactly one request and returns one score:

```python
request = load_text_request(description_path)
score, report = compose_score(request)
```

The three Li Bai example requests are stored separately under `examples/requests/`:

- `libai_jingyesi_quiet_studio.txt`
- `libai_jingyesi_rhythm_authored.txt`
- `libai_jingyesi_full_performance.txt`

Run one request at a time from the repository root:

```bash
PYTHONPATH=. python -m layer1_intelligence.notation_authoring.general_cwsr_composer \
  --request layer1_intelligence/notation_authoring/examples/requests/libai_jingyesi_quiet_studio.txt \
  --output score.json --coverage-report coverage.json
```

JSON requests remain supported for compatibility, but they must now also include a valid `scenario` field. Missing or unsupported scenarios fail validation; there is no silent default. Scenario annotations are authored at their applicable work, line, or character scopes and remain qualitative/semantic where evidence does not support physical execution details. The three existing JSON scenario examples remain unchanged as reference artifacts. The poem-specific fixture generator is retained pending a complete active-branch consumer audit; it is not the general authoring interface.
