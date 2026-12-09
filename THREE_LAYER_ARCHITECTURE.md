# Calligraphy: three-layer prototype

This repository is the first domain-specific experimental implementation in the broader UNH-AGI direction. Calligraphy is the current test domain; this does not imply that a future general Layer 1 must be calligraphy-specific.

## Layer responsibilities

- **Layer 1 — Intelligence:** dialogue records, knowledge extraction, evidence retrieval, and future research/notation agents that discover, compare and validate calligraphic knowledge.
- **Layer 2 — Notation:** `domains/calligraphy/layer2/notation.json` defines a human-readable score vocabulary. It represents structure, rhythm and performance across five levels: stroke (笔画), character (字法), line (行气), page (章法), and whole work (全篇章法). It does not require coordinates, numeric pressure curves or device calibration.
- **Layer 3 — Interpreter/engine:** interprets symbolic scores into machine-level timed events and, where geometry is supplied, brush trajectories and rendering instructions.

## CWSR's five-level structure

| Level | Chinese term | Main concern |
|---|---|---|
| Stroke | 笔画 | Stroke form, entry, movement, turning, pressure intention and ending |
| Character | 字法 | Stroke order, structure, proportion, balance and intra-character rhythm |
| Line | 行气 | Character sequence, continuity, spacing and line rhythm |
| Page | 章法 | Relationships among lines, margins, density, blank space and page-wide movement |
| Whole work | 全篇章法 | Overall artistic arc, opening, development, climax, resolution, inscription and seals |

Each level can carry three interacting dimensions:

1. **Structure:** what is written and how its parts relate.
2. **Rhythm:** duration, pace, acceleration, deceleration, pause, continuity and grouping.
3. **Performance:** gesture, brush action, dynamics, ink intention and expression.

The visual symbol legend in `notation.json` is a first formalized vocabulary. For example, `↓` indicates pressure intention, `→` continuity, `↗` acceleration, `∥` a held pause and `↑` lift. These are score semantics, not physical measurements.

## Compile a machine notation instance

From the repository root:

```bash
python -m domains.calligraphy.layer3.cli examples/notation/shi_kaishu.source.json -o examples/notation/shi_kaishu.machine.json
```

This geometry compiler expands supplied stroke paths into ordered machine instructions, normalized and pixel coordinates, pressure/speed samples, brush settings, provenance and limitations.

## Compile a symbolic performance score

Layer 2 can specify rhythm without geometry. Layer 3 converts relative beats into a timed, hardware-neutral event sequence:

```python
from domains.calligraphy.layer3.performance import compile_performance

score = {
    "scope": "character",
    "events": [
        {"action": "press", "symbol": "↓", "beats": 0.5, "dynamics": "heavy"},
        {"action": "move", "symbol": "→", "beats": 1.0, "pace": "moderate"},
        {"action": "pause", "symbol": "∥", "beats": 0.5},
        {"action": "lift", "symbol": "↑", "beats": 0.25}
    ]
}
machine_performance = compile_performance(score, tempo_bpm=60)
```

The result contains event order, relative beats, start/end times, semantic dynamics and expression intentions. A device adapter may later map these intentions to calibrated pressure, velocity, ink and brush trajectories.

## Script coverage

The notation indexes five scripts—楷书、行书、草书、隶书、篆书—with shared stroke families as a cross-script vocabulary. This does **not** assume identical stroke forms or execution rules across scripts. Script-specific variants and rules must be supported by references or expert review and retain provenance.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Current boundaries

- The performance interpreter resolves symbolic timing; it is not yet a physical brush simulator.
- The geometry compiler compiles supplied geometry; it does not infer authentic geometry from an image.
- Dynamics and pace are semantic intentions until calibrated against a writing device or expert-recorded performance.
- Generated or inferred knowledge must retain provenance, confidence and validation status.
- Different performers may realize the same score differently while preserving its structural and expressive constraints.
