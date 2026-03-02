from config import *
 
from real_calligraphy.draw_strokes import *
from xml.etree.ElementTree import Element, SubElement, ElementTree

 

def draw_stroke(svg_group, stroke, connections, size, stroke_width=2):
    t = stroke.get("stroke_type", "")
    if t == "dian":
        draw_dian(svg_group, stroke, connections, size, stroke_width)
    elif t in ("longdian","ldian"):
        draw_longdian(svg_group, stroke, connections, size, stroke_width)
  
    elif t == "heng":
        draw_heng(svg_group, stroke, connections, size, stroke_width)
    elif t in ("shu", "zhe"):
        draw_shu(svg_group, stroke, connections, size, stroke_width)
    elif t == "pie":
        draw_pie(svg_group, stroke, connections, size, stroke_width)
    elif t == "na":
        draw_na(svg_group, stroke, connections, size, stroke_width)
    elif t in ("heng-shu","heng-zhe"):
        draw_heng_shu(svg_group, stroke, connections, size, stroke_width)
    elif t in ("heng-shu-gou", "heng-zhe-gou"):
        draw_heng_shu_gou(svg_group, stroke, connections, size, stroke_width)
    elif t == "heng-pie":
        draw_heng_pie(svg_group, stroke, connections, size, stroke_width)
    elif t in ("heng-shu-heng-gou", "heng-zhe-heng-gou"):
        draw_heng_shu_heng_gou(svg_group, stroke, connections, size, stroke_width)
    else:
         # Raise warning instead of drawing wrong
        print(f"⚠ Warning: unknown stroke type '{t}' in stroke index {stroke.get('index')}")   

def draw_character(svg, x, y, size, item):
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
    connections = structure.get("connections")

    for stroke in item.get("strokes", []):
        draw_stroke(g, stroke, connections,size)

 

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
 
 

def render_real_calligraphy_pages_svg(score_json, output="page.svg"):
    paperlayout = score_json["Art/Whole"] 
    paper = paperlayout["paper"]
    layout = paperlayout["layout"]
    lines = score_json["lines"]
   
 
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