from config import *
 
from real_calligraphy.draw_strokes import *
from xml.etree.ElementTree import Element, SubElement, ElementTree
 



def draw_stroke(
    svg_group,
    stroke,
    connections,
    size,
    stroke_width=None,
    motion=None,
    pressure_curve=None,
    width_variation=None,
    gesture=None,
    emphasis=None,
    ink=None
):
    """
    Draw a single stroke in SVG using type-specific functions.
    All hints and parameters are taken from JSON if provided.

    Parameters include ink for brush wetness and feibai effects.
    """
    t = stroke.get("stroke_type", "")

    # --- Extract stroke parameters ---
    stroke_width_base = stroke_width or stroke.get("stroke_width", 2.0)

    if width_variation:
        if isinstance(width_variation, dict):
            width_variation_tuple = (
                width_variation.get("start", stroke_width_base),
                width_variation.get("peak", stroke_width_base),
                width_variation.get("end", stroke_width_base)
            )
        else:
            width_variation_tuple = tuple(width_variation)
    else:
        wv = stroke.get("width_variation", {"start": stroke_width_base, "peak": stroke_width_base, "end": stroke_width_base})
        width_variation_tuple = (
            wv.get("start", stroke_width_base),
            wv.get("peak", stroke_width_base),
            wv.get("end", stroke_width_base)
        )

    pressure_curve = pressure_curve or stroke.get("pressure_curve", {"start": 0.6, "peak": 0.8, "end": 0.3})
    motion = motion or stroke.get("motion", "flowing")
    gesture = gesture or stroke.get("gesture_trajectory", "press-lift")
    emphasis = emphasis or stroke.get("emphasis", "central")
    ink = ink or stroke.get("ink", {"wetness": 0.8, "feibai": 0.1})

    kwargs = {
        "motion": motion,
        "pressure_curve": pressure_curve,
        "width_variation": width_variation_tuple,
        "gesture": gesture,
        "emphasis": emphasis,
        "stroke_width": width_variation_tuple[1],
        "ink": ink,  # pass ink down
    }

    
    # -----------------------------
    # Dispatch to stroke type
    # -----------------------------
    if t == "dian":
        draw_dian(svg_group, stroke, connections, size, **kwargs)
    elif t in ("longdian", "ldian"):
        draw_longdian(svg_group, stroke, connections, size, **kwargs)
    elif t == "heng":
        draw_heng(svg_group, stroke, connections, size, **kwargs)
    elif t in ("shu", "zhe"):
        draw_shu(svg_group, stroke, connections, size, **kwargs)
    elif t == "pie":
        draw_pie(svg_group, stroke, connections, size, **kwargs)
    elif t == "na":
        draw_na(svg_group, stroke, connections, size, **kwargs)
    elif t in ("heng-shu", "heng-zhe"):
        draw_heng_shu(svg_group, stroke, connections, size, **kwargs)
    elif t in ("heng-shu-gou", "heng-zhe-gou"):
        draw_heng_shu_gou(svg_group, stroke, connections, size, **kwargs)
    elif t == "heng-pie":
        draw_heng_pie(svg_group, stroke, connections, size, **kwargs)
    elif t in ("heng-shu-heng-gou", "heng-zhe-heng-gou"):
        draw_heng_shu_heng_gou(svg_group, stroke, connections, size, **kwargs)
    else:
        print(f"⚠ Warning: unknown stroke type '{t}' in stroke index {stroke.get('index')}")  

from xml.etree.ElementTree import SubElement

