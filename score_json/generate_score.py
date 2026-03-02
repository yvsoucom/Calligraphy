from config import *
 

def generate_notes_from_templates_with_lines(paragraph, stroke_templates):
    """
    Generate line-based Shu Dao JSON score.
    paragraph: list of strings (each string = one line)
    """
    score_json = {
        "descriptive": {
            "Beginning": {
                "title": "Shu Dao Score",
                "style": "Wang Xizhi"
            }
        },
        "paragraph": [
    "永和",
    "九年"
  ],
  "Art/Whole": {
    "paper": {
      "size": "A4",
      "orientation": "vertical",
      "margin": {
        "top": 80,
        "bottom": 80,
        "left": 80,
        "right": 80
      },
      "type": "silk imitation",
      "texture": "fine fiber",
      "absorbency": "medium-low"
    },
    "layout": {
      "direction": "top-to-bottom",
      "line_direction": "right-to-left",
      "line_length": 12,
      "paragraph_gap": 2
    },
    "brush": {
      "type": "traditional_chinese_brush"
    },
    "ink": {
      "type": "carbon_ink"
    },
    "rhythm": {
      "time_basis": "continuous",
      "self_rhythm_time": 100
    },
    "performance": {
      "gesture_style": "controlled_fluid",
      "motion_origin": "wrist_elbow",
      "force_profile": "variable_controlled"
    },
   "pre_performance_expression": {
      "vocalization": {
        "type": "chanting_or_exclamation",
        "intensity": "low_to_moderate"
      },
      "body_engagement": "whole_body",
      "breath_state": "deep_regulated"
    },
    "performance_effect": {
        "energy_flow": "coherent",
        "expressiveness": "restrained_intense",
        "momentum": "internally_driven"
      }
    },
  

        "lines": []
    }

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

            char_template = stroke_templates.get(char, {})
            strokes_template = char_template.get("strokes", [])
            char_structure = char_template.get("Structure", {})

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