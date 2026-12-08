# Knowledge-driven artistic writing simulation

The execution package now exposes `simulate_artistic_writing`, a reproducible
artistic-rhythm layer on top of the semantic brush-action simulation.

## Generation principle

The input is a semantic character document: character, script, ordered semantic
strokes, optional roles, and connection intent. Traditional calligraphy knowledge
provides the qualitative preparation, entry, travel, turn, exit, pressure, and
brush-tip states. The artistic layer adds bounded, seeded variation to relative
stroke timing, with more restrained envelopes for formal scripts and wider
envelopes for gesture-driven scripts.

The engine does **not** read SVG references, raster images, measured contours,
grids, triangulations, or supplied trajectories. Reference geometry remains an
independent evaluation resource and cannot become a generation path.

## API

```python
from real_calligraphy.execution import simulate_artistic_writing
from real_calligraphy.character import analyze_character

analysis = analyze_character("龍", "kaishu", tradition="唐楷")
result = simulate_artistic_writing(
    analysis["semantic_document"],
    seed=42,
    variation=1.0,
)
```

The same input and seed produce the same action sequence. Changing the seed
changes the rhythm variation but not semantic stroke identity or stroke order.
Set `variation=0` for the nominal profile without random variation.

## Five-script scope and limitations

The variation envelopes distinguish 楷書、行書、草書、隸書、篆書 at a
coarse script-family level. They are initial engineering hypotheses informed
by the repository's traditional-knowledge catalog, not measurements of named
calligraphers. They must be reviewed against identified exemplars and qualified
calligraphy expertise before being treated as historically calibrated.

This is an **action and rhythm simulation**, not yet a pixel renderer or a
complete character-layout solver. It does not claim to generate a visually
authentic glyph. The next stage must infer character structure and brush
realization from semantic knowledge, without importing reference contours into
the generation path.

## Test

```bash
python -m unittest discover -s tests -p "test_artistic_writing.py" -v
```
