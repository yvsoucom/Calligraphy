# Component-aware generation: 明 (Míng)

This fixture validates a source-backed standard-script sequence for 明 and a
provisional semantic topology interpretation of its 日/月 components.

## What the preview tests

- Eight standard-script stroke identities and their order are recorded in the
  character knowledge record.
- 日 is generated as a rectangular enclosure with one internal horizontal.
- 月 is generated from a falling left boundary, a connected top/right hook,
  and two internal horizontals.
- Stroke endpoints explicitly marked as connected retain brush body width;
  generated join pads close small raster gaps at those semantic junctions.
- The renderer samples generated centerlines and constructs deterministic,
  variable-width brush footprints. It does not use reference SVG paths, MOE
  tracks, raster glyphs, grids, or author-entered coordinates.

## Evidence and limitations

The source-backed facts are the standard-script stroke count/order and the
left-to-right 日/月 component relation. The detailed role labels, topology
grammar, component proportions, endpoint-join declarations, and brush-width
profiles are project interpretations and remain provisional pending review by
a calligraphy expert.

The variable-width footprint is a visual approximation. It is not a physical
bristle model and does not claim calibrated pressure, brush angle, ink loading,
paper absorption, or historical-hand reconstruction. This preview is a
topology-constrained exploratory rendering, not an expert-validated facsimile.

The grammar currently covers only the declared 日 and 月 patterns. It must not
be generalized to other characters or scripts without corresponding semantic
and script-specific evidence. Other script sequences are not silently copied
from Kaishu.
