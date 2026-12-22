> **Historical implementation record — superseded layout.** This document describes the earlier three-view and one-character-per-row design and the pre-v1.2.1 renderer path. The current v1.2.1 renderer uses one recursive view and a multi-row character-aligned table; see `layer1_intelligence/notation_authoring/rendering/pdf/HUMAN_SCORE_LAYOUT_SPEC.md`. Keep this file for implementation history only.

# CWSR v1.2.0 Human-Readable PDF Renderer Implementation

**Date:** 2026-12-22  
**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Baseline:** `master` was not modified.  
**Related decision record:** `layer1_intelligence/docs/human_score_presentation_audit_2026-12-22.md`

## 1. Decision carried into implementation

The three earlier presentation approaches are not competing score standards:

1. The hierarchical CWSR PDF is the canonical human-readable notation-score presentation.
2. The independent symbolic-score renderer remains a legacy/prototype path; its useful visual ideas do not establish a second primary notation format.
3. Actual calligraphy imagery and geometry are Layer-3 realization outputs, not notation-score pages.

The integrated PDF presents three coordinated views from one authoritative CWSR JSON instance:

- **A — Page overview:** page composition/Zhangfa, declared writing direction, line placement and page-scope annotations.
- **B — Multi-character line score:** ordered character occurrences and line/character annotations.
- **C — Character detail:** one character occurrence per primary row, with structure, rhythm, performance, evidence and optional semantic stroke-plan summary.

A taxonomy key is included as part of the PDF, not as a fourth score view.

## 2. Implementation

### New v1.2.0 compiler

Added `layer1_intelligence/notation_authoring/rendering/pdf/cwsr_score_renderer_v1_2.py`.

- Accepts only `schema_id=cwsr.calligraphy_score` and `schema_version=1.2.0`.
- Validates the instance with the v1.2.0 semantic validator in draft/proposed mode before rendering.
- Reads the canonical hierarchy directly from `work.pages[].lines[].characters[]`.
- Reads optional stroke records from `character.stroke_plan.strokes[]`.
- Renders WORK annotations, RHYTHM annotations and PERFORMANCE events at their declared scope.
- Resolves concept IDs through the manifest-loaded WORK, RHYTHM and PERFORMANCE taxonomies.
- Uses a concept's optional embedded `symbol.glyph` only as a display form; semantic IDs and definitions remain authoritative.
- Includes score/schema/renderer identity and provenance records in the document.
- Does not load the retired standalone `symbols.json` registry, translate legacy IDs, fabricate missing annotations, or generate Layer-3 geometry.

### Dispatcher and compatibility

Updated `cwsr_score_renderer.py` to dispatch v1.2.0 instances to the new compiler while retaining the v1.0.0 and pre-v1.0.0 compatibility paths.

The v1.0.0 renderer's validator import was corrected to the validator's current archived location under `notation_authoring/legacy/`. Its regression test import was updated to the same path.

### Authoring contract corrections found by CI

The first CI passes exposed two existing contract mismatches, which were corrected at the authoring source:

- The general composer now preserves `orientation` and `density` as page `information.attributes`.
- It preserves requested style and exemplar in work `information.attributes`.
- The Li Bai v1.2.0 scenario fixtures now declare the `prov-synthetic-authoring` provenance record referenced by their annotations/events.

These are authored metadata/provenance corrections; they do not infer brushwork or historical performance.

## 3. Schema boundary: gap/rest events

The current CWSR v1.2.0 JSON Schema does not define a first-class inter-character or inter-line gap-event object. Therefore, the v1.2.0 compiler displays only gap/rest semantics that are explicitly encoded as valid scoped taxonomy annotations. It does not create a relational gap event merely because two characters or lines are adjacent.

If first-class gap relations are required, that must be designed and versioned as a notation-schema change. It must not be silently introduced by the PDF renderer.

## 4. Tests and CI

Added `tests/test_cwsr_v1_2_pdf_renderer.py`, covering:

- Dispatcher selection and PDF generation for a canonical v1.2.0 hierarchy.
- Rejection of non-v1.2.0 input by the dedicated compiler.

Updated the GitHub Actions workflow to compile the v1.2.0 Li Bai `01_quiet_studio` score PDF and include it in the `cwsr-human-score-pdfs` artifact.

**Successful validation:** GitHub Actions run [51047318026](https://github.com/yvsoucom/Calligraphy/actions/runs/51047318026) on commit `82cd8cc23328c54f333580c250167432538164e8`.

The run completed:
- CWSR v1.2.0 schema and semantic conformance tests.
- Generation of all three Li Bai v1.2.0 scenarios.
- PDF compilation for the existing Li Bai v0.8 score, the new Li Bai v1.2.0 score, the v1.0.0 migration draft and legacy Shu Dao score.
- The complete `tests` unittest suite, including the new v1.2.0 renderer tests.

All workflow steps through the complete unittest suite passed.

### PDF artifact retention

The generated PDFs were successfully uploaded as the GitHub Actions artifact `cwsr-human-score-pdfs` (artifact ID `17541827216`). The workflow's attempt to push generated binary PDFs directly to the protected branch was rejected by repository rules. The workflow was therefore changed to retain the PDFs as downloadable workflow artifacts instead of attempting a protected-branch push.

Artifact URL: https://github.com/yvsoucom/Calligraphy/actions/runs/51047318026/artifacts/17541827216

## 5. Files changed

- `layer1_intelligence/notation_authoring/rendering/pdf/cwsr_score_renderer_v1_2.py` — new v1.2.0 compiler.
- `layer1_intelligence/notation_authoring/rendering/pdf/cwsr_score_renderer.py` — v1.2.0 dispatch.
- `layer1_intelligence/notation_authoring/rendering/pdf/cwsr_score_renderer_v1.py` — archived validator import correction.
- `layer1_intelligence/notation_authoring/general_cwsr_composer.py` — preserve authored style/exemplar and page composition preferences.
- `layer1_intelligence/notation_authoring/libai_jingyesi_v12_scenarios.py` — declare referenced synthetic-authoring provenance.
- `tests/test_cwsr_v1_2_pdf_renderer.py` — new renderer regression tests.
- `tests/test_cwsr_v1_authoring_renderer.py` — archived v1.0 import correction.
- `.github/workflows/layer1-tests.yml` — compile v1.2.0 PDF and retain generated PDFs as artifacts.
- `layer1_intelligence/notation_authoring/README.md`
- `layer1_intelligence/notation_authoring/rendering/pdf/README.md`
- `layer1_intelligence/notation_authoring/rendering/pdf/HUMAN_SCORE_LAYOUT_SPEC.md`

## 6. Remaining design work

- Visually inspect the generated PDF pages at normal and print scale; CI confirms generation, not expert review of visual quality.
- Improve semantic rendering of detailed RHYTHM timing and PERFORMANCE event fields where the current schema provides them.
- If required, propose a versioned first-class gap/relation model and corresponding inheritance/scope rules.
- Keep the canonical JSON authoritative; PDF remains a reproducible compiled presentation.
