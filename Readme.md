# CWSR — Calligraphy Writing Score Representation

**A Computational Notation Framework for Representing, Analyzing, and Reconstructing Calligraphic Writing Processes**

Copyright © 2026 Lican Huang  
License: MIT

## Overview

Calligraphy Writing Score Representation (CWSR) represents calligraphy as both a structured visual work and a temporal performance process. It describes not only the appearance of written characters, but also how strokes, characters, lines and compositions unfold through gesture, rhythm and expression.

CWSR develops the score-mediated relationship among calligraphy, music and performance into a five-level notation model and a Layer-3 interpretation prototype.

## Three interacting dimensions

- **Structure:** what is written and how strokes, characters, lines, pages and whole works are organized.
- **Rhythm:** duration, pace, acceleration, deceleration, pauses, continuity and temporal grouping.
- **Performance:** brush gesture, entry, pressure intention, turning, lifting, ink behavior and artistic expression.

## Five-level hierarchy

1. **Stroke — 笔画:** stroke form, entry, movement, turning, pressure intention and ending.
2. **Character — 字法:** stroke order, structure, proportion, balance, spacing and intra-character rhythm.
3. **Line — 行气:** relationships among successive characters, continuity, spacing and line rhythm.
4. **Page — 章法:** relationships among lines, margins, density, blank space and page-wide visual movement.
5. **Whole work — 全篇章法:** overall artistic arc, opening, development, climax, resolution, inscription, signature and seals.

The five-script scope includes 楷书、行书、草书、隶书、篆书. Shared stroke families provide a common index; script-specific forms and execution rules require their own evidence and validation.

## Three-layer architecture

The implementation packages are named `layer1_intelligence/`, `layer2_notation/`, and `layer3_implementation/` to make each layer's role explicit. Raw/source score files live under `layer2_notation/notation_instance/raw_score/`; score-extraction utilities and authoring workflows, including `rawscoregen.py`, belong under `layer1_intelligence/notation_authoring/`. Shu Dao score artifacts are organized under `layer2_notation/notation_instance/shu_dao_score/`.

- **Layer 1 — Intelligence:** one `layer1_intelligence/` package for dialogue capture, evidence-backed knowledge, notation-system development, notation authoring, and documentation. Notation-system development evolves the notation language; notation authoring uses an adopted version to create concrete scores and instances.
- **Layer 2 — Notation (`layer2_notation/`):** define symbols, grammar and human-readable scores. Coordinates and device calibration are not mandatory.
- **Layer 3 — Interpretation and implementation (`layer3_implementation/`):** interpret scores with domain knowledge, infer explicitly unspecified details, generate detailed performance instances, and realize brush/stroke behavior through `layer3_implementation/real_calligraphy/`.

The same score may admit multiple valid performances, just as musicians interpret the same musical score differently. Each performance retains the same score identity and constraints, while a performer profile changes permitted dimensions such as tempo, dynamics, gesture and ink semantics. Inferred details carry provenance and confidence; missing knowledge is reported rather than fabricated.

## Master-based calligraphy learning

The main project direction is to learn calligraphy from famous masters and authentic, well-documented works, then write arbitrary new text in a selected learned style. The system should study varied exemplars, derive evidence-backed knowledge of strokes, character construction, rhythm and composition, practise on diverse material, and generalize to unseen text—analogous to human learning. It must not merely convert one fixed text across five scripts or claim to reproduce a master's actual hand.

The initial study directions include 顏真卿 and 歐陽詢 for 楷書, 王羲之 for 行書, 懷素 and 張旭 for 草書, 何紹基 and Han stele exemplars for 隸書, and 鄧石如 for 篆書. Master-specific profiles remain distinct; one artist is not treated as representative of an entire script.

The detailed phased roadmap, corpus policy, training/evaluation progression and acceptance criteria are in `layer1_intelligence/docs/calligraphy_learning_roadmap.md`.

The first master-specific pilot is 顏真卿楷書. Its multi-work source manifest, provenance/rights records and download helper are in `layer1_intelligence/notation_authoring/reference_source/yan_zhenqing_training/`. This is currently a curated starter source set, not a trained or validated model; the roadmap defines the held-out unseen-text evaluation.

## First beginner teaching-score deliverable: Li Bai's 《静夜思》 in Kaishu

