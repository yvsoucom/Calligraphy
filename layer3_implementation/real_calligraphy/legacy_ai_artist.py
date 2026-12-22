"""Legacy AI_Artist implementation retained as a Layer-3 realization adapter.

This historical generator fills detailed brush/performance parameters in legacy
Shu Dao score data. Its defaults and random variation are heuristic examples,
not source-verified calligrapher behavior or canonical CWSR semantics.
"""

# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
import json, os 
import copy
import random
from  config import  PRESSURE_MAP, MOTION_MAP, EMPHASIS_MAP, GESTURE_MAP  

class AI_Artist:
    def __init__(self, artist_name="AI Calligrapher", style="Generic"):
        self.artist_name = artist_name
        self.style = style

        # Default hint constants
        self.DEFAULT_HINT = {
            "motion": "flowing",
            "pressure": "medium",
            "gesture": "press-lift",
            "emphasis": "central"
        }

        self.DEFAULT_STEP = 1.8  # base step

        # Signature style profile per artist
        self.default_pressure = {"start": 0.6, "peak": 0.8, "end": 0.3}
        self.default_width = {"start": 2.0, "peak": 2.4, "end": 0.8}
        self.default_ink = {"wetness": 0.8, "feibai": 0.1}

        # Variation ranges
        self.variation = {
            "pressure": 0.1,
            "width": 0.2,
            "ink_wetness": 0.05,
            "feibai": 0.05,
            "step": 0.2
        }

        if artist_name == "Wang_Xizhi":
            self.default_width_light        = {"start": 2.5, "peak": 3.0, "end": 1.0}
            self.default_width_heavy        = {"start": 3.0, "peak": 3.5, "end": 1.3}
            self.default_width_super_heavy  = {"start": 3.5, "peak": 4.0, "end": 1.5}
        elif artist_name == "Yan_Zhenqing":
            self.default_width_light        = {"start": 2.8, "peak": 3.3, "end": 1.1}
            self.default_width_heavy        = {"start": 3.3, "peak": 3.8, "end": 1.4}
            self.default_width_super_heavy  = {"start": 3.8, "peak": 4.2, "end": 1.6}
        elif artist_name == "Zhao_Mengfu":
            self.default_width_light        = {"start": 2.4, "peak": 2.8, "end": 0.9}
            self.default_width_heavy        = {"start": 2.8, "peak": 3.3, "end": 1.2}
            self.default_width_super_heavy  = {"start": 3.2, "peak": 3.8, "end": 1.4}
        else:
            self.default_width_light        = {"start": 1.8, "peak": 2.2, "end": 0.7}
            self.default_width_heavy        = {"start": 2.7, "peak": 3.3, "end": 1.0}
            self.default_width_super_heavy  = {"start": 3.5, "peak": 4.0, "end": 1.5}

    def _apply_variation(self, base, var_range):
        return max(0.0, base + random.uniform(-var_range, var_range))

    
 
    def generate_ai_score(self, score_json, basedir, output_file="calligraphy_score.json", artist=None):
        """
        Generate a calligraphy score JSON file from AI-generated score data.
        Auto-fill optional details like hints, line_length, paragraph_gap, and artist style.

        Args:
            score_json (dict): The AI-generated score data (possibly partial).
            basedir (str): Directory to save the JSON.
            output_file (str): Filename to save.
            artist (AI_Artist, optional): AI artist instance to apply style.
        """
        import random, copy, os

        artist = artist or self

        # If artist is provided, prefix the filename with artist name
        
        filename = output_file

        # Full path
        output_file = os.path.join(basedir, filename)

        filled_score = copy.deepcopy(score_json)

        # -----------------------------
        # Auto-fill Art/Whole details if missing
        # -----------------------------
        art_whole = filled_score.get("Art/Whole", {})
        layout = art_whole.get("layout", {})
        layout.setdefault("line_length", 12)
        layout.setdefault("paragraph_gap", 2)
        art_whole["layout"] = layout

        paper = art_whole.get("paper", {})
        paper.setdefault("margin", {"top": 80, "bottom": 80, "left": 80, "right": 80})
        art_whole["paper"] = paper
        filled_score["Art/Whole"] = art_whole

        brush_size = filled_score.get("Art/Whole", {}).get("brush", {}).get("size", 2.0)

        # -----------------------------
        # Auto-fill hints and stroke styles per artist
        # -----------------------------
        for line in filled_score.get("lines", []):
            for char_entry in line.get("sequence", []):
                if char_entry.get("type") != "character":
                    continue

              
                #Get existing hint from JSON, or create empty
                char_entry["hint"] =  char_entry.get("hint") or {}
        
                # Get artist default hint
                artist_hint = getattr(artist, "DEFAULT_HINT", self.DEFAULT_HINT.copy())

                # Merge: only fill keys that do not exist yet
                if not isinstance(char_entry.get("hint"), dict):
                    char_entry["hint"] = {}

                    char_entry["hint"].update(
                        {k: v for k, v in artist_hint.items() if k not in char_entry["hint"]}
                    )
               

                hint = char_entry["hint"]
                structure = char_entry.setdefault("Structure", {})
                # Convert semantic hint into numeric / param values
                pressure_curve = PRESSURE_MAP.get(hint.get("pressure", "medium"), PRESSURE_MAP["medium"])
                motion_factor = MOTION_MAP.get(hint.get("motion", "flowing"), 1.0)
                emphasis_factor = EMPHASIS_MAP.get(hint.get("emphasis", "central"), 1.0)
                gesture_trajectory = GESTURE_MAP.get(hint.get("gesture", "press-lift"), "press-lift")

                for stroke in char_entry.get("strokes", []):
                    if artist is not None:
                        # Use artist's default + small random variation
                        stroke["pressure_curve"] = {
                            k: max(0.0, v + random.uniform(-artist.variation["pressure"], artist.variation["pressure"]))
                            for k, v in getattr(artist, "default_pressure", {"start":0.6,"peak":0.8,"end":0.3}).items()
                        }
 

                        # Choose width profile based on brush size
                        if brush_size >= 4.0:
                            base_width = getattr(artist, "default_width_super_heavy", artist.default_width_heavy)
                        elif brush_size >= 3.0:
                            base_width = getattr(artist, "default_width_heavy", artist.default_width)
                        else:
                            base_width = getattr(artist, "default_width_light", artist.default_width)

                        print("ARTIST:", artist.artist_name, "BASE WIDTH:", base_width) 
                    
                        # Apply width, scaled by emphasis
                        stroke["width_variation"] = tuple(
                            max(0.1, base_width[k] * emphasis_factor + random.uniform(-artist.variation["width"], artist.variation["width"]))
                            for k in ["start", "peak", "end"]
                        )

                        # Apply numeric pressure_curve
                        stroke["pressure_curve"] = {
                            k: max(0.0, v + random.uniform(-artist.variation["pressure"], artist.variation["pressure"]))
                            for k, v in pressure_curve.items()
                        }

                        # Ink and step
                        base_ink = getattr(artist, "default_ink", {"wetness": 0.8, "feibai": 0.1})
                        stroke["ink"] = {
                            "wetness": max(0.0, base_ink.get("wetness", 0.8) + random.uniform(-artist.variation["ink_wetness"], artist.variation["ink_wetness"])),
                            "feibai": max(0.0, base_ink.get("feibai", 0.1) + random.uniform(-artist.variation["feibai"], artist.variation["feibai"]))
                        }

                        stroke["gesture_trajectory"] = gesture_trajectory
                        stroke["step"] = max(0.5, getattr(artist, "DEFAULT_STEP", 1.8) * motion_factor + random.uniform(-artist.variation["step"], artist.variation["step"]))

                        # Stroke width for renderer
                        pressure_peak = stroke["pressure_curve"]["peak"]
                        random_factor = random.uniform(0.85, 1.15)
                        
                        BASE_BRUSH_SIZE = 2.5   # your design baseline
                        brush_factor = (brush_size / BASE_BRUSH_SIZE) * emphasis_factor
                        brush_factor = min(max(brush_factor, 0.6), 2.8)
                        stroke["width_variation"] = tuple(
                            max(
                                0.1,
                                base_width[k]
                                * brush_factor          # ✅ real brush thickness
                                * emphasis_factor       # semantic emphasis
                                + random.uniform(
                                    -artist.variation["width"],
                                    artist.variation["width"]
                                )
                            )
                            for k in ["start", "peak", "end"]
                        )
             

                    else:
                        
                        stroke.setdefault("pressure_curve", {"start": 0.6, "peak": 0.8, "end": 0.3})
                        stroke.setdefault("width_variation", {"start": 2.0, "peak": 2.4, "end": 0.8})
                        stroke.setdefault("ink", {"wetness": 0.8, "feibai": 0.1})
                        stroke.setdefault("gesture_trajectory", "press-turn-lift")
                        stroke.setdefault("step", self.DEFAULT_STEP)
                        stroke.setdefault("stroke_width", brush_size * 1.0)

                        # Scale width by brush size
                        pressure_peak = stroke.get("pressure_curve", {}).get("peak", 1.0)
                        random_factor = random.uniform(0.85, 1.15)
                        stroke["stroke_width"] = round(brush_size * pressure_peak * random_factor, 2)

        # -----------------------------
        # Save JSON
        # -----------------------------
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(filled_score, f, ensure_ascii=False, indent=2)

        print(f"Calligraphy score JSON saved to: {output_file}")
        return filled_score 
    


