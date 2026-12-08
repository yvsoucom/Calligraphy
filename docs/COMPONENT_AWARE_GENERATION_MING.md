# Component-aware semantic generation: 明

## Why the first rendering was rejected

The first component-aware SVG placed eight isolated generic gesture templates
in two broad regions. It did not encode how the strokes form the 日 enclosure
or the hooked enclosure of 月. Correct component order by itself was therefore
not sufficient to produce a recognizable 明.

## Semantic record

The standard Kaishu record contains eight ordered strokes, grouped into four
strokes for 日 and four for 月. The left-right component relation and standard
stroke sequence are source-backed. Fine-grained structural roles and the
component topology labels are project annotations and remain subject to
calligraphy-expert review.

The component records now declare structural patterns:
- 日: rectangular enclosure with a left boundary, upper-right turning stroke,
  interior horizontal, and lower closing horizontal.
- 月: slanting left boundary, upper-right hooked enclosure, and two interior
  horizontal strokes.

These labels describe topological relationships, not source paths or points.

## Topology-constrained layout

The layout compiler translates component order and stroke roles into generated
component-relative path constraints. The renderer transforms those normalized
constraints into fresh SVG paths and applies qualitative brush width and style
variation.

The 日 solver ensures that the first vertical and upper-right turn share the
upper-left boundary, and that the lower horizontal connects the left and right
boundaries. The 月 solver creates an inward hook and positions the two internal
horizontals within its enclosure.

No MOE track, SVG reference, raster glyph, or exemplar contour is used to
generate these paths. Reference material remains independent evaluation
evidence.

## Limitations

This is a topology-constrained exploratory rendering, not yet a validated
reconstruction of a calligrapher's handwritten 明. The component proportions,
stroke curvature, pressure, tip angle, brush loading, and script-specific
artistic variation are still qualitative. The topology patterns require
review by calligraphy experts and evaluation against independent references.

The implementation currently covers these two declared component patterns
for the Kaishu 明 example. It does not imply that the same stroke sequence or
topology can be reused for Xingshu, Caoshu, Lishu, or Zhuanshu. Those scripts
remain blocked until script-specific semantic evidence is available.
