# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

"""Backward-compatible entry point for the Layer-1 CWSR PDF renderer.

New code should import from
layer1_intelligence.notation_authoring.rendering.pdf.cwsr_score_renderer.
"""
from layer1_intelligence.notation_authoring.rendering.pdf.cwsr_score_renderer import (
    CJK_FONT, SYMBOL_FONT, LATIN_FALLBACK_FONT,
    SYMBOL_FONT_PATH, LATIN_FALLBACK_FONT_PATH, SYMBOL_REGISTRY, DEFAULT_SCORE,
    _font_for_character, _register_render_fonts, _symbol_registry,
    build_event_stream, render_pdf, main,
)

if __name__ == "__main__":
    main()
