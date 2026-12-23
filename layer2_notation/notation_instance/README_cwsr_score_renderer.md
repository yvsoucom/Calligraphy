Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR notation PDF renderer — implementation moved to Layer 1

The generic CWSR PDF renderer is part of Layer-1 notation authoring because it generates a human-readable representation of a notation score. Its canonical implementation and usage documentation now live at:

- `layer1_intelligence/notation_authoring/rendering/pdf/cwsr_score_renderer.py`
- `layer1_intelligence/notation_authoring/README.md`

The legacy command `python -m tools.render_cwsr_score` remains available as a compatibility wrapper. The machine-readable notation instance is authoritative and stored in Layer 2; its generated human-readable PDF should be stored alongside that same instance. Layer 3 is reserved for interpreting notation and realizing actual calligraphy.
