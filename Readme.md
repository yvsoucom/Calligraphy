# CWSR — Calligraphy Writing Score Representation

**A Computational Notation Framework for Representing, Analyzing, and Reconstructing Calligraphic Writing Processes**

Copyright © 2026 Lican Huang  
License: MIT

## Overview

Calligraphy Writing Score Representation (CWSR) represents calligraphy as both a structured visual work and a temporal performance process. It describes not only the appearance of written characters, but also how strokes, characters, lines and compositions unfold through gesture, rhythm and expression.

CWSR develops the score-mediated relationship among calligraphy, music and performance into a five-level notation model and a Layer-3 interpretation prototype.

## Three interacting dimensions

- **Structure:** what is written and how strokes, characters, lines, pages and whole works are organized.
- **Rhythm:** duration, pace, acceleration, deceleration, pauses, continuity and temporal grouping.
- **Performance:** brush gesture, entry, pressure intention, turning, lifting, ink behavior and artistic expression.

## Five-level hierarchy

1. **Stroke — 笔画:** stroke form, entry, movement, turning, pressure intention and ending.
2. **Character — 字法:** stroke order, structure, proportion, balance, spacing and intra-character rhythm.
3. **Line — 行气:** relationships among successive characters, continuity, spacing and line rhythm.
4. **Page — 章法:** relationships among lines, margins, density, blank space and page-wide visual movement.
5. **Whole work — 全篇章法:** overall artistic arc, opening, development, climax, resolution, inscription, signature and seals.

The five-script scope includes 楷书、行书、草书、隶书、篆书. Shared stroke families provide a common index; script-specific forms and execution rules require their own evidence and validation.

## Three-layer architecture

- **Layer 1 — Intelligence:** discover, retrieve, compare, refine and validate calligraphic knowledge.
- **Layer 2 — Notation:** define symbols, grammar and human-readable scores. Coordinates and device calibration are not mandatory.
- **Layer 3 — Interpretation and implementation:** interpret scores with domain knowledge, infer explicitly unspecified details, and generate detailed performance instances.

The same score may admit multiple valid performances, just as musicians interpret the same musical score differently. Each performance retains the same score identity and constraints, while a performer profile changes permitted dimensions such as tempo, dynamics, gesture and ink semantics. Inferred details carry provenance and confidence; missing knowledge is reported rather than fabricated.

## Quick start: generate performance variants

    from domains.calligraphy.layer3.interpretation import (
        interpret_score, generate_performance_variants
    )

    score = {
        "score_id": "dragon-kaishu-study-01",
        "notation_version": "0.2.0",
        "script": "kaishu",
        "hierarchy_level": "character",
        "content": "龍",
        "constraints": {"preserve_character": True},
        "events": [
            {"symbol": "↓", "beats": 0.5},
            {"action": "move", "symbol": "→", "beats": 1.0},
            {"symbol": "↑", "beats": 0.25}
        ]
    }

    performance = interpret_score(score, performer_profile="restrained")
    variants = generate_performance_variants(score)

The initial profiles are restrained, expressive and free_flowing. They are illustrative computational styles, not replicas of historical calligraphers. The bundled knowledge rules are provisional and generic; they are intended to be replaced or extended by evidence-backed Layer-1 knowledge.

## Existing geometry compiler

Compile the supplied geometry-based character example:

    python -m domains.calligraphy.layer3.cli examples/notation/shi_kaishu.source.json -o examples/notation/shi_kaishu.machine.json

This compiler expands supplied stroke paths into ordered machine instructions, normalized and pixel coordinates, pressure/speed samples, brush settings, provenance and limitations. It is distinct from the symbolic score interpreter.

## Tests

    python -m unittest discover -s tests -v

## Publication

Lican Huang. *Shu Dao: A Calligraphy Score Framework Linking Calligraphy, Music, and Performance.* arXiv:2606.00001, 2026.

https://arxiv.org/abs/2606.00001

## License and author

MIT. See LICENSE.

**Lican Huang**
