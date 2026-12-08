# CWSR stroke taxonomy and execution simulation v1

Copyright (c) 2026 Lican Huang  
SPDX-License-Identifier: MIT

## Scope

This change adds an extensible stroke identity layer and a deterministic, time-ordered execution simulator. It is additive: existing notation inventory, character templates, and the existing style-aware renderer remain unchanged.

## Stroke identity versus realization

The new stroke_types/taxonomy.py module defines stable identities and aliases for basic, turning, ending, and compound strokes. Identity does not prescribe a single shape. style_realization_template() creates a separate record for each of the five script families and marks it requires_style_specific_reference until evidence is attached.

A realization should eventually contain geometry, execution annotations, evidence references, confidence, and a review decision. No realization is marked historically validated by this software release.

## Execution simulation

The new simulation/engine.py module accepts a polyline and returns ordered samples containing:

- arc-length-resampled position and normalized progress;
- simulated time and speed;
- pressure envelope;
- local tangent / brush orientation;
- variable width and approximate elliptical nib footprint;
- a simple wetness and opacity state.

progressive_frames() returns cumulative sample prefixes for later animation/rendering integration.

The model is deterministic and inspectable. It is a procedural kinematic and ink-deposition approximation, not a physical bristle, fluid, or paper-fiber solver. Style profiles are initial tunable hypotheses, not measured universal constants. Calibration requires time-series or expert-annotated reference data.

## Compatibility and next integration

The current CWSR schema and renderer remain the production path for existing documents. This module is an independent foundation and does not silently alter existing render output. A later adapter can translate normalized CWSR stroke records and performance metadata into the new execution API, followed by SVG/raster animation rendering.

## Tests

Run:

    python -m unittest tests.test_stroke_taxonomy_simulation -v
    python -m unittest discover -s tests -v

The tests check taxonomy alias resolution, unresolved evidence status, input validation, deterministic sample structure, profile separation, and progressive-frame ordering. They do not establish historical authenticity or physical accuracy.
