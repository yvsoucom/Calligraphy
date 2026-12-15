# Generic CWSR Hierarchical Score Compiler and PDF Renderer

**Copyright (c) 2025-2026 Lican Huang**  
**License:** MIT

`tools/render_cwsr_score.py` is a general-purpose Layer-2 CWSR score compiler and PDF renderer. It is not tied to a particular poem, author, script, or text. Any work can be rendered when its score is represented by the supported CWSR JSON structure.

## Hierarchical score sequence

The generated PDF is an ordered event score:

1. Whole-work begin — 全篇开始: artistic arc, global rhythm, materials and overall performance intention.
2. Page begin — 章法开始: page structure, layout, white space, page rhythm and page performance.
3. Line begin — 行气开始: line structure, tempo, flow, phrase rhythm and performance.
4. Character begin — 字开始: glyph, character structure, intra-character rhythm and performance.
5. Stroke rows — 笔画: **one PDF row for each stroke event**, in declared stroke order, including stroke family, variant, rhythm, brush method, pressure intention, ink and evidence where supplied.
6. Character end — 字结束.
7. Inter-character gap — 字间留白: an explicit event between adjacent characters. Missing spacing, duration or gesture data is displayed as unspecified rather than invented.
8. Line end — 行气结束.
9. Inter-line gap — 行间布白: an explicit event between lines, likewise preserving unknown values.
10. Page end — 章法结束.
11. Whole-work end — 全篇结束.

The begin/end markers are structural score events, not decorative labels. Each higher level supplies context for lower-level performance. Rhythm and performance are supported at every level.

## Accepted JSON shapes

The compiler accepts:
- The current CWSR `systems[]` form (each system is treated as a line).
- A generic `lines[]` form.
- A multi-page `pages[].lines[]` form.

Each line contains `characters[]`. Each character may contain `stroke_plan.stroke_events[]` or `stroke_events[]`. If only a provisional expected stroke count is supplied, the PDF displays untranscribed placeholder rows and does not claim the stroke order is verified.

## Usage

Install ReportLab:

```bash
python -m pip install reportlab
```

Render any score:

```bash
python -m tools.render_cwsr_score \
  --score path/to/any_cwsr_score.json \
  --output path/to/output.pdf
```

Example with the current first teaching score:

```bash
python -m tools.render_cwsr_score \
  --score layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.5.json \
  --output layer2_notation/notation_instance/output/scores/libai_jingyesi_kaishu_symbolic_score_v0.5.pdf
```

The renderer paginates long scores automatically. It does not infer missing stroke order, brush trajectories, pressure curves, spacing measurements or historical performance. Those remain Layer-2 unknowns until supported by notation and evidence; device-specific realization belongs to Layer 3.

## Tests

```bash
python -m unittest discover -s tests -p "test_cwsr_score_renderer.py" -v
```
