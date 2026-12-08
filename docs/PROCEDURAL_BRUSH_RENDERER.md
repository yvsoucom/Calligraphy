# Procedural brush SVG renderer (prototype)

`render_brush_svg(document, seed=42)` creates an SVG of brush marks from
semantic stroke types. It does not read SVG references, raster glyphs, official
stroke tracks, or copied contours.

The renderer creates a new spatial realization using stroke gesture families,
script-level qualitative brush profiles, and a deterministic organic
dispersion heuristic. It does not require author-supplied coordinates or a
character grid.

## Important limitation

A semantic stroke sequence records stroke identity and order, but it does not
by itself specify the exact location and relation of every stroke. The current
placement heuristic therefore creates an exploratory brush-mark study, not a
faithful or necessarily legible reconstruction of the requested character.
It must not be described as an expert calligraphy reproduction.

The next renderer revision should replace generic dispersion with a
character-specific relational layout solver based on reviewed component and
stroke-role annotations, while continuing to generate all spatial paths
independently of reference geometry.
