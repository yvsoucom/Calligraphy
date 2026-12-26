# Hierarchical CRS simulator

The public entry point is \`layer3_implementation.crs.realization.simulate_crs_instance\`. It accepts a parsed CRS object or a JSON path. Execution follows work → page → line → character → stroke modules. Stroke dispatch uses canonical WORK concept IDs; each of the 32 Kaishu type concepts has a dedicated function, and broad family concepts used in current compiled scores have separate explicit handlers. Unknown IDs do not fall back to generic stroke functions.

Source geometry, physics adaptation, SVG/PNG rendering and reporting are separated. Only source-linked median points are simulated. Missing geometry and unsupported IDs remain unresolved. The proposed/review-pending taxonomy status is not promoted by code dispatch. Brush parameters remain implementation-selected. The existing \`calligraphy_simulator.py\` CLI/import path remains compatible.
