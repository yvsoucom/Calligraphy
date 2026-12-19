# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

"""Backward-compatible entry point for the Layer-1 symbolic score renderer."""
from layer1_intelligence.notation_authoring.rendering.svg.symbol_score_renderer import (
    PAGE_W, PAGE_H, render_svg, main,
)

if __name__ == "__main__":
    main()
