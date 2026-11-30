# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

from pathlib import Path
import json
from notation.core.schema import normalize_style

class CharacterLibrary:
    def __init__(self, base_dir="character_lib"):
        self.base_dir = Path(__file__).resolve().parent.parent / "character_lib"

    def load_character(self, char, category="Kaishu", style="wangxizhi"):
        """Load a style-specific character template; style is reserved for future variants."""
        try:
            category = normalize_style(category)
        except ValueError:
            category = str(category).strip().lower()
        file = self.base_dir / category / f"{char}.json"
        if not file.exists():
            return None
        with open(file, encoding="utf-8") as f:
            return json.load(f)
