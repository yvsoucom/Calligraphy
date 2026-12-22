# Layer-1 CWSR PDF Renderer

**Copyright (c) 2025-2026 Lican Huang**  
**License:** MIT

The hierarchical CWSR PDF compiler is a Layer-1 notation-authoring renderer. It supports legacy formats, CWSR v1.0.0 and canonical CWSR v1.2.1. The v1.2.1 compiler validates the score against the semantic contract and manifest-loaded WORK/RHYTHM/PERFORMANCE taxonomies, then compiles one integrated recursive view from the same machine-readable instance. Within each line, every character occurrence has exactly one column; CHARACTER, RHYTHM, PERFORMANCE and one or more STRUCTURE rows align beneath those columns. It does not infer calligraphic execution or generate actual brushwork.

## Responsibilities

- Layer 1 authors semantic notation and generates its human-readable document.
- Layer 2 defines the notation contract and stores the authoritative score instance together with its PDF counterpart.
- Layer 3 interprets notation and realizes actual calligraphy; it does not render notation score sheets.

## Supported hierarchy

Whole work → page → line → character → stroke, including explicit begin/end and gap events. The v1.0.0 renderer accepts the schema-governed `systems[]` hierarchy and reads canonical stroke records only from `character.stroke_plan.stroke_events[]`. Concept glyphs are resolved from each referenced concept's optional embedded `symbol` field. No standalone symbol registry, legacy aliases or legacy-ID resolution are used for v1.0.0. Missing details remain visibly unspecified; untranscribed strokes remain placeholders. The old renderer path is retained only for archived pre-v1.0.0 material.

## Usage

```bash
python -m layer1_intelligence.notation_authoring.cwsr_instance_authoring \
  --score <layer2-instance>/score.json

python -m layer1_intelligence.notation_authoring.rendering.pdf.cwsr_score_renderer \
  --score <layer2-instance>/score.json \
  --output <layer2-instance>/score.pdf
```

Store the PDF alongside its source JSON notation instance in Layer 2. Preserve the instance identity/version and renderer provenance in its metadata.

Install ReportLab and the configured CJK/symbol fonts before rendering.

## Tests

```bash
python -m unittest discover -s tests -p "test_cwsr_score_renderer.py" -v
python -m unittest discover -s tests -p "test_cwsr_v1_2_1_pdf_renderer.py" -v
```

The `tools.render_cwsr_score` module remains a compatibility wrapper. New authoring uses `layer1_intelligence.notation_authoring.general_cwsr_composer`; the retired v1.0.0 builder is under `notation_authoring/legacy/` and must not be used for new scores.
