# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

 
from config import *
from layer3_implementation.real_calligraphy.draw_character import draw_character
from xml.etree.ElementTree import Element, SubElement, ElementTree
 
 
class CalligraphyRenderer:
    def __init__(self, ai_score_json):
        self.ai_score_json = ai_score_json
        self.category = ai_score_json.get("descriptive", {}).get("Beginning", {}).get("category", "kaishu")
        self.style = ai_score_json.get("descriptive", {}).get("Beginning", {}).get("style", "wangxizhi")    
    # ----------------------
    # Compute layout
    # ----------------------
    def compute_layout(self, orientation="vertical"):
        paperlayout = self.ai_score_json["Art/Whole"]
        paper = paperlayout["paper"]
        layout = paperlayout.get("layout", {})
        lines = self.ai_score_json["lines"]

        size = paper.get("size", "A4")
        page_orientation = paper.get("orientation", "portrait")
        w_mm, h_mm = PAPER_SIZES_MM[size]
        if page_orientation == "landscape":
            w_mm, h_mm = h_mm, w_mm

        pw = int(w_mm * MM_TO_PX)
        ph = int(h_mm * MM_TO_PX)
        margin = int(min(pw, ph) * 0.08)
        inner_w = pw - margin*2
        inner_h = ph - margin*2

        # max characters per line
        max_chars_in_line = max(
            len([item for item in line["sequence"] if item["type"]=="character"])
            for line in lines
        )
        print("max_chars_in_line:", max_chars_in_line)
        max_chars_in_line = max_chars_in_line+1

        if orientation == "vertical":
            char_unit = int(inner_h / (max_chars_in_line * 1.1))
        else:
            char_unit = int(inner_w / (max_chars_in_line * 1.1))

        line_gap = int(char_unit * 0.35)

        return {
            "page": (pw, ph),
            "margin": margin,
            "inner": (inner_w, inner_h),
            "char_unit": char_unit,
            "line_gap": line_gap,
            "orientation": orientation
        }

    # ----------------------
    # Arrange characters
    # ----------------------
    def arrange_characters(self, geom):
        positions = []
        lines = self.ai_score_json["lines"]
        pw, ph = geom["page"]
        m = geom["margin"]
        cu = geom["char_unit"]
        lg = geom["line_gap"]
        orientation = geom.get("orientation", "vertical")

        if orientation == "vertical":
            for line_idx, line in enumerate(lines):
                seq = line["sequence"]
                x = pw - m - (line_idx + 1) * (cu + lg)
                y_cursor = m
                for item in seq:
                    if item["type"] == "character":
                        size = item["Structure"].get("character_size", 1.0) * cu
                        positions.append({
                            "x": x, "y": y_cursor,
                            "size": size,
                            "character": item["character"],
                            "structure": item["Structure"],
                            "strokes": item["strokes"]
                        })
                        y_cursor += size
                    elif item["type"] == "interval":
                        y_cursor += item.get("rhythm", 1.0) * cu * 0.6
        else:
            # horizontal paragraph
            y_cursor = m
            for line in lines:
                seq = line["sequence"]
                x_cursor = m
                max_height_in_line = 0
                for item in seq:
                    if item["type"] == "character":
                        size = item["Structure"].get("character_size", 1.0) * cu
                        positions.append({
                            "x": x_cursor, "y": y_cursor,
                            "size": size,
                            "character": item["character"],
                            "structure": item["Structure"],
                            "strokes": item["strokes"]
                        })
                        x_cursor += size
                        max_height_in_line = max(max_height_in_line, size)
                    elif item["type"] == "interval":
                        x_cursor += item.get("rhythm", 1.0) * cu * 0.6
                y_cursor += max_height_in_line + lg

        return positions

    # ----------------------
    # Render SVG
    # ----------------------
    def render(self, output="page.svg", orientation="vertical"):
        geom = self.compute_layout(orientation)
        positions = self.arrange_characters(geom)

        pw, ph = geom["page"]
        svg = Element("svg", width=str(pw), height=str(ph),
                      viewBox=f"0 0 {pw} {ph}",
                      xmlns="http://www.w3.org/2000/svg")

        for item in positions:
            renderer = draw_character(category=self.category, style=self.style)
            renderer.draw_character(svg, item["x"], item["y"], item["size"], item)
 
        ElementTree(svg).write(output)
        print(f"✅ SVG saved to {output}")

 