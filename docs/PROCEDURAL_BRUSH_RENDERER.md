# Procedural brush SVG renderer

`render_brush_svg(document, seed=42)` creates a deterministic SVG from semantic
stroke paths and component topology. It does not read reference SVGs, raster
glyphs, official animation tracks, or copied contours.

## Artistic brush model (v0.5)

The renderer now adds three coordinated visual controls:

- **Pressure envelope:** entry taper, fuller stroke body, local width response
  around turns, and release taper. Connected topology endpoints retain body
  width where required for legibility.
- **Ink wash:** a restrained per-stroke opacity gradient provides a denser
  central ink body and lighter edges. Its variation is seeded and reproducible.
- **Script-specific turn treatment:** Kaishu uses articulated square pauses;
  Xingshu uses compressed flowing turns; Caoshu uses accelerated hooked
  gestures; Lishu uses deliberate corners; Zhuanshu favors rounded continuity.

The centerline still comes from semantic topology and role constraints. The
brush footprint is generated around that line; pressure changes ribbon width,
while ink wash changes optical density. Seeded micro-variation prevents
perfectly mechanical uniformity without changing the character's topology.

## Evidence and limitations

The five turn profiles are qualitative engineering interpretations of broad
traditional brushwork principles. They are not universal rules for every
school, historical model, or individual stroke. The pressure envelope and ink
gradient are visual proxies, not measured force, ink concentration, brush
moisture, paper absorption, or bristle physics. In particular, a darker turn
or broader stroke should not be interpreted as a historical measurement.

The renderer must be calibrated against named calligraphy exemplars and expert
review before any claim of faithful historical reconstruction. Reference
geometry remains an independent evaluation source and is not used to generate
the paths.
