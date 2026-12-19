# Layer-3 CWSR PDF Renderer

**Copyright (c) 2025-2026 Lican Huang**  
**License:** MIT

The generic hierarchical CWSR PDF compiler is an implementation component in Layer 3. Its input is an authoritative Layer-2 JSON notation instance; its output is a derived human-readable PDF artifact.

## Responsibilities

- Layer 1 authors semantic notation content and records evidence/provenance.
- Layer 2 defines the notation contract and stores authoritative score instances.
- Layer 3 compiles those instances into a PDF without changing their meaning or filling unknown score facts.
- Layer-3 realization knowledge and CES generation are separate from this score-sheet renderer.

## Supported hierarchy

Whole work → page → line → character → stroke, including explicit begin/end and gap events. The compiler accepts CWSR `systems[]`, `lines[]`, and `pages[].lines[]` structures. Missing details remain visibly unspecified; untranscribed strokes remain placeholders.

## Usage

```bash
python -m layer3_implementation.rendering.pdf.cwsr_score_renderer \
  --score layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.5.json \
  --output layer2_notation/notation_instance/outputs/pdf/libai_jingyesi_kaishu_symbolic_score_v0.5.pdf
```

Install ReportLab and the configured CJK/symbol fonts before rendering. The JSON remains authoritative; PDF is a derived artifact.

## Tests

```bash
python -m unittest discover -s tests -p "test_cwsr_score_renderer.py" -v
```

The legacy `python -m tools.render_cwsr_score` entry point remains as a compatibility wrapper during migration.
