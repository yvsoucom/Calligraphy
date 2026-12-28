# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
"""CRS v0.4.0 Character Realization Plan compiler and review renderer."""
from .compiler import compile_cwsr_to_crp
from .validation import validate_crp
__all__ = ["compile_cwsr_to_crp", "validate_crp"]
