Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Layer-1 notation rendering

**Copyright (c) 2025-2026 Lican Huang**  
**License:** MIT

This package renders authored notation documents. It does not generate actual calligraphic brushwork.

- `pdf/cwsr_score_renderer.py` renders a hierarchical CWSR notation score as a human-readable PDF.
- `svg/symbol_score_renderer.py` renders a symbolic notation score as SVG and optionally exports PDF, PNG, or JPG.

The source machine-readable notation instance remains authoritative. By default, rendered documents are written beside the source score in its Layer-2 instance package. Use explicit output paths only when a different destination is intentional.

Layer 3 is reserved for interpreting notation and generating actual calligraphy realizations through `layer3_implementation/real_calligraphy/`.

- `pdf/legacy_symbolic/` preserves the historical Shu Dao symbolic-score PDF renderer. It is a presentation/compatibility implementation, not the canonical CWSR v1.2.1 score renderer or notation grammar.
