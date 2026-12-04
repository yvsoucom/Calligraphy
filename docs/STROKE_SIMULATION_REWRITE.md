# CWSR style-specific stroke and simulation rewrite

Copyright (c) 2024-2026 Lican Huang and Rui Huang  
Conception: Rui Huang  
Software design and implementation: Lican Huang  
SPDX-License-Identifier: MIT

## Why the previous output was wrong

The previous generator reused the same Kaishu stroke topology for all five scripts and changed only a few global rendering parameters. That is not a valid five-script notation or simulation system. The generator now refuses to silently relabel a Kaishu template as Xingshu, Caoshu, Lishu, or Zhuanshu.

## New simulation architecture

`real_calligraphy/cwsr_simulator.py` is the authoritative renderer for the new CWSR character-generation path.

1. **Notation input** — ordered stroke records, segment geometry, optional performance metadata, and explicit `connect_to_next` flags.
2. **Trajectory reconstruction** — normalized 9x9 coordinates are mapped to the rendering plane and interpolated with a cardinal/Catmull-Rom spline.
3. **Style-specific kinematics** — each script has its own pressure envelope, taper, curvature/tension, nib orientation, speed parameter, horizontal-wave treatment, and ink/dryness assumptions.
4. **Brush footprint** — tangent and nib orientation determine a variable-width footprint; the engine creates a filled outline polygon rather than drawing a constant-width centerline.
5. **Style-specific continuity** — Xingshu/Caoshu flying links are rendered only when explicitly present in notation. The renderer does not invent links from spatial proximity.
6. **Vector output** — SVG is generated from the simulated footprint; PNG conversion remains optional through CairoSVG.

## Current style hypotheses

- **Kaishu (楷书):** controlled, separated strokes; moderate pressure modulation; deliberate turns and finishes.
- **Xingshu (行书):** faster trajectory, tapered exits, and explicit optional inter-stroke links.
- **Caoshu (草书):** greater pressure range, stronger taper, more continuous trajectory, and explicit links. Structural abbreviation/merging must be encoded in the notation by an agent or expert; the renderer cannot infer authentic cursive forms from Kaishu alone.
- **Lishu (隶书):** more stable pressure, broad brush footprint, and a horizontal wave hypothesis for horizontal stroke forms.
- **Zhuanshu (篆书):** comparatively uniform width, low taper, and rounded spline turns.

These are inspectable simulation hypotheses, not claims that every historical school or individual calligrapher follows one universal rule set.

## Important source-data limitation

The uploaded project contains Kaishu character templates, but no reviewed character templates for the other four scripts. Therefore:

- Existing Kaishu templates can be rendered in Kaishu.
- A requested non-Kaishu style requires a style-specific template or `--llm` candidate generation.
- LLM output is a candidate, not verified historical calligraphy.
- The same five-style renderer does not make a glyph authentic unless its stroke topology and geometry are supported by real examples.

To build reliable style models, collect multiple reference examples per character and style, annotate stroke order/trajectory/joins, and validate on held-out calligraphers or sources. The five style profiles should then be calibrated against those observations.

## Commands

Kaishu from an existing template:

```bash
python -m agents.generate_character 永 --styles kaishu
```

Five style candidates through the configured LLM adapter:

```bash
export CWSR_LLM_BASE_URL="https://your-openai-compatible-endpoint/v1"
export CWSR_LLM_MODEL="your-model"
export CWSR_LLM_API_KEY="your-api-key"
python -m agents.generate_character 永 --styles all --llm
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

All generated candidates remain `not_validated` until reviewed against references.