# --------------------------
# Registry of famous calligraphers with different styles
# --------------------------
AI_ARTISTS_REGISTRY = [
    AI_Artist("Wang Xizhi", style="running script"),    # light, flowing, elegant
    AI_Artist("Yan Zhenqing", style="regular script"), # heavy, firm, bold
    AI_Artist("Ouyang Xun", style="standard script"),  # precise, disciplined
    AI_Artist("Su Shi", style="semi-cursive"),         # free, dynamic, slightly wild
    AI_Artist("Huang Tingjian", style="cursive"),      # elongated, vigorous, airy
]
 
# Define both light and heavy stroke widths for each artist
AI_ARTISTS_REGISTRY[0].default_width_light = {"start": 1.8, "peak": 2.2, "end": 0.7}
AI_ARTISTS_REGISTRY[0].default_width_heavy = {"start": 2.7, "peak": 3.3, "end": 1.0}

AI_ARTISTS_REGISTRY[1].default_width_light = {"start": 2.5, "peak": 3.0, "end": 1.2}
AI_ARTISTS_REGISTRY[1].default_width_heavy = {"start": 3.8, "peak": 4.5, "end": 2.0}

AI_ARTISTS_REGISTRY[2].default_width_light = {"start": 2.0, "peak": 2.5, "end": 1.0}
AI_ARTISTS_REGISTRY[2].default_width_heavy = {"start": 3.0, "peak": 3.8, "end": 1.5}

