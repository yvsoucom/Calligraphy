# CWSR — Calligraphy Writing Score Representation

**A Computational Notation Framework for Representing, Analyzing, and Reconstructing Calligraphic Writing Processes**

Copyright © 2026 Lican Huang  
License: MIT

## Overview

Calligraphy Writing Score Representation (CWSR) represents calligraphy as both a structured visual work and a temporal performance process. It is not limited to the static appearance of written characters: it also describes how strokes, characters, lines and compositions unfold through gesture, rhythm and expression.

CWSR builds on the score-mediated relationship among calligraphy, music and performance developed in the Shu Dao paper. This repository develops that foundation into a more explicit five-level notation model and a Layer-3 interpretation prototype.

## Three interacting dimensions

- **Structure:** what is written and how strokes, characters, lines, pages and whole works are organized.
- **Rhythm:** duration, pace, acceleration, deceleration, pauses, continuity and temporal grouping.
- **Performance:** brush gesture, entry, pressure intention, turning, lifting, ink behavior and artistic expression.

These dimensions interact at every level. A score expresses performance intentions; it is not itself a device-specific motor-control trace.

## Five-level hierarchy

1. **Stroke — 笔画:** stroke form, entry, movement, turning, pressure intention and ending.
2. **Character — 字法:** stroke order, structure, proportion, balance, spacing and intra-character rhythm.
3. **Line — 行气:** relationships among successive characters, continuity, spacing and line rhythm.
4. **Page — 章法:** relationships among lines, margins, density, blank space and page-wide visual movement.
5. **Whole work — 全篇章法:** overall artistic arc, opening, development, climax, resolution, inscription, signature and seals.

The five-script scope includes 楷书、行书、草书、隶书、篆书. Shared stroke families provide a common index, while script-specific variants and execution rules require their own evidence and validation.

## Three-layer architecture

- **Layer 1 — Intelligence:** discover, retrieve, compare, refine and validate calligraphic knowledge.
- **Layer 2 — Notation:** define symbols, grammar and human-readable scores. Coordinates and device calibration are not mandatory.
- **Layer 3 — Interpretation and implementation:** translate scores into timed performance events, brush actions, geometry and rendering.

The same score may admit different valid human or machine performances. Physical execution requires a separate device-specific calibration stage.

## Quick start

Compile the existing geometry-based character example:

```bash
python -m domains.calligraphy.layer3.cli examples/notation/shi_kaishu.source.json -o examples/notation/shi_kaishu.machine.json
```

Compile a symbolic rhythm/performance score:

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
result = compile_performance(score, tempo_bpm=60)
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Publication

Lican Huang. *Shu Dao: A Calligraphy Score Framework Linking Calligraphy, Music, and Performance.* arXiv:2606.00001, 2026.

https://arxiv.org/abs/2606.00001

## Repository contents

The repository contains the CWSR research implementation, notation definitions, Layer-1 knowledge and dialogue prototypes, machine interpretation code, examples and tests.

## License

MIT. See [LICENSE](LICENSE).

## Author

**Lican Huang**
