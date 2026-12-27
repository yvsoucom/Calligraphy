# Hierarchical CRS simulator

The public entry point is \`layer3_implementation.crs.realization.simulate_crs_instance\`. It accepts a parsed CRS object or a JSON path. Execution follows work → page → line → character → stroke modules. Stroke dispatch uses canonical WORK concept IDs; each of the 32 Kaishu type concepts has a dedicated function, and broad family concepts used in current compiled scores have separate explicit handlers. Unknown IDs do not fall back to generic stroke functions.

Source geometry, physics adaptation, SVG/PNG rendering and reporting are separated. Only source-linked median points are simulated. Missing geometry and unsupported IDs remain unresolved. The proposed/review-pending taxonomy status is not promoted by code dispatch. Brush parameters remain implementation-selected. The existing \`calligraphy_simulator.py\` CLI/import path remains compatible.

## Hierarchical output layout

The realization pipeline now calculates deterministic page, line and character frames before rendering. Its coordinate system is output pixels with a top-left origin and positive x/y axes. The default output profile is A4 portrait at 96 DPI; landscape, square and custom dimensions are supported through the simulator `profile={"output_page": {...}}` argument. A4 is an implementation-selected print/export default only and is never written into the source score or CRS fixture.

The page frame uses normalized margins (8% per side unless overridden). Vertical and horizontal writing modes support direction-aware line ordering and character flow. Character slots are derived from available line and character pitches; a score's optional per-character relative scale and normalized offset are applied without changing source median points. Cell overflow and cells below the configured minimum are reported in the execution report rather than silently clipped.

Jiugongge (3×3) and 9×9 guide grids can be attached to character layout context with `guide_grid` metadata. They are advisory; rendering them is opt-in via `visible: true`. They do not create, constrain or replace stroke paths. The affine geometry helpers define the character → line → page → output transform convention. Source geometry remains source-linked and is not rewritten.
