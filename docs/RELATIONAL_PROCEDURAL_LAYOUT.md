# Semantic relational procedural layout

The SVG renderer now consumes a separate layout plan generated from reviewed
structural relationships and semantic stroke-role labels. The layout module
does not import reference geometry, MOE tracks, SVG contours, or raster glyphs.

## Evidence precedence

1. Explicit reviewed stroke-to-component links plus a component relation.
2. Coarse spatial hints expressed in semantic stroke roles (for example,
   upper/lower/left/right).
3. A low-confidence centered fallback, explicitly marked unresolved.

A relation such as left-right is not enough to assign individual strokes to
components. The stroke records must explicitly identify their component.
Likewise, a complex single-block character is not decomposed merely because
its visual form appears to contain subregions.

## Interpretation limits

The generated regions are provisional placement hints. Their relative positions
are calculated from the ordered semantic categories actually present in the
character, rather than from a fixed character grid or a set of per-character
coordinates. They are not historical brush trajectories or expert-validated
coordinates. They improve on arbitrary
golden-angle dispersion by using semantic structure, but do not yet produce
a faithful reconstruction of 龍. Exact layout remains underdetermined where
stroke roles and component links do not contain sufficient information.

Reference SVGs and official stroke geometry remain independent evaluation
sources only. The generation layout never reads them.
