Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Unified Calligraphy Symbolic Score: Stroke to Whole Artwork

**Date:** 2026-12-12  
**Project:** Calligraphy  
**Branch:** `research/three-layer-agi`  
**Status:** v0.5 grammar, legend and Li Bai symbolic-score draft committed; expert review pending

## Objective

Create one hierarchical, music-score-like symbolic language for Chinese calligraphy. It must describe stroke types and execution, character structure, line rhythm, page composition (章法), and the whole artwork. Every symbol must be explained in a formal legend so that people can read and author scores and software can parse them.

## Architecture

The score has five nested levels:

| Level | Scope | What the score expresses |
|---|---|---|
| 1. Stroke — 笔画谱 | Individual stroke | Script-specific type/variant, order, entry, travel, turn, lift, finish, optional pressure/speed/ink cues |
| 2. Character — 字法谱 | One character | Stroke sequence, components, proportions, axis, center of gravity, contour, spacing, density, internal white space |
| 3. Line — 行气谱 | A line or phrase | Character sequence, spacing, alignment, grouping, continuity, pace, pauses, emphasis, visual flow |
| 4. Page — 章法谱 | Whole page | Column order and direction, margins, column spacing, scale, white-space fields, balance, visual center, page-wide movement |
| 5. Whole artwork — 全篇谱 | Complete work | Materials and tools, opening/development/transition/resolution, visual-energy arc, ink progression, inscription/seals where relevant, final release |

Structure, rhythm, and performance are dimensions across these levels, not separate incompatible formats.

## Music-score analogy

Borrow the *organization* of music notation, not its assumptions. Useful concepts include staffs, ordered events, duration, rests, ties/continuity, grouping, tempo, dynamics, section markers, repeats/variations, and a legend. Calligraphy-specific meanings must be defined rather than assumed from music.

The score timeline can read horizontally while the resulting page is vertical. For the current Li Bai example, retain the authored vertical four-column page plan (right-to-left, top-to-bottom) while showing its temporal/performance sequence in score systems.

## Symbol inventory: categories for the first grammar

The exact glyph inventory is to be finalized in the grammar/legend implementation. Initial categories:

- **Structure:** level/staff separators, stroke-family identifiers, sequence numbers, component brackets, proportion/axis/center markers, spacing/alignment marks, column and margin guides.
- **Rhythm:** note-like durations, ties, rests, system/bar separators, tempo and pace-change marks.
- **Performance:** brush entry, press, travel, turn, lift, finish, pause, reload; pressure-intention, speed, ink-load/wetness and gesture-continuity cues.
- **Composition:** line/column grouping, emphasis, density, white-space, balance, movement direction and whole-work section marks.
- **Evidence/status:** source-observed, conventional rule, editorial prescription, simulation inference, uncertain and unspecified.

Use ordinary printable glyphs or a documented Unicode subset where possible. Every glyph also needs a stable plain-text token in JSON; do not require a special font to interpret the score.

## Mandatory symbol legend

Every symbol definition must include:

1. Glyph and stable machine token.
2. Chinese and English name.
3. Meaning and intended reading/action.
4. Applicable score level(s).
5. Dimension: structure, rhythm, performance or evidence.
6. Value/range/unit/default where applicable.
7. Reading direction, order and interaction with neighboring symbols.
8. Evidence class: conventional, observed, editorial, inferred or unknown.
9. An annotated example and constraints.

The score must point to a specific legend/grammar version. A validator must reject undefined tokens and unresolved legend references. The human score should include a concise legend and at least one worked reading example; the complete legend should also be available as a standalone reference and machine-readable data.

## Evidence and execution safeguards

- Do not treat a static image as proof of historical pressure, speed, brush angle, pen lifts or trajectory.
- Keep verified source facts, conventional teaching rules, editorial choices, simulation inferences and unknowns distinct.
- A symbol for a stroke family does not prove its exact path or order.
- Layer 2 records compact authored semantics; Layer 3 interprets these into detailed brush actions, geometry, timing and rendering.
- Performer profiles may create controlled variations, but may not violate explicit score constraints.
- Do not enable stroke-accurate machine execution until stroke order, geometry, brush calibration and page coordinates have adequate evidence and validation.

## Li Bai 《静夜思》 application

Refactor the current v0.4 baseline into this grammar across 20 character occurrences (17 unique characters), four line systems, vertical four-column page 章法, and the whole-art arc. Keep existing provisional stroke counts and component decompositions marked provisional until verified against the chosen Kaishu reference. Generate the human PDF/SVG and machine JSON from the same semantic source.

## Implementation plan

1. Specify grammar and token namespace.
2. Write the complete symbol legend with explanations and annotated examples.
3. Add version metadata and evidence/status conventions.
4. Refactor the Li Bai score at all five levels.
5. Render the music-score-like human sheet with legend callouts.
6. Validate token definitions, hierarchy, references, values and evidence status.
7. Keep unverified execution details non-executable in Layer 3.

## Status

The five-level score architecture and mandatory explanatory legend are accepted design decisions. The final symbol set, grammar/schema, refactored Li Bai JSON and regenerated PDF remain to be implemented and tested.


## User clarification and v0.5 implementation boundary

The user clarified that Layer 2 should encode traditional calligraphy knowledge—including stroke type, brush method, pressure and ink—but should not include geometry, grids, coordinates or engineering measurements. Accordingly:

- Pressure uses qualitative teaching terms such as 轻、中、重、提、按 and 提按变化, never numeric force.
- Ink uses qualitative terms such as 浓、淡、润、燥、枯 and 飞白, never chemical or numeric measurements.
- Brush-method terms include 藏锋、露锋、中锋、侧锋、回锋、出锋 and 转锋, selected only when appropriate to the particular stroke.
- Character, line, page and whole-work levels are represented through qualitative structure, 行气, 章法, 布白, rhythm and artistic organization.
- Geometry, vector paths, grids, normalized cells, coordinates and physical simulation belong to Layer 3 if required.

Implemented on the research branch:
- `layer2_notation/notation_system/legends/cwsr_calligraphy_symbol_legend_v0.5.json`
- `layer2_notation/notation_system/grammars/cwsr_calligraphy_score_grammar_v0.5.json`
- `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.5.json`

The Li Bai score retains 20 character occurrences and four line systems. Stroke-specific assignments remain unknown until character-specific verification. The new artifacts are a human symbolic notation draft, not a completed machine-motion score.
