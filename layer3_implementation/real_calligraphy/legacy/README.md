# Legacy calligraphy realization code

This directory preserves retired or superseded Layer-3 implementation files for historical inspection. Files placed here must not be treated as active execution paths.

- `draw_strokes_nouse.py` was an older duplicate stroke drawing/simulation implementation. A repository-wide code search found no import or test reference at the time of archiving (2026-12-24). The active path uses `draw_stroke.py`, `stroke_physics.py`, `svg_renderer.py`, and the stroke registry/engine system.

Do not import archived modules into new code. If historical behavior is needed, copy or adapt the relevant algorithm into an active, tested module rather than reactivating this file in place.