The first complete teaching-score example is Li Bai's 《静夜思》 (Jìng Yè Sī), authored in beginner 楷书 (Kaishu) using the CWSR structure/rhythm/performance model. It contains 20 characters in four five-character verses. Its proposed one-page vertical layout is an editorial teaching choice, not a historical manuscript reconstruction.

The Layer-2 score history is retained in these versioned instances:

- Initial teaching instance: `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_v0.1.json`
- Expanded machine-score drafts: `libai_jingyesi_kaishu_machine_score_v0.4.json`
- Current human-readable symbolic score: `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.5.json`

The v0.5 JSON is authoritative. It deliberately leaves character-specific stroke order and per-stroke assignments pending source-based verification and does not place geometry or grids in Layer 2. The general-purpose `tools/render_cwsr_score.py` compiles CWSR scores for arbitrary works and scripts into a hierarchical PDF event score: whole-work begin, page begin, line begin, character begin, one row per stroke, character end, explicit inter-character gaps, line end, inter-line gaps, page end and whole-work end. Rhythm and performance are displayed at each level; unspecified values remain explicitly unspecified.

Generate the human-readable PDF directly from the JSON:

```bash
python -m pip install reportlab
python -m tools.render_cwsr_score --score layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.5.json --output layer2_notation/notation_instance/output/scores/libai_jingyesi_kaishu_symbolic_score_v0.5.pdf
```

The default output is `layer2_notation/notation_instance/output/scores/libai_jingyesi_kaishu_symbolic_score_v0.5.pdf`. The PDF is a synchronized presentation artifact; regenerate it after every score revision. The focused renderer tests are in `tests/test_cwsr_score_renderer.py`.

## Historical case study: 《快雪時晴帖》

Wang Xizhi's traditionally attributed 快雪時晴帖 remains an important historical 行楷/行書 source-witness study and one sample for learning and evaluating the Wang Xizhi style profile. The National Palace Museum catalogue records 24 main-text characters and the separate four-character inscription 山陰張侯. This work is no longer the fixed text to be recreated in all five scripts. The other masters' works are independent learning exemplars, not alternate versions of 快雪時晴帖.

Load the benchmark and build the five score drafts:

    from benchmarks.kuai_xue_shi_qing import (
        load_benchmark, build_five_script_scores
    )

    benchmark = load_benchmark()
    scores = build_five_script_scores(benchmark)
    for script, score in scores.items():
        print(script, score["score_id"], score["validation_status"])

Benchmark source record:
https://digitalarchive.npm.gov.tw/Collection/Detail/19?dep=P

Academic source:
https://www.npm.gov.tw/NewChineseArtDownload.ashx?bid=3770

The benchmark data lives in `benchmarks/kuai_xue_shi_qing.json`.

## Historical authored notation study: 《快雪時晴帖》

The first authored Layer-2 instance is stored in `layer2_notation/notation_instance/instances/kuai_xue_shi_qing_master.json`. It fixes the 24-character main text, character order, separate four-character inscription, and one-page scope. Editorial phrase groups are not treated as the historical lineation; the four-line count is confirmed by the catalogue, while exact character-to-line breaks remain to be transcribed from the reference image.

Five script-specific page-instance drafts are stored alongside it:

- `kuai_xue_shi_qing_kaishu.json`
- `kuai_xue_shi_qing_xingshu.json`
- `kuai_xue_shi_qing_caoshu.json`
- `kuai_xue_shi_qing_lishu.json`
- `kuai_xue_shi_qing_zhuanshu.json`

Each instance references the master text and preserves the separate inscription. These are authored notation drafts, not finished stroke scores or historical reconstructions. Stroke-level forms, character construction, lineation, page layout, rhythm and brush performance remain explicitly marked for evidence-backed authoring.

## Script-specific reference catalog

Initial institutional reference sources for 楷書、行書、草書、隸書、篆書 are catalogued in `layer1_intelligence/knowledge/script_reference_catalog.json`. The catalog identifies exemplar works and the scope each source can support. It is a research index, not yet a validated character/stroke library: each character form and stroke sequence must still be transcribed and checked against the selected exemplar.

## Historical 24-character symbolic score: 《快雪時晴帖》

The first CWSR symbolic score is stored at `layer2_notation/notation_instance/scores/kuai_xue_shi_qing_xingshu_symbol_score.json`. It records the 24-character main text in order, keeps the four-character inscription `山陰張侯` separate, and provides a compact symbol legend plus provisional phrase-level rhythm cues.

