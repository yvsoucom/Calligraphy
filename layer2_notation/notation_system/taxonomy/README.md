# CWSR Taxonomy and Symbols

This directory contains the controlled classification vocabulary and semantic symbol registry for the Calligraphy Writing Score Representation (CWSR).

## Files

- `taxonomy.json` — five scripts, five composition levels, three dimensions, stroke-family index, multi-scale structure/rhythm/performance vocabularies, and evidence policy.
- `symbols.json` — stable semantic IDs, display glyphs, scopes, and score syntax.

## Five composition levels

1. Stroke — 笔画
2. Character — 字法
3. Line — 行气
4. Page — 章法
5. Whole work — 全篇章法

Structure (结构), rhythm (节奏), and performance (表现) apply at every level. The line-level concept 行气 concerns the flow and relations within a line; page-level 章法 concerns the arrangement of lines, columns, blank space, and overall page composition.

## Multi-scale taxonomy

- **Character:** component topology, proportion, center axis, opening/closure, white-space distribution, density, balance, stroke grouping, local rhythm, brush gesture, and ink expression.
- **Line:** character sequence, line axis, inter-character spacing, size/orientation variation, continuity and discontinuity, grouping, pulse, tempo curve, ink sequence, and transfer of gesture.
- **Page / 章法:** column order and shape, margins, density map, blank-space network, visual center, balance, inscription/signature/seal placement, page-wide rhythm, visual route, and energy.
- **Whole work:** format, textual architecture, section sequence, opening/development/climax/resolution where appropriate, inscription relationships, macro-rhythm, expressive development, and coherence.

These are descriptive dimensions, not mandatory formulas. A work may not exhibit every category. Interpretations should account for format, script, period, school, calligrapher, and exemplar.

## Rhythm and performance

Rhythm is modeled at all five levels: stroke, character, line, page, and whole work. Its vocabulary includes tempo, duration, accent, pause, continuity, grouping, density, momentum, cadence, suspension, and release.

Performance describes intended or inferred brush action and expression: gesture, entry, pressure intention, speed intention, brush orientation, turning, lifting, connection, ink condition, and expressive quality. Terms such as pressure and speed are qualitative unless an instance explicitly supplies measured values and units. Layer 2 is not a device-control protocol; Layer 3 interprets scores into execution.

## Symbol policy

Machine data must use stable symbol IDs; glyphs are visual renderings only. A symbol/event must carry a hierarchy scope and target unit where relevant. Glyph reuse is permitted only when IDs/categories disambiguate the meaning. Symbols do not imply fixed duration, force, speed, or coordinates.

Grouping and line-boundary marks are editorial score notation. They must not be mistaken for historical manuscript layout unless verified from the source. Numeric parameters are optional instance-level values with units, provenance, and uncertainty.

## Five script profiles

The `scripts/` directory contains separate qualitative profiles for kaishu, xingshu, caoshu, lishu, and zhuanshu. Shared stroke families are cross-script indexes only. Specific forms and performance conventions require exemplar evidence; large-seal and small-seal traditions must remain distinguishable.

## Status and versioning

- Taxonomy: **0.3.0**, provisional.
- Symbol registry: **0.2.0**, provisional.
- CWSR notation system: **0.2.0**.

These are working definitions, not formally registered or expert-validated releases. Existing notation instances must retain the notation-system version against which they were authored.