AI_ARTISTS_REGISTRY[3].default_width_light = {"start": 1.6, "peak": 2.0, "end": 0.6}
AI_ARTISTS_REGISTRY[3].default_width_heavy = {"start": 2.4, "peak": 3.0, "end": 1.0}

AI_ARTISTS_REGISTRY[4].default_width_light = {"start": 1.5, "peak": 2.1, "end": 0.5}
AI_ARTISTS_REGISTRY[4].default_width_heavy = {"start": 2.3, "peak": 3.2, "end": 0.8} 

# Super-heavy strokes for extra bold calligraphy
AI_ARTISTS_REGISTRY[0].default_width_super_heavy = {"start": 3.5, "peak": 4.2, "end": 1.5}  # Wang Xizhi
AI_ARTISTS_REGISTRY[1].default_width_super_heavy = {"start": 5.0, "peak": 5.8, "end": 2.5}  # Yan Zhenqing
AI_ARTISTS_REGISTRY[2].default_width_super_heavy = {"start": 4.0, "peak": 4.8, "end": 2.0}  # Ouyang Xun
AI_ARTISTS_REGISTRY[3].default_width_super_heavy = {"start": 3.0, "peak": 3.6, "end": 1.5}  # Su Shi
AI_ARTISTS_REGISTRY[4].default_width_super_heavy = {"start": 3.2, "peak": 4.0, "end": 1.2}  # Huang Tingjian