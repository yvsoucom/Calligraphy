# Procedural brush SVG renderer

`render_brush_svg(document, seed=42)` creates a deterministic SVG from semantic
stroke paths and component topology. It does not read reference SVGs, raster
glyphs, official animation tracks, or copied contours.

## Artistic brush model (v0.6)

The renderer combines four visual controls:

- **Pressure envelope:** entry taper, fuller stroke body, local width response
  around turns, and release taper. Connected topology endpoints retain body
  width where required for legibility.
- **Path-aligned ink wash:** each stroke's opacity gradient follows its own
  start-to-end direction rather than a fixed canvas diagonal.
- **Turn pooling:** local curvature maxima produce restrained, soft ink pools.
  These are visual cues for pauses and pressure gathering, not physical ink
  simulations.
- **Script-specific turn treatment:** Kaishu uses articulated square pauses;
  Xingshu uses compressed flowing turns; Caoshu uses accelerated hooked
  gestures; Lishu uses deliberate corners; Zhuanshu favors rounded continuity.

The centerline still comes from semantic topology and role constraints. The
brush footprint is generated around that line; pressure changes ribbon width,
while ink wash and local pools change optical density. Seeded micro-variation
prevents perfectly mechanical uniformity without changing the character's
topology.

## Evidence and limitations

The five turn profiles are qualitative engineering interpretations of broad
traditional brushwork principles. They are not universal rules for every
school, historical model, or individual stroke. The pressure envelope, ink
gradient, and curvature-triggered pools are visual proxies, not measured force,
ink concentration, brush moisture, paper absorption, or bristle physics.
Curvature is used only as a rendering cue; it does not establish that a
historical calligrapher paused or accumulated ink at that point.

The renderer must be calibrated against named calligraphy exemplars and expert
review before any claim of faithful historical reconstruction. Reference
geometry remains an independent evaluation source and is not used to generate
the paths.
