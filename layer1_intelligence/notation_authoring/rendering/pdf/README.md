# Layer-1 CWSR PDF Renderer

**Copyright (c) 2025-2026 Lican Huang**  
**License:** MIT

The generic hierarchical CWSR PDF compiler is a Layer-1 notation-authoring renderer. It converts an existing CWSR notation score into a human-readable score sheet; it does not infer calligraphic execution or generate actual brushwork.

## Responsibilities

- Layer 1 authors semantic notation and generates its human-readable document.
- Layer 2 defines the notation contract and stores the authoritative score instance together with its PDF counterpart.
- Layer 3 interprets notation and realizes actual calligraphy; it does not render notation score sheets.

## Supported hierarchy

Whole work → page → line → character → stroke, including explicit begin/end and gap events. The compiler accepts CWSR `systems[]`, `lines[]`, and `pages[].lines[]` structures. Missing details remain visibly unspecified; untranscribed strokes remain placeholders.

## Usage

```bash
python -m layer1_intelligence.notation_authoring.rendering.pdf.cwsr_score_renderer \
  --score <layer2-instance>/score.json \
  --output <layer2-instance>/score.pdf
```

Store the PDF alongside its source JSON notation instance in Layer 2. Preserve the instance identity/version and renderer provenance in its metadata.

Install ReportLab and the configured CJK/symbol fonts before rendering.

## Tests

```bash
python -m unittest discover -s tests -p "test_cwsr_score_renderer.py" -v
```

The legacy `python -m tools.render_cwsr_score` entry point remains available as a compatibility wrapper.
