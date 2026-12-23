# Layer-1 CWSR PDF Renderer

**Copyright (c) 2025-2026 Lican Huang**  
**License:** MIT

The hierarchical CWSR PDF entry point is a Layer-1 notation-authoring renderer. The public dispatcher supports canonical CWSR v1.2.1, archived CWSR v1.0.0, and pre-v1.0.0 compatibility inputs. Only v1.2.1 is the active authoring/rendering contract. The v1.2.1 compiler validates the score against the semantic contract and manifest-loaded WORK/RHYTHM/PERFORMANCE taxonomies, then compiles one integrated recursive view from the same machine-readable instance. Within each line, every character occurrence has exactly one column; CHARACTER, RHYTHM, PERFORMANCE and one or more STRUCTURE rows align beneath those columns. It does not infer calligraphic execution or generate actual brushwork.

## Responsibilities

- Layer 1 authors semantic notation and generates its human-readable document.
- Layer 2 defines the notation contract and stores the authoritative score instance together with its PDF counterpart.
- Layer 3 interprets notation and realizes actual calligraphy; it does not render notation score sheets.

## Supported hierarchy

Whole work → page → line → character → stroke, including explicit begin/end and gap events. The archived v1.0.0 renderer is isolated under `legacy/cwsr_score_renderer_v1.py`; it accepts the schema-governed `systems[]` hierarchy and reads canonical stroke records only from `character.stroke_plan.stroke_events[]`. It is reachable only through the dispatcher's historical schema-version branch. Missing details remain visibly unspecified; untranscribed strokes remain placeholders. Pre-v1.0.0 rendering remains in the dispatcher pending a separate extraction because it shares legacy normalization and registry helpers.

## Usage

```bash
python -m layer1_intelligence.notation_authoring.general_cwsr_composer \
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

The `tools.render_cwsr_score` module remains a compatibility wrapper. New authoring uses `layer1_intelligence.notation_authoring.general_cwsr_composer`; the retired v1.0.0 builder is under `notation_authoring/legacy/`, and the v1.0.0 PDF renderer is under `rendering/pdf/legacy/`; neither may be used for new scores.
