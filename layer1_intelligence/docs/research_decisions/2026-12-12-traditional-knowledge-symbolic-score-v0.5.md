Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Traditional-Knowledge Symbolic Score v0.5



## 2026-12-12 — Traditional-Knowledge Symbolic Score, Without Geometry or Grids

**User clarification:** Develop the five-level music-score-like calligraphy notation, but describe stroke qualities and brush/ink practice using standard calligraphy knowledge—especially ink and pressure—and exclude geometry, grids and coordinate engineering from Layer 2. Save this discussion.

### Accepted design boundary

- [ACCEPTED] Layer 2 is a human-readable notation of calligraphy knowledge and practice, not a geometric drawing specification.
- [ACCEPTED] Stroke notation includes traditional stroke families/variants and, where appropriate, 起笔、行笔、收笔, 藏锋、露锋、中锋、侧锋、回锋、出锋、转锋, and 提按.
- [ACCEPTED] Pressure is qualitative: 轻、中、重 and transitions such as 提按变化. Do not encode numeric force or pressure curves in Layer 2.
- [ACCEPTED] Ink is described with traditional qualitative terms such as 浓、淡、润、燥、枯 and 飞白. Do not encode chemical concentration or numeric water ratios.
- [ACCEPTED] Character structure uses components, topology, balance and qualitative spacing; line notation uses 行气, rhythm, pauses and continuity; page notation uses 章法, reading order, columns, margins and 布白; whole-work notation expresses materials, ink progression and artistic organization.
- [ACCEPTED] Do not require grids, normalized character cells, coordinates, vector paths, pixel measurements or geometric stroke traces in Layer 2.
- [ACCEPTED] Such geometry and physical simulation details belong to Layer 3, if/when a machine implementation needs them.
- [ACCEPTED] The symbol legend must explain every glyph/token, its traditional meaning, scope, usage constraints and evidence status.
- [ACCEPTED] Do not assign a brush method, pressure pattern or ink effect to an individual stroke unless supported by standard teaching knowledge and character-specific review. Unknown assignments remain unknown.

### Implemented artifacts

- Symbol legend: `layer2_notation/notation_system/legends/cwsr_calligraphy_symbol_legend_v0.5.json`
- Grammar: `layer2_notation/notation_system/grammars/cwsr_calligraphy_score_grammar_v0.5.json`
- Li Bai 《静夜思》 symbolic score: `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.5.json`

The v0.5 score preserves the 20 character occurrences and four poem-line systems. Individual stroke order/type/method assignments remain untranscribed where not verified. The score is not yet a stroke-executable machine trajectory.

### Evidence and interpretation

The symbol vocabulary is based on conventional calligraphy teaching concepts and the project's identified references. The presence of a term in the legend does not mean it applies to every stroke. The score must distinguish standard teaching knowledge, direct source observation, editorial choices, simulation inference and unknown information.

### Next work

Review the legend with a qualified Kaishu teacher; verify stroke order and variants character by character; then author specific stroke symbols only where supported. Render a human score sheet with symbol explanations from the same JSON source and add schema validation/tests for token resolution and the no-geometry Layer-2 boundary.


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