**Important:** the six phrase groups are editorial reading groups, not the historical line breaks. The source is confirmed as four lines, but exact character-to-line mapping and character-specific stroke sequences remain pending transcription and review against the reference image. The phrase rhythm is an interpretation proposal, not a claim about Wang Xizhi's actual timing or brush actions. Empty stroke sequences are deliberate: the score does not invent historical stroke evidence.

Render the score as SVG (standard library only), or export PDF/PNG/JPG with the optional `cairosvg` package (and `Pillow` for JPG):

    python -m tools.render_symbol_score --formats svg pdf png
    python -m tools.render_symbol_score --formats svg jpg

The default output directory is `layer2_notation/notation_instance/output/scores`. The renderer lays out the six editorial phrase groups for readability and labels them explicitly; this is a notation study sheet, not a reconstruction of the original page layout.

Score data: `layer2_notation/notation_instance/scores/kuai_xue_shi_qing_xingshu_symbol_score.json`  
Renderer: `tools/render_symbol_score.py`

## Quick start: generate performance variants

    from layer3_implementation.interpretation import (
        interpret_score, generate_performance_variants
    )

    score = {
        "score_id": "dragon-kaishu-study-01",
        "notation_version": "0.2.0",
        "script": "kaishu",
        "hierarchy_level": "character",
        "content": "龍",
        "constraints": {"preserve_character": True},
        "events": [
            {"symbol": "↓", "beats": 0.5},
            {"action": "move", "symbol": "→", "beats": 1.0},
            {"symbol": "↑", "beats": 0.25}
        ]
    }

    performance = interpret_score(score, performer_profile="restrained")
    variants = generate_performance_variants(score)

The initial profiles are restrained, expressive and free_flowing. They are illustrative computational styles, not replicas of historical calligraphers. The bundled knowledge rules are provisional and generic; they are intended to be replaced or extended by evidence-backed Layer-1 knowledge.

## Existing geometry compiler

Compile the supplied geometry-based character example:

    python -m layer3_implementation.cli examples/notation/shi_kaishu.source.json -o examples/notation/shi_kaishu.machine.json

This compiler expands supplied stroke paths into ordered machine instructions, normalized and pixel coordinates, pressure/speed samples, brush settings, provenance and limitations. It is distinct from the symbolic score interpreter.

## Tests

    python -m unittest discover -s tests -v

## Publication

Lican Huang. *Shu Dao: A Calligraphy Score Framework Linking Calligraphy, Music, and Performance.* arXiv:2606.00001, 2026.

https://arxiv.org/abs/2606.00001

## License and author

MIT. See LICENSE.

**Lican Huang**


## Layer 1 package

All Layer-1 documentation and executable intelligence live in one package:

- `layer1_intelligence/docs/` — architecture notes and the consolidated research dialogue log.
- `layer1_intelligence/dialogue/` — SQLite dialogue store, CLI, JSONL import/export, and schema.
- `layer1_intelligence/knowledge/` — conservative knowledge extraction and evidence-based retrieval.
- `layer1_intelligence/notation_system_develop/` — research and evolution of notation specifications, vocabularies, grammars, and validation criteria; `score_symbolic/` develops compact symbolic representations and score-rendering conventions.
- `layer1_intelligence/notation_authoring/` — authoring and validation of concrete notation scores and instances against a specified notation-system version.

Run the Layer-1 tests with:

    python -m unittest discover -s tests -p "test_layer1_dialogue_store.py" -v
    python -m unittest discover -s tests -p "test_layer1_knowledge_agents.py" -v

CLI example: `python -m layer1_intelligence.dialogue.cli search-dialogue "notation"`.
The SQLite database defaults to `data/layer1_intelligence/knowledge.sqlite3` and remains local/ignored. The committed JSONL file is an explicit seed/archive, not automatic ChatGPT capture.

## CWSR human score output

CWSR machine-readable JSON is the authoritative score. The human PDF is compiled from that JSON as a symbol-first, music-score-like notation with separate structure, rhythm and performance lanes. Canonical glyph IDs live in `layer2_notation/notation_system/taxonomy/symbols.json`; the Draft 2020-12 score schema is `layer2_notation/notation_system/schemas/cwsr-score.schema.json`. Unknown, unspecified and unverified information remain distinct rather than being filled in by the renderer.


A second generic example, `practice_tiandixuanhuang_lishu_symbolic_score_v0.1.json`, exercises the same notation with a non-poem Lishu practice text, so the compiler is not tied to the initial Li Bai Kaishu example.
