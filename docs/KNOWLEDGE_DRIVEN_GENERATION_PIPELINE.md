# Knowledge-driven character generation pipeline

`real_calligraphy.generation.generate_character` is the orchestration entry
point for the current semantic-to-execution pipeline.

## Processing stages

1. Resolve a character-specific, script-matched stroke sequence from reviewed
   built-in knowledge or a source-backed knowledge provider.
2. Compile component relationships into qualitative, script-aware composition
   constraints. Missing relationships remain unresolved.
3. Simulate brush-action phases and seeded artistic rhythm from traditional
   brushwork and script knowledge.
4. Return the evidence record, semantic notation, structure decisions, and
   execution simulation together.

## Evidence and refusal policy

A standard-script sequence is never reused as an unverified running-, cursive-,
clerical-, or seal-script sequence. If no source-backed semantic sequence is
available for the requested character and script, generation stops with an
explicit blocked status. A reference SVG, raster glyph, or official stroke
outline is not silently converted into brush-action truth.

## Geometry policy

Reference geometry is excluded from this generation API. It may be compared
with a generated result by a separate evaluation workflow. A future visual
renderer may create its own procedural spatial realization from semantic
stroke types, character structure, and traditional brush-action rules; such
generated geometry must not be copied from reference contours.

## Current limits

The current output is a semantic and temporal brush-execution simulation, not
a rendered glyph image. Timing and pressure labels are qualitative engineering
abstractions, not calibrated measurements or proof of a historical master's
hand. Expert review against named calligraphic models remains necessary.
