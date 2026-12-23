Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Research Decision — Beginner Kaishu Foundation and Li Bai's 《静夜思》

**Date:** 2026-12-12  
**Branch:** `research/three-layer-agi`  
**Status:** Accepted direction; initial artifacts are drafts requiring expert review.

## User decision

Begin the Calligraphy project with the ordinary knowledge and learning progression used by a human beginner, rather than beginning with imitation of a famous calligrapher's personal style.

The first script is **楷书 (Kaishu)**. The first complete example is Li Bai's **《静夜思》 (Jìng Yè Sī, “Thoughts on a Quiet Night”)**.

## Knowledge progression

1. Tools, posture and brush holding.
2. Brush method: 起笔、行笔、收笔、提按、转折、提笔.
3. Stroke families, variants and character-specific stroke order.
4. Character structure: components, proportion, center of gravity, spacing, density and balance.
5. Line composition: 行气, sequence, spacing, alignment and phrase rhythm.
6. Page composition: 章法, format, margins, columns, visual flow and white space.
7. Whole-work composition: opening, development, emphasis, resolution, inscription and seals where applicable.
8. Rhythm and performance: duration, pace, pauses, continuity, brush gesture, pressure intention, lifting, turning and ink behavior.

All five levels (stroke, character, line, page and whole work) should support three dimensions: structure, rhythm and performance.

## Evidence base

The first knowledge baseline draws on:
- PRC Ministry of Education's 中小学书法教育指导纲要 for beginner learning progression, brush basics, stroke methods, character structure, rhythm and general stroke-order guidance.
- Smithsonian National Museum of Asian Art for Kaishu and the 永字八法 teaching framework.
- Taiwan Ministry of Education for general stroke-order rules and character-specific variation.
- Peking University Library's report on 朱天曙's lecture for 用笔、结构、章法 and analysis of 行气、字距、布白.
- Asian Art Museum for the character-square concept, stroke order and five-script context.

URLs are recorded in `layer1_intelligence/notation_system_develop/knowledge/kaishu_beginner_knowledge_v1.json`.

## First score

The initial 《静夜思》 score draft contains 20 characters in four five-character poetic verses. It proposes a one-page, four-column vertical Kaishu teaching layout, with right-to-left column order and top-to-bottom writing.

The layout and the poem's expressive arc are editorial teaching choices, not claims about a historical manuscript or Li Bai's own calligraphy.

Character-specific stroke sequences and detailed structure annotations are deliberately marked untranscribed/pending until verified against standard references. Static images must not be used to invent historical brush dynamics.

## Layer boundaries

- Layer 1 researches, cites, compares and improves reusable calligraphy knowledge and notation definitions.
- Layer 2 stores the human-readable CWSR notation and the concrete 《静夜思》 instance.
- Layer 3 interprets the score into timed brush actions, geometry and rendering parameters, with inferred values explicitly labeled.

## Automatic optimization rule

The agent may identify gaps, compare sources, run schema and consistency checks, and prepare improvement proposals. It may automatically correct deterministic formatting or validation errors in draft artifacts, but it must not silently promote an uncertain artistic judgment or source-dependent rule into canonical notation. Changes to the active notation grammar require versioning, validation and review.

## Initial implementation artifacts

- `layer1_intelligence/notation_system_develop/knowledge/kaishu_beginner_knowledge_v1.json`
- `layer1_intelligence/notation_system_develop/knowledge/README.md`
- `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_v0.1.json`

