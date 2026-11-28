# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

from config import *
import copy
from score_json.characterLibrary import CharacterLibrary

def generate_notes_from_templates_with_lines(  score_metadata):
    """
    Generate line-based Shu Dao JSON score.
    paragraph: list of strings (each string = one line)
    """
 
    # Deep copy SCORE_METADATA
    score_metadata = copy.deepcopy(score_metadata)

    paragraph = score_metadata.get("paragraph", [])
    
    # -----------------------------
    # Auto-fill optional fields
    # -----------------------------
    description = score_metadata.get("descriptive", {})
    if "Beginning" not in description:
        description["Beginning"] = {
            "title": "Shu Dao Score",
            "category": "Kaishu",
            "style": "Wang Xizhi"
        }
    category = score_metadata.get("descriptive", {}).get("Beginning", {}).get("category", "kaishu") 
    style = score_metadata.get("descriptive", {}).get("Beginning", {}).get("style", "wangxizhi")
    # -----------------------------
    # Auto-fill optional fields
    # -----------------------------
    art_whole = score_metadata.get("Art/Whole", {})
 

    score_json = {}
    score_json["descriptive"] = description
    score_json["paragraph"] = paragraph
    score_json["Art/Whole"] = art_whole

    # Initialize lines
    score_json["lines"] = [] 
      
    # -----------------------------
    # Build lines
    # -----------------------------
    for line_number, line_chars in enumerate(paragraph, start=1):

        line = {
            "line_number": line_number,
            "Zhangfa": {
                "line_direction": "vertical",
                "rhythm_beats": 2,
                "gesture":"smooth"
            },
            "sequence": []
        }

        # -----------------------------
        # Sequence: character → interval → character
        # -----------------------------

       
        for charind, char in enumerate(line_chars):

            char_template = CharacterLibrary().load_character(char, category=category, style=style) or {}
            print (f"Loaded template for character '{char}':", char_template)
            strokes_template = char_template.get("strokes", [])
            char_structure = char_template.get("Structure", {})
            char_composition = char_template.get("composition", {"type": "independent"})
            hint_template = char_template.get("hint", {}),  # optional hints
            # build character entry
            character_entry = {
                "type": "character",
                "character": char,
                  "Structure": {
                    "comment": char_structure.get("comment", "中宫紧收，欹正相生"),
                    "character_size": char_structure.get("character_size", 1.0),
                    "connections": char_structure.get(
                        "connections",
                        {
                            "start_start": [None, None],
                            "start_end": [None, None],
                            "end_start": [None, None],
                            "end_end": [None, None],
                            "middle_start": [None, None],
                            "middle_end": [None, None],
                            "start_middle": [None, None],
                            "end_middle": [None, None],
                            "stroke_order": list(range(len(strokes_template)))
                        }
                    )
                },
         
                "composition": char_composition,
                "hint": hint_template,
                "strokes": []
            }

            # ---- build strokes ----
            for idx, s in enumerate(strokes_template):
                stroke_entry = {
                    "index": idx + 1,
                    "rhythm": s.get("rhythm", 1),
                    "stroke_type": s.get("type", ""),
                    "art": {
                        "emotion": s.get("emotion", "restrained elegance"),
                        "ink_state": s.get("ink_state", "dry-wet transition"),
                        "artist_style": s.get("artist_style", "wangxizhi")
                    },
                    "artist_action": s.get("gesture", "slow press-lift")
                }

                # Optional: include segments if present
                if "segments" in s:
                    stroke_entry["segments"] = s["segments"]
                else:
                    stroke_entry["start"] = s.get("start")
                    stroke_entry["end"] = s.get("end")

                character_entry["strokes"].append(stroke_entry)

            # ---- append character ----
            line["sequence"].append(character_entry)

            # ---- append interval (ONLY between characters) ----
            if charind < len(line_chars) - 1:
                interval_entry = {
                    "type": "interval",
                    "rhythm": 0.5,
                    "gesture": "soft_smooth",
                    "meaning": "breath-continuation"
                }
                line["sequence"].append(interval_entry)

        score_json["lines"].append(line)

    return score_json 