# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

from pathlib import Path
import json
 

class CharacterLibrary:

    def __init__(self, base_dir="character_lib"):
         
        self.base_dir=Path(__file__).resolve().parents[3] / "layer2_notation" / "character_library"

    def load_character(
        self,
        char,
        category = "Kaishu",
        style = "wangxizhi"
    ):
      
        file = self.base_dir / category / f"{char}.json"
        if not file.exists():
            print(f"⚠ Character file not found: {file}")
            return None
        with open(file, encoding="utf-8") as f:
            return json.load(f)