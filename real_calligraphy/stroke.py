# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

class Stroke:
    def __init__(self, data: dict, char_hint: dict = None):

        self.raw = data  # always keep original
        print(f"Creating Stroke with data: {data} and char_hint: {char_hint}")
        # --- semantic layer ---
        self.type = data.get("stroke_type")          # heng / shu / pie
        self.category = data.get("category")  # kaishu / xingshu / caoshu
        self.style = data.get("style")        # angshizi etc.

        # --- geometry layer ---
        self.start = tuple(data.get("start", (0, 0)))
        self.end = tuple(data.get("end", (0, 0)))
        self.segments = data.get("segments", [])

        print(f"Stroke geometry initialized: {self.start} -> {self.end}, segments: {len(self.segments)}")

        # --- physics layer ---
        params = data.get("params", {})

        self.width_variation = params.get("width_variation")
        self.pressure_curve = params.get("pressure_curve")
        self.gesture = params.get("gesture_trajectory")
        self.ink = params.get("ink")

        # --- AI / context layer ---
        self.char_hint = char_hint or {} 