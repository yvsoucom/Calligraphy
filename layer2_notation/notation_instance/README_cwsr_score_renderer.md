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

## Authoritative machine-readable score

The JSON score is the authoritative notation instance; the PDF is a compilation of it, not a separate source of notation. The first Li Bai example has been advanced to score version **0.6.0** while retaining its established filename for compatibility.

The score now makes the nested hierarchy explicit:

- Whole work: references the global artistic arc, continuous rhythm and whole-work performance model.
- Page: carries page composition plus explicit page-level rhythm and performance fields. These are marked `unspecified` because no independent page-level values have yet been authored.
- Line: carries its own rhythm and performance descriptions, with their editorial provenance.
- Character: retains its structure, rhythm and performance annotations.
- Stroke: every declared placeholder has explicit rhythm and performance states; its untranscribed status remains unchanged.
- Gaps: 16 inter-character gaps and 3 inter-line gaps are explicit machine-readable events. Inter-character timing, gesture and spacing remain unspecified. Inter-line phrase-release timing is recorded only where already present in the authored cadence; visual spacing remains unspecified.

Unknown values use an explicit status and null value. The compiler and future Layer-3 interpreters must not fabricate missing timing, spacing, brush gestures or stroke facts. Parent-level intentions contextualize child-level detail without silently overriding it.

The JSON hierarchy is tested independently of PDF generation in `tests/test_cwsr_score_renderer.py`.

## Symbol-first, music-score-like PDF

The human PDF is now a **symbol-first score**, not a prose event report. It uses separate score lanes for **Structure**, **Rhythm**, and **Performance**. The nested scope marks are `⟦ ⟧` (whole work), `【 】` (page), `〈 〉` (line), and `⟨ ⟩` (character); `•` marks each individual stroke event. Rhythm lanes can show meter, quarter-note tempo (`♩=N`), beat count (`×N`), beat position (`@N`), accent and pause/cadence marks. Performance lanes can show standard dynamics (`p`, `mp`, `mf`, `f`) and registered brush/ink symbols.

`—` means unspecified, `?` means unknown, and `※` means unverified. They are deliberately distinct. A compact symbol-key page is included in the PDF. Text remains for work identity, the written character/unit, evidence and source notes, and meanings that do not yet have a validated glyph; it is not the primary encoding of score semantics.

The canonical glyph registry is `layer2_notation/notation_system/taxonomy/symbols.json`. Machine score instances store stable symbol IDs in `notation_symbols`; the PDF resolves those IDs through the registry. The JSON Schema is `layer2_notation/notation_system/schemas/cwsr-score.schema.json`.

Generate the PDF with:

```bash
python -m tools.render_cwsr_score \\
  --score layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.5.json \\
  --output layer2_notation/notation_instance/output/scores/libai_jingyesi_kaishu_symbolic_score_v0.5.pdf
```


## Second example: non-poem Lishu practice score

A second generic fixture is provided at `instances/practice_tiandixuanhuang_lishu_symbolic_score_v0.1.json`. It is a four-character practice phrase, `天地玄黄`, in Clerical Script (隶书), deliberately not presented as a historical exemplar or poem. It exercises the same five-level hierarchy, separate score lanes, explicit inter-character and inter-line gaps, and 26 untranscribed stroke placeholders. The placeholders remain marked unverified; the provisional expected counts are not claimed as source-verified transcriptions.

 
## Source-grounded learning candidate: Li Bai 《静夜思》

A separate candidate score is available at
`instances/libai_jingyesi_kaishu_symbolic_score_v0.8.0_candidate.json`.
It builds on the existing 0.7.0 score and updates only the evidence record for
the first character 床: the Ministry of Education dictionary supports the
standard 广-above-木 component arrangement and the unhooked central vertical.
The seven-stroke sequence remains sourced to GF 0023-2020. Component proportions,
style, brush dynamics, and glyph geometry remain unspecified. The candidate is
pending domain review and does not replace the existing score.