def draw_character(svg, x, y, size, item):
    """
    Draw a character in SVG at (x, y) with given size.
    Uses strokes and optionally the 'hint' details for style.
    """
    g = SubElement(svg, "g", transform=f"translate({x},{y})")

    # Optional character bounding box for debugging
    SubElement(
        g,
        "rect",
        x="0",
        y="0",
        width=str(size),
        height=str(size),
        fill="none",
        stroke="#ccc"
    )

    structure = item.get("Structure", {})
    connections = structure.get("connections", {})

    # Extract hints
    hint = structure.get("hint", {})
    motion = hint.get("motion", "flowing")
    pressure = hint.get("pressure", "medium")
    gesture = hint.get("gesture", "press-lift")
    emphasis = hint.get("emphasis", "central")
    ink = hint.get("ink", {"wetness": 0.8, "feibai": 0.1})
 
    for stroke in item.get("strokes", []):
        # Merge stroke-level AI/auto hints if present
       
        width_variation = stroke.get("width_variation", {"start": 2, "peak": 2.4, "end": 0.8})
        stroke_gesture = stroke.get("gesture_trajectory", gesture)
        stroke_ink = stroke.get("ink", ink)  # <-- use character hint if stroke doesn't define

        stroke_width = stroke.get("stroke_width", 2.0)
        stroke_pressure = stroke.get("pressure_curve", PRESSURE_MAP.get(pressure, PRESSURE_MAP["medium"]))
        # Pass all params to stroke drawing
        draw_stroke(
            g,
            stroke,
            connections,
            size,
            motion=motion,
            pressure_curve=stroke_pressure,
            width_variation=width_variation,
            gesture=stroke_gesture,
            emphasis=emphasis,
            stroke_width=stroke_width,
            ink=stroke_ink  # <-- pass ink here
        )
     
 

def compute_layout(paper, layout=None):
    size = paper.get("size", "A4")
    orientation = paper.get("orientation", "portrait")

    w_mm, h_mm = PAPER_SIZES_MM[size]
    if orientation == "landscape":
        w_mm, h_mm = h_mm, w_mm

    pw = int(w_mm * MM_TO_PX)
    ph = int(h_mm * MM_TO_PX)

    margin = int(min(pw, ph) * 0.08)

    inner_w = pw - margin * 2
    inner_h = ph - margin * 2

    chars_per_line = (
        layout.get("chars_per_line", 10)
        if isinstance(layout, dict)
        else 10
    )

    char_unit = int((inner_h / chars_per_line) * 0.92)
    
    # FORCE larger characters
    char_unit *= 2
    line_gap = int(char_unit * 0.35)

    return {
        "page": (pw, ph),
        "margin": margin,
        "inner": (inner_w, inner_h),
        "char_unit": char_unit,
        "line_gap": line_gap,
    }

 


def arrange_characters_by_lines(lines, geom):
    pw, ph = geom["page"]
    m = geom["margin"]
    cu = geom["char_unit"]
    lg = geom["line_gap"]

    positions = []

    # right → left columns
    for line_idx, line in enumerate(lines):
        seq = line["sequence"]
        zhangfa = line["Zhangfa"]

        x = pw - m - (line_idx + 1) * (cu + lg)
        y_cursor = m

        for item in seq:
            if item["type"] == "character":
                size = item["Structure"].get("character_size", 1.0) * cu

                positions.append({
                    "x": x,
                    "y": y_cursor,
                    "size": size,
                    "character": item["character"],
                    "structure": item["Structure"],
                    "strokes": item["strokes"]
                })

                y_cursor += size

            elif item["type"] == "interval":
                gap = item.get("rhythm", 1.0) * cu * 0.6
                y_cursor += gap

    return positions 
 
 

def render_real_calligraphy_pages_svg(ai_score_json, output="page.svg"):
    paperlayout = ai_score_json["Art/Whole"] 
    paper = paperlayout["paper"]
    layout = paperlayout["layout"]
    lines = ai_score_json["lines"]
   
 
    geom = compute_layout(paper)
    positions = arrange_characters_by_lines(lines, geom)

    pw, ph = geom["page"]
    svg = Element("svg", width=str(pw), height=str(ph),
                  viewBox=f"0 0 {pw} {ph}",
                  xmlns="http://www.w3.org/2000/svg")

     
    for item in positions:
        draw_character(
            svg,
            item["x"],
            item["y"],
            item["size"],
            item
        )

    ElementTree(svg).write(output)
    print(f" svg saved {output} ")