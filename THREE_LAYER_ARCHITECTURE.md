# Calligraphy: three-layer prototype

This repository is the first domain-specific experimental implementation in the broader UNH-AGI direction. The current prototype deliberately uses calligraphy as its test domain; this does not imply that a future general Layer 1 must be calligraphy-specific.

## Layer responsibilities

- **Layer 1 — Intelligence:** dialogue records, knowledge extraction, evidence retrieval, and later general research/notation agents.
- **Layer 2 — Notation:** domains/calligraphy/layer2/notation.json defines the shared vocabulary for scripts, stroke types, normalized coordinates, and brush parameters.
- **Layer 3 — Interpreter/engine:** domains/calligraphy/layer3/instance.py compiles one character description into a detailed machine-readable instance.

## Generate a machine notation instance

From the repository root:

```bash
python -m domains.calligraphy.layer3.cli examples/notation/shi_kaishu.source.json -o examples/notation/shi_kaishu.machine.json
```

The source description is a compact Layer-2 instance. The generated output expands each stroke into ordered machine instructions, normalized and pixel coordinates, pressure/speed samples, brush settings, canvas/layout metadata, provenance, and limitations.

The included 十 example is a minimal structural demonstration, not a complete calligraphy corpus or a claim of expert-verified brush dynamics. Geometry can be replaced with measured reference traces or expert-reviewed estimates without changing the notation schema.

## Tests

```bash
python -m unittest discover -s tests -p "test_calligraphy_machine_notation.py" -v
```

## Current boundary

Layer 2 is intentionally small and explicit. Layer 3 currently compiles supplied geometry; it does not yet discover stroke order, infer geometry from images, or produce a validated artistic rendering. Those capabilities should be added as separate stages with provenance and human review.
