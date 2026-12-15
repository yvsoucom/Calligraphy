# Li Bai 《静夜思》 Symbolic Score PDF Renderer

**Copyright (c) 2025-2026 Lican Huang**  
**License:** MIT

This tool renders the current Layer-2 symbolic score for Li Bai's 《静夜思》 in Kaishu into a human-readable PDF. The JSON score is authoritative; the PDF is a derived presentation artifact.

## Generate

From the repository root:

```bash
python -m tools.render_jingyesi_symbolic_score
```

Specify alternate paths:

```bash
python -m tools.render_jingyesi_symbolic_score \
  --score layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.5.json \
  --output layer2_notation/notation_instance/output/scores/libai_jingyesi_kaishu_symbolic_score_v0.5.pdf
```

The renderer uses ReportLab's built-in `STSong-Light` CID font for Chinese text. Install the PDF dependency with `python -m pip install reportlab` before generating the PDF. The GitHub Actions test workflow installs this dependency before running the suite. It places the four five-character verses in traditional right-to-left column order, with each column read top-to-bottom.

## Scope and safeguards

- Validates that the 20 character events match their four verse strings and the poem's declared text.
- Uses the existing Layer-2 score metadata for score version, notation version, verse tempo, dynamics, and character timing.
- Does not invent or draw stroke order, stroke geometry, brush trajectories, or historical brush actions.
- Explicitly identifies the score as a symbolic draft and marks stroke-level assignments as pending source-based verification.
- Does not add coordinates or geometric grids to Layer 2.
- The JSON remains authoritative. Regenerate the PDF after every JSON score revision.

## Tests

```bash
python -m unittest discover -s tests -p "test_jingyesi_symbolic_renderer.py" -v
```
