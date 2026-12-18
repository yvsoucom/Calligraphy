# Calligraphy: three-layer prototype

This repository is the first domain-specific experimental implementation in the broader UNH-AGI direction. Calligraphy is the current test domain; this does not imply that a future general Layer 1 must be calligraphy-specific.

## Layer responsibilities

- **Layer 1 — Intelligence:** the `layer1_intelligence/` package coordinates dialogue, evidence-backed knowledge, notation-system development, and notation authoring. `dialogue/` preserves research exchanges; `knowledge/` extracts and retrieves evidence; `notation_system_develop/` researches and evolves notation specifications and contains `score_symbolic/` for symbolic vocabulary/score-rendering development; `notation_authoring/` creates concrete notation artifacts that conform to a selected specification and contains score-extraction utilities/reference materials; `docs/` preserves architecture and research history.
- **Layer 2 — Notation:** define the human-readable score vocabulary and score instances. The notation definition in `layer2_notation/notation_system/notation.json`, raw/source score data in `layer2_notation/notation_instance/raw_score/`, authored scores in `layer2_notation/notation_instance/scores/`, and notation instances in `layer2_notation/notation_instance/instances/` represent structure, rhythm and performance at five levels: stroke (笔画), character (字法), line (行气), page (章法), and whole work (全篇章法). Generated score-sheet files are written to `layer2_notation/notation_instance/output/scores/`. Coordinates and device calibration are not mandatory.
- **Layer 3 — Interpretation and implementation:** consume Layer-1 knowledge and Layer-2 scores; resolve underspecified details; generate one or more machine-level performance instances. Layer 3 does not silently rewrite the source score or claim inferred details are historical facts.

  The reusable brush-action, stroke-physics, character-rendering and SVG-rendering package is `layer3_implementation/real_calligraphy/`. It is the concrete rendering/simulation backend called by Layer-3 workflows; it does not own notation definitions or authored scores.

## Five-level CWSR structure

| Level | Chinese term | Main concern |
|---|---|---|
| Stroke | 笔画 | Stroke form, entry, movement, turning, pressure intention and ending |
| Character | 字法 | Stroke order, structure, proportion, balance and intra-character rhythm |
| Line | 行气 | Character sequence, continuity, spacing and line rhythm |
| Page | 章法 | Relationships among lines, margins, density, blank space and page-wide movement |
| Whole work | 全篇章法 | Overall artistic arc, opening, development, climax, resolution, inscription and seals |

Each level has three interacting dimensions: **structure** (what is written and how parts relate), **rhythm** (duration, pace, acceleration, deceleration, pause and continuity), and **performance** (gesture, brush action, dynamics, ink intention and expression).

The score symbols in `layer2_notation/notation_system/notation.json` express semantic intentions, not physical measurements. For example, ↓ indicates pressure intention, → continuity, ↗ acceleration, ∥ a held pause and ↑ lift.

## Layer-3 interpretation pipeline

1. **Score interpretation:** validate the script and hierarchy, parse symbolic events, and preserve score identity and constraints.
2. **Knowledge-assisted resolution:** query the read-only knowledge adapter. Explicit score values take precedence; omitted values may be inferred from available rules.
3. **Performer interpretation:** apply a performer profile to vary tempo, dynamics, gesture and ink semantics without changing the score's required content or constraints.
4. **Performance instance generation:** emit ordered events, timing, inference records, provenance, unresolved fields and a reproducibility hash.
5. **Simulation and evaluation (next implementation stage):** map semantic actions to brush trajectories, geometry, ink behavior and rendering, then evaluate score fidelity and calligraphic plausibility.

The bundled knowledge and performer profiles are provisional/illustrative. They are scaffolding for the adapter and variation mechanism, not expert-validated descriptions of the five scripts or historical calligraphers. Missing rules remain unresolved and are reported. The current interpreter does not generate geometry.

## Generate multiple performances from one score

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

    one_performance = interpret_score(score, performer_profile="restrained")
    variants = generate_performance_variants(score)

All variants retain the same source score ID and score hash, while receiving distinct performance IDs. The same score/profile/knowledge/tempo combination produces a deterministic result. Inferred values are marked in each event with their knowledge status, confidence and source records.

Three initial computational profiles are provided: restrained, expressive and free_flowing. They are illustrative controls, not imitations of named artists.

## Geometry compiler

The existing geometry compiler remains available:

    python -m layer3_implementation.cli layer2_notation/notation_instance/examples/notation/shi_kaishu.source.json -o layer2_notation/notation_instance/examples/notation/shi_kaishu.machine.json

It compiles supplied stroke paths into normalized and pixel coordinates, pressure/speed samples, brush settings, provenance and limitations. It does not infer authentic geometry from a symbolic score or an image.

## Script coverage

The notation indexes 楷书、行书、草书、隶书、篆书. Shared stroke families are a cross-script index only. Script-specific variants and rules must be supported by evidence or expert review and retain provenance.

## Tests

    python -m unittest discover -s tests -v

## Current boundaries

- Knowledge retrieval is currently a local adapter over a supplied dictionary; Layer-1 integration is an extension point.
- Bundled action defaults are generic and provisional, not historically authoritative or script-specific.
- Performer profiles demonstrate controlled variation; they are not validated models of real calligraphers.
- Semantic timing and brush intentions are not yet physical simulation. Geometry, ink dynamics, rendering and device calibration remain separate implementation stages.
- Different performances may vary only within the score's constraints; source score content and constraints are retained unchanged.


## Layer 1 implementation layout

The sole Layer-1 implementation package is `layer1_intelligence/`:

- `layer1_intelligence/docs/` — architecture documentation and curated dialogue history.
- `layer1_intelligence/dialogue/` — persistent dialogue records, CLI, schema, and JSONL import/export.
- `layer1_intelligence/knowledge/` — knowledge extraction and evidence retrieval.
- `layer1_intelligence/notation_system_develop/` — research, design, comparison, validation criteria, and version evolution for notation systems.
- `layer1_intelligence/notation_authoring/` — creation and editing of concrete notation scores and instances against an adopted notation-system version.

The modules preserve source IDs, provenance, privacy, and validation status. Extracted candidates remain unverified until explicit review. The local SQLite database is not committed and does not imply automatic access to ChatGPT conversations.
