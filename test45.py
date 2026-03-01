import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from xml.etree.ElementTree import Element, SubElement, ElementTree

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

  

import json

 
# -----------------------------
# Config
# -----------------------------
MM_TO_PX = 3.7795275591  # 96 DPI, exact mm → px 
PAPER_SIZES_MM = {
    "A4": (210, 297),
    "A3": (297, 420),
    "A5": (148, 210)
}
A4_WIDTH_MM  = 210
A4_HEIGHT_MM = 297
DPI = 300

MM_TO_INCH = 1 / 25.4

LINE_SPACING_MM = 20   # 2 cm
PAGE_MARGIN_MM = 20

GRID_ROWS = 9
GRID_COLS = 9
GRID_SIZE = 20  # px per grid cell
CHAR_SPACING_PX = 30 
layer_colors = {
    "Stroke/Technique": "black",
    "Artist Actions": "orange",
    "Zhangfa": "purple",
    "Art/Whole": "lightgray",
    "Beginning": "green"
}

page_width, page_height = A4

# Stroke/Technique
STROKE_TYPES = [
    "heng","heng-zhe", "heng-zhe-gou","heng-wan-gou","heng-pie", "shu","shu-gou","pie","na","ti","gou","zhe","dian","wan","fei","fan","ti-gou","zhe-tian","pie-na"
]

# Stroke/Art
STROKE_ART_TYPES = [
    "restrained elegance","vigorous","gentle curve","flying spirit","flowing ink",
    "bursting energy","soft landing","sweeping","whirling","fluttering",
    "起","承","转","合","提按","顿挫","回锋","折锋","悬针","圆转","斜势","虚实结合"
]

# Structure
STRUCTURE_TYPES = [
    "tight center","balanced","upright","leaning","expansive","compact","open",
    "asymmetric","tilted","dense bottom","loose top","twisted",
    "character size"
]

# Zhangfa
ZHANGFA_TYPES = [
    "line-direction", "character intraspace" 
]

# Art/Whole
ART_WHOLE_TYPES = [
    "grand rhythm","silent elegance","flowing aesthetic","dynamic balance",
    "serene flow","vigorous energy","light and flying","bold and firm",
    "harmonious","airy","paper size"
]

# Artist Actions
ARTIST_ACTIONS_TYPES = [
    "slow press-lift","fast flick","gentle curve","strong press",
    "medium speed stroke","fluttering motion","swoop","pause-lift",
    "spiral twist","wave-like motion"
]

# Beginning descriptive
BRUSH_TYPES = ["soft goat-hair","wolf-hair","mixed brush","hard bristle","padded brush"]
PAPER_TYPES = ["Xuan paper","silk imitation","rice paper","linen","wooden board"]
INK_TYPES = ["black","dry","wet","dry-wet transition","faded","rich"]
BACKGROUNDS = ["Jin dynasty garden","court ambience","quiet study","breeze in pavilion","sunlight and shadow"]
INITIAL_GESTURES = ["slow start, gentle lift","strong press, decisive stroke","medium speed, steady hand","circle sweep start","zigzag lift"]


# -----------------------------
# Example strokes per character
# -----------------------------
example_strokes_characters = {

    "永": {
        "strokes": [
            { "type": "dian", "start": [3, 5], "end": [3, 5] },
            {
                "type": "heng-zhe-gou",
                "segments": [
                    { "subtype": "heng", "start": [4, 4], "end": [4, 5] },
                    { "subtype": "zhe",  "start": [4, 5], "end": [7, 5] },
                    { "subtype": "gou",  "start": [7, 5], "end": [6, 4] }
                ]
            },
            {
                "type": "heng-pie",
                "segments": [
                    { "subtype": "heng", "start": [5, 3], "end": [5, 4] },
                    { "subtype": "pie",  "start": [5, 5], "end": [7, 4] }
                ]
            },
            { "type": "pie", "start": [4, 6], "end": [5, 5] },
            { "type": "na",  "start": [5, 5], "end": [7, 7] }
        ],
        "Structure": {
            "comment": "中宫紧收，欹正相生",
            "character_size": 1.0,
            "connections": {
                "end_start": [[4, 5]],
                "middle_end":[[2,4]],
                "middle_start":[[2,5]]

            }
        }
    },

    "和": {
        "strokes": [
            { "type": "pie",  "start": [2,4], "end": [3, 2] },
            { "type": "heng", "start": [4, 2], "end": [4, 4] },
            { "type": "shu",  "start": [3, 3], "end": [7, 3] },
            { "type": "pie",  "start": [4, 3], "end": [5, 2] },
            { "type": "ldian", "start": [4, 3], "end": [4, 3] },
            { "type": "shu",  "start": [3, 5], "end": [5, 5] },
            {
                "type": "heng-zhe",
                "segments": [
                    { "subtype": "heng", "start": [3, 5], "end": [3, 7] },
                    { "subtype": "zhe",  "start": [3, 7], "end": [5, 7] }
                ]
            },
            { "type": "heng", "start": [5, 5], "end": [5, 7] }
        ],
        "Structure": {
            "comment": "左右分布，左紧右展",
            "character_size": 1.0,
            "connections": {
                "start_start": [[1, 3],[4,5],[6,7]],
                "end_start": [[7, 8],[6,8]],
                "end_end": [[7, 8]]
            }
        }
    },

    "九": {
        "strokes": [
            { "type": "pie", "start": [3, 5], "end": [7, 4] },
            {
                "type": "heng-zhe-heng-gou",
                "segments": [
                    { "subtype": "heng", "start": [4, 4], "end": [4, 6] },
                    { "subtype": "zhe",  "start": [4, 6], "end": [7, 6] },
                    { "subtype": "heng",  "start": [7, 6], "end": [7, 7] },
                    { "subtype": "gou",  "start": [7, 7], "end": [6, 7] },
                ]
            }
        ],
        "Structure": {
            "comment": "撇短捺势，重心偏左",
            "character_size": 1.0,            
        }
    },

    "年": {
        "strokes": [
            { "type": "pie",  "start": [2, 3], "end": [4, 2] },
            { "type": "heng", "start": [3, 3], "end": [3, 7] },
            { "type": "heng", "start": [4, 3], "end": [4, 6] },
            { "type": "shu",  "start": [4, 3], "end": [5, 3] },
            { "type": "heng", "start": [5, 2], "end": [5, 8] },
            { "type": "shu",  "start": [3, 5], "end": [8, 5] }
        ],
        "Structure": {
            "comment": "横画平稳，中轴贯通",
            "character_size": 1.0,
            "connections": {
                "end_start": [[3, 4], [5, 6]]
            }
        }
    }
} 

def ensure_list(pt):
    return list(pt)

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
 

from xml.etree.ElementTree import Element, SubElement, ElementTree

  
# -----------------------------
# Grid → canvas
# -----------------------------
def grid_to_xy(grid, x_base, y_base):
    row, col = grid
    x = x_base + (col-1)*GRID_SIZE + GRID_SIZE/2
    y = y_base + (row-1)*GRID_SIZE + GRID_SIZE/2
    return x, y

# -----------------------------
# Bézier control points based on stroke type
# -----------------------------
def get_control_points(stroke, x_base, y_base):
    x0, y0 = grid_to_xy(stroke["start"], x_base, y_base)
    x3, y3 = grid_to_xy(stroke["end"], x_base, y_base)
    dx = x3 - x0
    dy = y3 - y0
    # default linear curve
    x1, y1 = x0 + dx*0.33, y0 + dy*0.33
    x2, y2 = x0 + dx*0.66, y0 + dy*0.66
    
    stype = stroke["type"]
    if stype == "pie":
        x1 -= GRID_SIZE*0.2; y1 += GRID_SIZE*0.1; x2 -= GRID_SIZE*0.1
    elif stype == "na":
        x1 += GRID_SIZE*0.2; y1 += GRID_SIZE*0.1; x2 += GRID_SIZE*0.1
    elif stype == "heng-zhe-gou":
        x2 += GRID_SIZE*0.1; y2 -= GRID_SIZE*0.1
    elif stype == "heng-pie":
        x1 -= GRID_SIZE*0.1; y1 += GRID_SIZE*0.1
    return [(x0,y0),(x1,y1),(x2,y2),(x3,y3)]

 
# -----------------------------
# Render cartography
# -----------------------------

def render_cartography_bezier(score_json, output_file="cartography_bezier.png"):
    # --- Figure size in inches ---
    fig_w = A4_WIDTH_MM * MM_TO_INCH
    fig_h = A4_HEIGHT_MM * MM_TO_INCH

    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=DPI)
    ax.set_xlim(0, A4_WIDTH_MM * DPI * MM_TO_INCH)
    ax.set_ylim(0, A4_HEIGHT_MM * DPI * MM_TO_INCH)
    ax.axis("off")

    page_width_px  = A4_WIDTH_MM  * DPI * MM_TO_INCH
    page_height_px = A4_HEIGHT_MM * DPI * MM_TO_INCH

    # --- Vertical centering for two lines ---
    line_spacing_px = LINE_SPACING_MM * DPI * MM_TO_INCH
    grid_height_px = GRID_ROWS * GRID_SIZE

    total_height = 2 * grid_height_px + line_spacing_px
    y_start = (page_height_px - total_height) / 2 + grid_height_px

    # --- Render each line ---
    for line_idx, line in enumerate(score_json["lines"]):
        chars = line["characters"]
        char_block_w = GRID_COLS * GRID_SIZE + CHAR_SPACING_PX
        line_width = len(chars) * char_block_w - CHAR_SPACING_PX

        x_start = (page_width_px - line_width) / 2
        y_base = y_start - line_idx * (grid_height_px + line_spacing_px)
 

        # ---- Characters ----
        for c_idx, char_entry in enumerate(chars):
            x_base = x_start + c_idx * char_block_w

            # Draw grid
            for r in range(1, GRID_ROWS + 1):
                for c in range(1, GRID_COLS + 1):
                    gx = x_base + (c - 1) * GRID_SIZE
                    gy = y_base - r * GRID_SIZE
                    ax.add_patch(
                        plt.Rectangle(
                            (gx, gy),
                            GRID_SIZE,
                            GRID_SIZE,
                            fill=False,
                            edgecolor="lightgray",
                            lw=0.4
                        )
                    )

            # Draw strokes
            for stroke in char_entry["Stroke/Technique"]:
                if "segments" in stroke:
                    for seg in stroke["segments"]:
                        draw_stroke(ax, seg, x_base, y_base - grid_height_px)
                else:
                    draw_stroke(ax, stroke, x_base, y_base - grid_height_px)

            # Character label
            ax.text(
                x_base + GRID_COLS * GRID_SIZE / 2,
                y_base - grid_height_px - 10,
                char_entry["character"],
                ha="center",
                va="top",
                fontsize=16
            )

    plt.savefig(output_file, dpi=DPI, bbox_inches="tight")
    plt.show()
    print(f"Cartography saved to {output_file}")

 
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
 
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
 
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib import colors
 
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
 

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors

 
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
import math

def draw_wangxizhi_stroke(c, stroke, x_offset, y_top, cell_height):
    """
    Draw a stylized Wang Xizhi-style stroke in a cell.
    """
    c.setFont("DejaVu", 14)
    c.setStrokeColor(colors.black)
    c.setLineWidth(1.5)
    scale = cell_height / 6  # scaling factor

    def draw_line(x1, y1, x2, y2):
        # Slight curvature to mimic brush stroke
        mid_x = (x1 + x2)/2 + 0.5*scale
        mid_y = (y1 + y2)/2 - 0.2*scale
        c.bezier(x1, y1, mid_x, mid_y, mid_x, mid_y, x2, y2)

    if "segments" in stroke:
        for seg in stroke["segments"]:
            x1, y1 = seg["start"]
            x2, y2 = seg["end"]
            draw_line(x_offset + x1*scale, y_top - y1*scale, x_offset + x2*scale, y_top - y2*scale)
    else:
        x1, y1 = stroke.get("start", (0,0))
        x2, y2 = stroke.get("end", (0,0))
        draw_line(x_offset + x1*scale, y_top - y1*scale, x_offset + x2*scale, y_top - y2*scale)

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors

def direction_symbol(direction):
    return "↓" if direction == "vertical" else "→"

from reportlab.lib import colors

def draw_interval_block(c, x, y, row_height, col_widths, interval):
    """
    Draw a single interval row showing rhythm and gesture as symbols.
    No grids are drawn.
    """
    row_y_center = y - row_height / 2

    # 1. Rhythm (draw as text or symbol)
    rhythm_val = interval.get("rhythm", "-")
    c.setFont("Helvetica", 10)
    c.drawCentredString(
        x + col_widths.get("rhythm", 40)/2,
        row_y_center,
        rhythm_symbol(rhythm_val)
    )

    # 2. Gesture (draw using gesture_symbol)
    gesture_type = interval.get("gesture", "")
    
     

    if gesture_type:
            draw_gesture = gesture_symbol(gesture_type)
            draw_gesture(
                c,
                x + col_widths.get("rhythm", 40),
                row_y_center,
                col_widths.get("gesture", 40)
            )
        
    return row_height 

def gesture_symbol(gesture):
    """
    Return a drawing function for a given gesture.
    """

    g = gesture.lower()

    def draw(c, x, y, width):
        cx = x + width / 2
        cy = y

        # defaults
        c.setStrokeColor(colors.black)
        c.setLineWidth(1)

        # --- SOFT SMOOTH (special case) ---
        if "soft_smooth" in g:
            c.setLineWidth(0.6)
            c.arc(
                x + width * 0.15,
                cy - 2,
                x + width * 0.85,
                cy + 2,
                startAng=180,
                extent=180
            )
            return

        # --- press ---
        if "press" in g:
            c.circle(cx - width * 0.25, cy, 2, fill=1)

        # --- lift ---
        if "lift" in g:
            c.circle(cx + width * 0.25, cy, 2, fill=0)

        # --- slow ---
        if "slow" in g:
            c.line(x + 3, cy, x + width - 3, cy)

        # --- fast ---
        elif "fast" in g:
            c.line(cx - width * 0.15, cy, cx + width * 0.15, cy)

        # --- smooth ---
        if "smooth" in g:
            c.arc(
                x + 3,
                cy - 3,
                x + width - 3,
                cy + 3,
                startAng=180,
                extent=180
            )

        # --- pause ---
        if "pause" in g:
            c.line(cx - 3, cy + 3, cx - 3, cy - 3)
            c.line(cx + 3, cy + 3, cx + 3, cy - 3)

    return draw
 
def rhythm_symbol(beat):
    if beat == 2:
        return "||"
    elif beat == 1:
        return "|"
    elif beat == 0.5:
        return "·"
    elif beat >2:
        return f"|{beat}"
    return "" 
 
def spacing_symbol(px):
    if px >= 40:
        return "···"
    elif px >= 20:
        return "··"
    return "·" 

def pre_expression_symbol(pre_expr):
    """
    Convert pre_performance_expression JSON into a symbolic string
    for rendering in draw_whole_art.
    """

    symbols = []

    # --- Vocalization ---
    vocal = pre_expr.get("vocalization")
    if isinstance(vocal, dict):
        vocal_type = vocal.get("type", "")
    else:
        vocal_type = vocal or ""

    if vocal_type.lower() in ["present", "chanting", "exclamation"]:
        symbols.append("V")  # V = vocal
    else:
        symbols.append("-")

    # --- Body engagement ---
    body = pre_expr.get("body_engagement")
    if isinstance(body, dict):
        body_mode = body.get("mode", "")
    else:
        body_mode = body or ""

    if body_mode.lower() in ["whole_body", "arm_wrist"]:
        symbols.append("B")  # B = body
    else:
        symbols.append("-")

    # --- Breath state ---
    breath = pre_expr.get("breath_state")
    if isinstance(breath, dict):
        breath_state = breath.get("state", "")
    else:
        breath_state = breath or ""

    if breath_state.lower() in ["regulated", "deep_regulated"]:
        symbols.append("R")  # R = regulated breath
    else:
        symbols.append("-")

    return ":".join(symbols) 
def performance_symbol(performance):
    """
    Convert performance JSON into a symbolic string for rendering.

    Example input:
    {
        "gesture_style": "controlled_fluid",
        "motion_origin": "wrist_elbow",
        "force_profile": "variable_controlled"
    }
    Output: "G:M:F"  (Gesture:Motion:Force)
    """

    symbols = []

    # Gesture style
    gesture = performance.get("gesture_style", "")
    if gesture:
        if "controlled" in gesture.lower():
            symbols.append("G")  # G = controlled gesture
        elif "fluid" in gesture.lower():
            symbols.append("F")  # F = fluid gesture
        else:
            symbols.append("-")

    # Motion origin
    motion = performance.get("motion_origin", "")
    if motion:
        if "wrist" in motion.lower() and "elbow" in motion.lower():
            symbols.append("W")  # W = wrist+elbow
        elif "wrist" in motion.lower():
            symbols.append("w")  # w = wrist only
        elif "elbow" in motion.lower():
            symbols.append("E")  # E = elbow only
        else:
            symbols.append("-")

    # Force profile
    force = performance.get("force_profile", "")
    if force:
        if "variable" in force.lower():
            symbols.append("V")  # V = variable force
        elif "constant" in force.lower():
            symbols.append("C")  # C = constant force
        else:
            symbols.append("-")

    return ":".join(symbols)

def performance_effect_symbol(perf_effect):
    """
    Convert performance_effect JSON into a compact symbolic string for rendering.

    Example input:
    {
        "energy_flow": "coherent",
        "expressiveness": "restrained_intense",
        "momentum": "internally_driven"
    }
    Output: "E:X:M"  (Energy:Expressiveness:Momentum)
    """

    symbols = []

    # Energy flow
    energy = perf_effect.get("energy_flow", "")
    if energy:
        if "coherent" in energy.lower():
            symbols.append("E")  # E = coherent energy
        elif "dispersed" in energy.lower():
            symbols.append("e")  # e = dispersed energy
        else:
            symbols.append("-")

    # Expressiveness
    express = perf_effect.get("expressiveness", "")
    if express:
        if "restrained" in express.lower():
            symbols.append("X")  # X = restrained expressiveness
        elif "intense" in express.lower():
            symbols.append("I")  # I = intense expressiveness
        else:
            symbols.append("-")

    # Momentum
    momentum = perf_effect.get("momentum", "")
    if momentum:
        if "internally" in momentum.lower():
            symbols.append("M")  # M = internally-driven
        elif "externally" in momentum.lower():
            symbols.append("O")  # O = externally-driven
        else:
            symbols.append("-")

    return ":".join(symbols)

def symbol_paper(paper):
    """
    Convert paper JSON into simple compact symbols.
    Use first letters for type/size/orientation.
    Example: A4 vertical silk -> A V S
    """
    if not paper:
        return "--"

    size_sym = paper.get("size", "--")[0].upper() if paper.get("size") else "-"
    orient_sym = paper.get("orientation", "--")[0].upper() if paper.get("orientation") else "-"
    type_sym = paper.get("type", "--")[0].upper() if paper.get("type") else "-"

    return f"{size_sym}{orient_sym}{type_sym}"  # e.g., "AVS"
def symbol_layout(layout):
    """
    Convert layout JSON into simple compact symbols.
    Example: top-to-bottom, right-to-left, line_length=12, paragraph_gap=2
    Output: T R 12 2
    """
    if not layout:
        return "--"

    dir_sym = layout.get("direction", "--")[0].upper() if layout.get("direction") else "-"
    line_dir_sym = layout.get("line_direction", "--")[0].upper() if layout.get("line_direction") else "-"
    line_len = str(layout.get("line_length", "-"))
    para_gap = str(layout.get("paragraph_gap", "-"))

    return f"{dir_sym}{line_dir_sym}{line_len}{para_gap}"  # e.g., "TR122"

def symbol_brush(brush):
    """
    Convert brush JSON into a single-letter symbol.
    Example: type="wolf" -> "W"
    """
    if not brush:
        return "-"
    
    brush_type = brush.get("type", "-")
    return brush_type[0].upper() if brush_type else "-"

def symbol_ink(ink):
    """
    Convert ink JSON into a single-letter symbol.
    Example: type="black" -> "B"
    """
    if not ink:
        return "-"
    
    ink_type = ink.get("type", "-")
    return ink_type[0].upper() if ink_type else "-"

def draw_whole_art(c, x, y, row_height, col_widths, Art_Whole):
    """
    Draw symbolic representation of a full calligraphy artwork (Art/Whole),
    centered vertically, with rhythm in the first column, including paper and layout,
    without zhangfa or line numbers.
    """

    # --- Setup ---
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 12)

    cursor_x = x + 6
    baseline_y = y - row_height / 2 - 4  # vertical centering

    # --- ① Rhythm (self_rhythm_time) first column ---
    rhythm = Art_Whole.get("rhythm", {})
    self_rhythm = rhythm.get("self_rhythm_time", 0)
    c.drawString(cursor_x, baseline_y, rhythm_symbol(self_rhythm))
    cursor_x += 42   # configurable width

    # paper
    c.drawString(cursor_x, baseline_y, symbol_paper(Art_Whole.get("paper")))
    cursor_x += col_widths.get("paper", 32)

    # layout
    c.drawString(cursor_x, baseline_y, symbol_layout(Art_Whole.get("layout")))
    cursor_x += col_widths.get("layout", 40)
    
    # --- Brush ---
    c.drawString(cursor_x, baseline_y, symbol_brush(Art_Whole.get("brush")))
    cursor_x += col_widths.get("brush", 20)

    # --- Ink ---
    c.drawString(cursor_x, baseline_y, symbol_ink(Art_Whole.get("ink")))
    cursor_x += col_widths.get("ink", 20)
 
    # --- ④ Pre-performance expression ---
    pre_expr = Art_Whole.get("pre_performance_expression", {})
    if pre_expr:
        expr_symbol = pre_expression_symbol(pre_expr)
        c.drawString(cursor_x, baseline_y, expr_symbol)
        cursor_x += col_widths.get("pre_expression", 62)

    # --- ⑤ Performance ---
    performance = Art_Whole.get("performance", {})
    if performance:
        perf_symbol = performance_symbol(performance)
        c.drawString(cursor_x, baseline_y, perf_symbol)
        cursor_x += col_widths.get("performance", 72)

    # --- ⑥ Performance effect ---
    perf_effect = Art_Whole.get("performance_effect", {})
    if perf_effect:
        effect_symbol = performance_effect_symbol(perf_effect)
        c.drawString(cursor_x, baseline_y, effect_symbol)
        cursor_x += col_widths.get("performance_effect", 22)

    
def draw_zhangfa_line(c, x, y, row_height, col_widths, zhangfa, line_number=None):
    """
    Draw symbolic Zhangfa header line (no text background), with proper vertical centering.
    Symbols:
      - Zhangfa self rhythm
      - Line direction
      - Character spacing
      - Character rhythm sequence
      - Line number immediately after rhythm symbols
    """

    # --- Skip background color ---
    # zhangfa_width = sum(col_widths.values())
    # c.setFillColor(colors.lightblue)
    # c.rect(x, y - row_height, zhangfa_width, row_height, fill=1, stroke=0)

    # --- Symbols ---
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 12)

    cursor_x = x + 6
    baseline_y = y - row_height / 2 - 4  # vertical center

    # ① Zhangfa self rhythm (time origin)
    c.drawString(cursor_x, baseline_y, rhythm_symbol(zhangfa.get("rhythm_beats", 2)))
    cursor_x += 22

    # ② Line number right after rhythm
    if line_number is not None:
        c.setFont("Helvetica-Bold", 12)
        c.drawString(cursor_x, baseline_y, f"{line_number}")
        cursor_x += 18  # spacing after number
        c.setFont("Helvetica", 12)

    # ③ Line direction
    c.drawString(cursor_x, baseline_y, direction_symbol(zhangfa.get("line_direction")))
    cursor_x += 22
    gesture = zhangfa.get("gesture")

    if gesture:
        draw_gesture = gesture_symbol(gesture)
        draw_gesture(
            c,
            cursor_x,
            baseline_y,
            col_widths.get("gesture", 40)
        )
    cursor_x += 22
     

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
 

from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

pdfmetrics.registerFont(TTFont("SimSun", "/System/Library/Fonts/STHeiti Medium.ttc"))  # Mac example
 
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Register a font that supports CJK characters
pdfmetrics.registerFont(TTFont("SimSun", "/System/Library/Fonts/STHeiti Light.ttc"))
def draw_stroke_art(c, x, y, height, stroke_art, width):
    """
    Draw stroke style info in the Stroke/Art column using only simple symbols.
    
    stroke_art: dict with keys like 'emotion', 'ink_state', 'artist_style'
    """
    # Text color
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 10)
    
    # Extract info
    emotion = stroke_art.get("emotion", "")
    ink_state = stroke_art.get("ink_state", "")
    artist_style = stroke_art.get("artist_style", "")
    
    # Map to simple symbols only
    emotion_symbols = {
        "restrained elegance": "~",
        "powerful": "#",
        "light": "*",
        "heavy": "■"
    }
    ink_symbols = {
        "dry": "-",
        "wet": "~",
        "dry-wet transition": "-~"
    }
    style_symbols = {
        "wangxizhi": "W",
        "other": "O"
    }
    
    # Build symbol-only text
    display_symbols = []
    if emotion in emotion_symbols:
        display_symbols.append(emotion_symbols[emotion])
    if ink_state in ink_symbols:
        display_symbols.append(ink_symbols[ink_state])
    if artist_style in style_symbols:
        display_symbols.append(style_symbols[artist_style])
    
    symbol_text = " ".join(display_symbols)
    
    # Draw symbols inside the cell
    c.drawString(x + 2, y - height/2 + 2, symbol_text)  

def draw_artist_gesture(c, x, y, width, height, gesture):
    """Draw artist action/gesture in the Gesture column."""
     
    c.rect(x, y - height, width, height, fill=1, stroke=0)
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 8)
    c.drawCentredString(x + width/2, y - height/2 + 2, gesture)


 
def draw_stroke_type(c, x, y, height, stroke_type, width):
    """
    Draw symbolic representation of a stroke type (like Wang Xizhi calligraphy strokes).
    stroke_type: "heng", "shu", "dian", "gou", "ti", "pie", "na",
                 "heng-zhe", "heng-zhe-gou",  "heng-zhe-heng-gou","heng-pie", etc.
    """
    c.setStrokeColor(colors.black)
    c.setLineWidth(1)

    # Center coordinates
    cx = x + width / 2
    cy = y - height / 2

    # Padding
    pad = 2
    w = width - 2*pad
    h = height - 2*pad

    t = stroke_type.lower()

    if t in ["heng", "horizontal"]:
        c.line(x + pad, cy, x + width - pad, cy)

    elif t in ["shu", "vertical"]:
        c.line(cx, y - pad, cx, y - height + pad)

    elif t in ["dian", "dot"]:
        # radius as fraction of cell size
        radius = min(width, height) / 6
        # center horizontally, slightly higher vertically
        cx = x + width / 2
        cy = y - height / 2 + height * 0.15   # move up 15% of cell height
        # draw filled dot
        c.circle(cx, cy, radius, fill=1)

    elif t in ["ldian", "longdot"]:
        # base size
        r = min(width, height)

        # oval dimensions (longer horizontally)
        w = r * 0.55
        h = r * 0.35

        # push to right-bottom
        cx = x + width * 0.60
        cy = y - height * 0.65

        c.saveState()
        c.translate(cx, cy)
        c.rotate(-25)  # slight downward-right slant
        c.ellipse(-w/2, -h/2, w/2, h/2, fill=1, stroke=0)
        c.restoreState() 

    elif t in ["gou", "hook"]:
        # vertical then small hook
        #c.line(cx, y - pad, cx, cy)
        c.line(cx, cy, cx + w / 4, cy - h / 6)

    elif t in ["ti", "rising"]:
        # upward diagonal stroke
        c.line(x + pad, y - height + pad, cx, y - pad)

    elif t in ["pie", "slant"]:
        # shorter downward-left stroke
        x_start = x + width - pad
        y_start = y - pad
        x_end = x + width/4       # shorter horizontal distance
        y_end = y - height/2      # shorter vertical distance
        c.line(x_start, y_start, x_end, y_end) 

    elif t in ["na", "bend"]:
        # longer diagonal downward-right, centered in cell
        start_x = x + w * 0.25   # start a bit from left quarter
        start_y = y - h * 0.25   # start slightly above center
        end_x = x + w * 0.75     # end near right edge
        end_y = y - h * 0.75     # end near bottom
        c.line(start_x, start_y, end_x, end_y) 

    elif t in ["heng-zhe"]:
        # horizontal then vertical
        c.line(x + pad, cy, x + width - pad, cy)
        c.line(x + width - pad, cy, x + width - pad, y - height + pad)

    elif t in ["heng-pie"]:
        # horizontal then slant
        c.line(x + pad, cy, x + width - pad, cy)
        c.line(x + width - pad, cy, x + pad, y - height + pad)
    elif t in ["heng-zhe-gou"]:
        """
        Horizontal, vertical down, then hook upward-left.
        Horizontal shorter, vertical longer, centered in cell.
        """
        # padding
        pad = 2
        w = width - 2*pad
        h_cell = height - 2*pad
        
        # vertical range
        vertical_start = y - height/2 + h_cell*0.2  # start lower than center
        vertical_end   = y - height/2 - h_cell*0.3  # longer vertical down

        # horizontal line (shorter, centered horizontally)
        hor_start_x = x + pad + w*0.1
        hor_end_x   = x + width - pad - w*0.1
        hor_y = vertical_start + h_cell*0.05  # slightly above vertical start
        c.line(hor_start_x, hor_y, hor_end_x, hor_y)

        # vertical fold
        vert_x = hor_end_x
        c.line(vert_x, hor_y, vert_x, vertical_end)

        # hook upward-left
        hook_end_x = vert_x - w/4
        hook_end_y = vertical_end + h_cell*0.15
        c.line(vert_x, vertical_end, hook_end_x, hook_end_y)
    
    elif t in ["heng-zhe-heng-gou"]:
        # Cell center and padding
        cx = x + width / 2
        cy =  y
        pad = 2
        w = width - 2*pad
        h = height - 2*pad

        # 1. First horizontal (slightly above center)
        h1_y = cy + h * 0.1
        c.line(x + pad, h1_y, x + width - pad - w/6, h1_y)

        # 2. Vertical fold (downwards)
        vert_x = x + width - pad - w/6
        v_end_y = h1_y - h * 0.4
        c.line(vert_x, h1_y, vert_x, v_end_y)

        # 3. Second horizontal (to the right)
        h2_end_x = vert_x + w/4
        c.line(vert_x, v_end_y, h2_end_x, v_end_y)

        # 4. Hook (upward-left)
        hook_end_x = h2_end_x - w/6
        hook_end_y = v_end_y + h/8
        c.line(h2_end_x, v_end_y, hook_end_x, hook_end_y) 
    else:
        # default: simple diagonal
        c.line(x + pad, y - pad, x +   pad, y -   pad) 

from reportlab.lib import colors
 
 
def draw_bezier_stroke(c, x, y, stroke, width=20, height=10):
    """
    Draw a calligraphic stroke as Bézier.
    - If 'segments' exist, draw each segment normally.
    - Else, draw a single slightly different Bézier stroke.
    """
    import random
    c.setStrokeColor(colors.black)

    def generate_control_points(start, end, variance=2):
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        c1 = (start[0] + dx * 0.3 + random.uniform(-variance, variance),
              start[1] + dy * 0.3 + random.uniform(-variance, variance))
        c2 = (start[0] + dx * 0.7 + random.uniform(-variance, variance),
              start[1] + dy * 0.7 + random.uniform(-variance, variance))
        return c1, c2

    if "segments" in stroke:
        c.setLineWidth(1.2)  # normal thickness
        for seg in stroke["segments"]:
            start = seg.get("start", (0,0))
            end = seg.get("end", (width, height))
            c1 = seg.get("control1")
            c2 = seg.get("control2")
            if not (c1 and c2):
                c1, c2 = generate_control_points(start, end)

            c.bezier(
                start[0]+x, start[1]+y,
                c1[0]+x, c1[1]+y,
                c2[0]+x, c2[1]+y,
                end[0]+x, end[1]+y
            )
    else:
        # Slightly different style for single-stroke case
        c.setLineWidth(0.8)  # thinner
        c.setStrokeColor(colors.darkgrey)  # lighter
        start = stroke.get("start", (0,0))
        end = stroke.get("end", (width, height))
        # slightly more variance for single-stroke
        c1, c2 = generate_control_points(start, end, variance=4)

        c.bezier(
            start[0]+x, start[1]+y,
            c1[0]+x, c1[1]+y,
            c2[0]+x, c2[1]+y,
            end[0]+x, end[1]+y
        )
 
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
def draw_character_structure(c, x, y, width, height, structure):
    """
    Draw character structure:
      - First row: character_size with symbol
      - Subsequent rows: each defined connection in JSON
    """
    connections = structure.get("connections", {})
    character_size = structure.get("character_size", 1.0)  # default to 1.0

    c.setFont("Helvetica", 8)
    c.setFillColor(colors.black)

    # Marker symbols
    marker_symbols = {
        "dot": "•",
        "square": "■",
        "line": "|"
    }

    # Connection type mapping
    marker_map = {
        "start_start": ("dot", "dot"),
        "end_start": ("square", "dot"),
        "end_end": ("square", "square"),
        "start_end": ("dot", "square"),
        "middle_start": ("line", "dot"),
        "middle_end": ("line", "square"),
        "end_middle": ("square", "line"),
        "start_middle": ("dot", "line")
    }

    # -------------------------
    # 1. First row: character_size
    # -------------------------
    size_symbol = "%"  # example symbol for character_size
    label_size = f"{size_symbol} size={character_size*100}"
    c.drawCentredString(x + width/2, y - 6, label_size)  # 6pt offset for first row

    # Start drawing connections below
    current_y = y - 16  # leave space after first row

    # 2. Draw each connection one by one
    for conn_type, (start_kind, end_kind) in marker_map.items():
        conn_list = connections.get(conn_type)
        if not conn_list:
            continue  # skip empty or None

        for pair in conn_list:
            if not pair or len(pair) < 2:
                continue
            start_idx, end_idx = pair

            # Build label string
            label = f"{marker_symbols[start_kind]}---{marker_symbols[end_kind]}({start_idx},{end_idx})"

            # Draw label centered horizontally
            c.drawCentredString(x + width/2, current_y, label)

            # Move down for next row dynamically
            current_y -= 10  # adjust spacing as needed
# -----------------------------
# Helper functions for each column
# -----------------------------

def draw_rhythm(c, x, y_top, row_height, rhythm_value, col_width):
    c.setFont("Helvetica", 8)
    c.drawCentredString(x + col_width/2, y_top - row_height/2 + 3, rhythm_symbol(rhythm_value))

def draw_stroke_number(c, x, y_top, row_height, stroke_idx, col_width):
    c.setFont("Helvetica", 8)
    c.drawCentredString(x + col_width/2, y_top - row_height/2 + 3, str(stroke_idx))

def draw_stroke_coordinates(c, x, y_top, row_height, stroke, col_width):
    c.setFont("Helvetica", 6)
    coord_parts = []
    if "segments" in stroke and stroke["segments"]:
        for seg in stroke["segments"]:
            s = tuple(seg.get("start", [0,0]))
            e = tuple(seg.get("end", [0,0]))
            coord_parts.append(f"{s}→{e}")
    else:
        s = tuple(stroke.get("start", [0,0]))
        e = tuple(stroke.get("end", [0,0]))
        coord_parts.append(f"{s}→{e}")
    coord_text = ", ".join(coord_parts)
    c.drawString(x + 2, y_top - row_height/2 + 3, coord_text)

 
 
def draw_artist_action(c, x, y_top, row_height, action, col_width):
    """
    Draw artist action as symbols in the cell.
    Supports compound actions separated by spaces or dashes, e.g., "slow press-lift".
    """
    action_symbols = {
        "soft": "~",
        "slow": "*",
        "press": "#",
        "lift": "^",
        "slide": "-",
        "flick": ">",
        "dot": ".",
        "hook": "⤴"   # simple arrow symbol most fonts support
    }
    # Normalize and split the action into parts
    parts = action.replace("-", " ").split()
    symbols = [action_symbols.get(p.lower(), p) for p in parts]
    symbol_text = " ".join(symbols)

    # Draw the symbols
    c.setFont("Helvetica", 8)
    c.setFillColor(colors.black)
    c.drawString(x + 2, y_top - row_height/2 + 3, symbol_text) 

def draw_character_column(c, x, y, char, width, height):
    c.setFont("SimSun", 20)  # Use the registered Chinese font
    # center vertically
    c.drawCentredString(x + width/2, y - height/2 + 4, char)  


def draw_character_block(c, x, y, char_entry, row_height, col_widths):
    """
    Draw a character block with all strokes, structure, and character.
    Uses modular helper functions for each column:
      rhythm | stroke number | stroke type | stroke coordinates | stroke/art | artist action | structure | character
    """
    strokes = char_entry.get("strokes", [])
    n_strokes = max(len(strokes), 1)
    char_block_height = n_strokes * row_height
    total_width = sum(col_widths.values())

   # 1. Draw structure / character as background
    x_struct = x + total_width - col_widths["character"] - col_widths["structure"]
    draw_character_structure(
        c, x_struct, y, col_widths["structure"],
        char_block_height, char_entry.get("Structure", {})
    )
    x_char = x + total_width - col_widths["character"]
    draw_character_column(
        c, x_char, y, char_entry.get("character", "?"),
        col_widths["character"], char_block_height
    )
    # Draw each stroke row
    for idx, stroke in enumerate(strokes):
        row_y_top = y - idx * row_height
        cursor_x = x

        # 1. Rhythm
        draw_rhythm(
            c, cursor_x, row_y_top, row_height,
            stroke.get("rhythm", 1), col_widths["rhythm"]
        )
        cursor_x += col_widths["rhythm"]

        # 2. Stroke number
        draw_stroke_number(
            c, cursor_x, row_y_top, row_height,
            stroke.get("index", idx+1), col_widths["stroke_number"]
        )
        cursor_x += col_widths["stroke_number"]

        # 3. Stroke type
        draw_stroke_type(
            c, cursor_x, row_y_top, row_height,
            stroke.get("stroke_type", ""), col_widths["stroke_type"]
        )
        cursor_x += col_widths["stroke_type"]

        # 4. Stroke coordinates
        draw_stroke_coordinates(
            c, cursor_x, row_y_top, row_height,
            stroke, col_widths.get("stroke_ordinators", 50)
        )
        cursor_x += col_widths.get("stroke_ordinators", 50)

        # 5. Stroke art
        draw_stroke_art(
            c, cursor_x, row_y_top, row_height,
            stroke.get("art", {}), col_widths["stroke_art"]
        )
        cursor_x += col_widths["stroke_art"]

        # 6. Artist action
        draw_artist_action(
            c, cursor_x, row_y_top, row_height,
            stroke.get("artist_action", ""), col_widths["artist_action"]
        )
        cursor_x += col_widths["artist_action"]
 

    return char_block_height 

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))  # Simplified Chinese 
def render_score_pdf_with_char_left_old(score_json, output_pdf="shu_dao_score_char_left_bezier.pdf"):
    c = canvas.Canvas(output_pdf, pagesize=A4)
    width, height = A4
    margin_x, margin_y = 50, 50
    row_height = 20
    extra_char_spacing = 10

    # Column widths
    col_widths = {
        "rhythm": 20,
        "stroke_number": 20,
        "stroke_type": 16,
        "stroke_ordinators": 160,
        "stroke_art": 80,
        "artist_action": 80,
        "structure": 60,
        "character": 30
    }

    # --- Page 1: descriptive notes ---
    y_pos = height - margin_y
  
    c.setFont("Helvetica-Bold", 14)
    
    c.drawString(margin_x, y_pos, "Descriptive Notes")
    y_pos -= 30

    for section_name, section_data in score_json.get("descriptive", {}).items():
        # Section header
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin_x, y_pos, f"{section_name}")
        y_pos -= 18

        c.setFont("Helvetica", 11)

        if isinstance(section_data, dict):
            for k, v in section_data.items():
                if isinstance(v, dict):
                    # nested dict → expand
                    c.drawString(margin_x + 20, y_pos, f"{k}:")
                    y_pos -= 16
                    for kk, vv in v.items():
                        c.drawString(margin_x + 40, y_pos, f"{kk}: {vv}")
                        y_pos -= 14
                else:
                    c.drawString(margin_x + 20, y_pos, f"{k}: {v}")
                    y_pos -= 16
        else:
            # fallback (string / number)
            c.drawString(margin_x + 20, y_pos, str(section_data))
            y_pos -= 16

        y_pos -= 10  # space between sections


    # -----------------------------
    # Paragraph preview
    # -----------------------------
    c.setFont("STSong-Light", 16)
    c.drawString(margin_x, y_pos, "Paragraph")
    y_pos -= 26

    
    # ---- spacing after divider ----
    y_pos -= 20

    for line in score_json.get("paragraph", []):
        c.drawString(margin_x + 20, y_pos, line)
        y_pos -= 24

    # ---- spacing before divider ----
    y_pos -= 10

    # ---- long horizontal line ----
    c.setLineWidth(1)
    c.setStrokeColor(colors.black)
    c.line(
        margin_x,                # start x
        y_pos,                   # y
        page_width - margin_x,   # end x
        y_pos
    )

    # extra space before score body


    y_pos -= 20    
    # --- Draw whole/art immediately after descriptive notes ---
    art_whole = score_json.get("Art/Whole")
    if art_whole:
        draw_whole_art(c, margin_x, y_pos, row_height, col_widths, art_whole)
    else:
        print("Art/Whole missing!") 
      
    y_pos -= 20    
    # --- Draw lines   ---
    current_y = height - margin_y  # top of page
     
    for line in score_json.get("lines", []):
        y = y_pos
        x = margin_x

        # Zhangfa header
        draw_zhangfa_line(c, x, y, row_height, col_widths, line["Zhangfa"], line_number=line.get("line_number", 1))
        y -= row_height + extra_char_spacing

        for item in line.get("sequence", []):
            

            if current_y < margin_y + row_height:
                    c.showPage()
                    current_y = height - margin_y  # reset to top of new page
            current_y -= char_block_height + extra_char_spacing  # update position after drawing
            
            if item["type"] == "character":
                char_block_height = draw_character_block(c, x, y, item, row_height, col_widths)
                y -= char_block_height + extra_char_spacing
            elif item["type"] == "interval":
               draw_interval_block(c, x, y, row_height, col_widths, item)
               y -= row_height + extra_char_spacing
                 

        y_pos = y - extra_char_spacing

    # -----------------------------
    # Draw ending long horizontal line
    # -----------------------------
    c.setLineWidth(1)
    c.setStrokeColor(colors.black)

    # Use current y_pos, but leave a small margin at bottom
    line_y = max(margin_y / 2, current_y - 5)  # 5pt below last block, or minimum margin
    c.line(margin_x, line_y, width - margin_x, line_y)

    c.save()
    print(f"PDF saved: {output_pdf}")




from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors

def render_score_pdf_with_char_left(score_json, output_pdf="shu_dao_score_char_left_bezier.pdf"):
    c = canvas.Canvas(output_pdf, pagesize=A4)
    width, height = A4
    margin_x, margin_y = 50, 50
    row_height = 20
    extra_char_spacing = 10

    # Column widths
    col_widths = {
        "rhythm": 20,
        "stroke_number": 20,
        "stroke_type": 16,
        "stroke_ordinators": 160,
        "stroke_art": 80,
        "artist_action": 80,
        "structure": 60,
        "character": 30
    }

    # --- Page 1: descriptive notes ---
    current_y = height - margin_y
    c.setFont("Helvetica-Bold", 14)
    c.drawString(margin_x, current_y, "Descriptive Notes")
    current_y -= 30

    for section_name, section_data in score_json.get("descriptive", {}).items():
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin_x, current_y, f"{section_name}")
        current_y -= 18
        c.setFont("Helvetica", 11)

        if isinstance(section_data, dict):
            for k, v in section_data.items():
                if isinstance(v, dict):
                    c.drawString(margin_x + 20, current_y, f"{k}:")
                    current_y -= 16
                    for kk, vv in v.items():
                        c.drawString(margin_x + 40, current_y, f"{kk}: {vv}")
                        current_y -= 14
                else:
                    c.drawString(margin_x + 20, current_y, f"{k}: {v}")
                    current_y -= 16
        else:
            c.drawString(margin_x + 20, current_y, str(section_data))
            current_y -= 16

        current_y -= 10

    # Paragraph preview
    c.setFont("STSong-Light", 16)
    c.drawString(margin_x, current_y, "Paragraph")
    current_y -= 26
    current_y -= 20

    for line in score_json.get("paragraph", []):
        c.drawString(margin_x + 20, current_y, line)
        current_y -= 24
    current_y -= 10

    # Long horizontal line after descriptive notes
    c.setLineWidth(1)
    c.setStrokeColor(colors.black)
    c.line(margin_x, current_y, width - margin_x, current_y)
    current_y -= 20

    # --- Draw whole/art immediately after descriptive notes ---
    art_whole = score_json.get("Art/Whole")
    if art_whole:
        # Estimate art height for page break
        art_height = row_height * 3  # adjust based on draw_whole_art
        if current_y - art_height < margin_y:
            c.showPage()
            current_y = height - margin_y
        draw_whole_art(c, margin_x, current_y, row_height, col_widths, art_whole)
        current_y -= art_height + 10
    else:
        print("Art/Whole missing!")

    # --- Draw all lines and character blocks ---
    for line in score_json.get("lines", []):
        # Draw Zhangfa header
        if current_y - row_height < margin_y:
            c.showPage()
            current_y = height - margin_y
        draw_zhangfa_line(c, margin_x, current_y, row_height, col_widths, line["Zhangfa"], line_number=line.get("line_number", 1))
        current_y -= row_height + extra_char_spacing

        for item in line.get("sequence", []):
            # Determine block height before drawing
            if item["type"] == "character":
                n_strokes = max(len(item.get("strokes", [])), 1)
                char_block_height = n_strokes * row_height + row_height * 0.2  # extra for long strokes
                if current_y - char_block_height < margin_y:
                    c.showPage()
                    current_y = height - margin_y
                draw_character_block(c, margin_x, current_y, item, row_height, col_widths)
                current_y -= char_block_height + extra_char_spacing
            elif item["type"] == "interval":
                if current_y - row_height < margin_y:
                    c.showPage()
                    current_y = height - margin_y
                draw_interval_block(c, margin_x, current_y, row_height, col_widths, item)
                current_y -= row_height + extra_char_spacing

    
    # -----------------------------
    # Draw horizontal line after all content
    # -----------------------------
    line_y = current_y - 10  # gap after last block
    if line_y < margin_y:
        line_y = margin_y + 5  # avoid too close to bottom
    c.setLineWidth(1)
    c.setStrokeColor(colors.black)
    c.line(margin_x, line_y, width - margin_x, line_y)

    c.save()
    print(f"PDF saved: {output_pdf}")

from xml.etree.ElementTree import Element, SubElement, ElementTree
from xml.etree.ElementTree import Element, SubElement, ElementTree
from xml.etree.ElementTree import SubElement

from xml.etree.ElementTree import Element, SubElement, ElementTree

# --- 1. Map logical stroke coordinates to SVG pixels ---
def map_point(grid_pt, char_size):
    """
    Map a point from 9x9 grid to character box coordinates.
    
    grid_pt: [row, col] in 9x9 grid (1-based, top-left origin)
    char_size: size (width=height) of character box in pixels
    Returns: (x, y) in pixels
    """
    GRID = 9.0
    row, col = grid_pt
    
    # Scale 1-9 grid to box size
    px = ((col - 1) / (GRID - 1)) * char_size
    py = ((row - 1) / (GRID - 1)) * char_size  # top-left origin
    
    return px, py

# --- 2. Draw a single stroke --- 

def get_anchor(stroke, which, size):
    if "segments" in stroke:
        if which == "start":
            pt = stroke["segments"][0]["start"]
        else:
            pt = stroke["segments"][-1]["end"]
    else:
        pt = stroke[which]
    return map_point(pt, size)
def compute_endpoint_override(stroke, connections, size):
    idx = stroke["index"]
    override_start = None
    override_end = None

    if not connections:
        return override_start, override_end

    for conn_type, pairs in connections.items():
        a, _ = conn_type.split("_")  # start / end
        for i, _ in pairs:
            if i == idx:
                pt = get_anchor(stroke, a, size)
                if a == "start":
                    override_start = pt
                else:
                    override_end = pt

    return override_start, override_end

from math import cos, sin, radians
from xml.etree.ElementTree import SubElement

from xml.etree.ElementTree import SubElement
from math import cos, sin, radians
import random

def draw_variable_width_bezier(svg_group, path_d, max_w, min_w, layers=6, base_opacity=1.0):
    """
    Draw a Bezier path with variable width along the path.
    base_opacity: multiply stroke opacity for dry/wet effect
    """
    if layers < 1:
        layers = 1

    for i in range(layers):
        if layers == 1:
            t = 0.0
        else:
            t = i / (layers - 1)
        # Linear interpolation of width
        width = max_w * (1 - t) + min_w * t

        # Optional opacity taper
        opacity = base_opacity * (1 - t*0.5)  # slightly fade along stroke

        SubElement(
            svg_group,
            "path",
            d=path_d,
            fill="none",
            stroke="black",
            **{
                "stroke-width": str(width),
                "stroke-linecap": "round",
                "stroke-linejoin": "round",
                "stroke-opacity": str(opacity)
            }
        ) 

import random
from xml.etree.ElementTree import SubElement

def draw_ink_jitter(svg_group, path_d, base_w, ink_state=""):
    """
    Simulate ink dry–wet texture by layering jittered strokes.
    """

    if not ink_state:
        return

    if "wet" in ink_state:
        layers = 3
        jitter = 0.8
        opacity = 0.25
    elif "dry" in ink_state:
        layers = 5
        jitter = 1.6
        opacity = 0.18
    else:  # dry–wet transition
        layers = 4
        jitter = 1.2
        opacity = 0.22

    for _ in range(layers):
        dx = random.uniform(-jitter, jitter)
        dy = random.uniform(-jitter, jitter)
        w  = base_w * random.uniform(0.7, 1.1)

        SubElement(
            svg_group,
            "path",
            d=path_d,
            fill="none",
            stroke="black",
            opacity=str(opacity),
            transform=f"translate({dx:.2f},{dy:.2f})",
            **{
                "stroke-width": f"{w:.2f}",
                "stroke-linecap": "round",
                "stroke-linejoin": "round"
            }
        )
 

def simulate_gesture(points, pressures, step=1.8):
    """
    Convert gesture control points into ink samples.
    """
    samples = []
    ink = 1.0

    for i in range(len(points) - 1):
        (x0, y0), (x1, y1) = points[i], points[i + 1]
        p0, p1 = pressures[i], pressures[i + 1]

        dist = ((x1-x0)**2 + (y1-y0)**2) ** 0.5
        n = max(int(dist / step), 1)

        for j in range(n):
            t = j / n
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            p = p0 + (p1 - p0) * t

            speed = dist / n
            r = p * 6 / (1 + speed * 0.15)

            samples.append({
                "x": x,
                "y": y,
                "r": r,
                "opacity": max(0.08, ink)
            })

            ink -= 0.002

    return samples 


def render_ink(svg_group, samples):
    for s in samples:
        SubElement(
            svg_group,
            "circle",
            cx=f"{s['x']:.2f}",
            cy=f"{s['y']:.2f}",
            r=f"{s['r']:.2f}",
            fill="black",
            opacity=f"{s['opacity']:.2f}"
        )

import random
from math import cos, sin, radians

def draw_dian(svg_group, stroke, connections, size, stroke_width=2):
    x, y = map_point(stroke["start"], size)

    angle = radians(35)
    length = stroke_width * 6

    end = (
        x + cos(angle) * length,
        y + sin(angle) * length
    )

    # Gesture: press → lift
    points = [
        (x, y),
        (
            x + (end[0] - x) * 0.4,
            y + (end[1] - y) * 0.3
        ),
        end
    ]

    pressures = [1.2, 0.8, 0.3]

    samples = simulate_gesture(points, pressures)
    render_ink(svg_group, samples)

def draw_dian_old(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw a calligraphic dot with wet-dry effect (like Wang Xizhi).
    """
    x, y = map_point(stroke["start"], size)

    # Main angle & length for the dot stroke
    angle = radians(45)
    length = stroke_width * 4.0

    dx = cos(angle) * length
    dy = sin(angle) * length

    # Control point for Bezier: slight curve to mimic press-lift
    cx = x + dx * 0.35
    cy = y + dy * 0.15

    # Base Bezier path
    d = f"M {x:.2f},{y:.2f} Q {cx:.2f},{cy:.2f} {x+dx:.2f},{y+dy:.2f}"

    # Wet-dry layers: start thick & smooth, end thin & jittery
    layers = 6
    for i in range(layers):
        t = i / (layers - 1)
        # Width decreases from max to min
        width = stroke_width * (1.5 - 0.8 * t)
        # Slight jitter for dry ink at the tip
        jitter_x = random.uniform(-0.5, 0.5) * t * stroke_width
        jitter_y = random.uniform(-0.5, 0.5) * t * stroke_width

        # Create a slightly offset path for jitter
        d_jitter = f"M {x+jitter_x:.2f},{y+jitter_y:.2f} " \
                   f"Q {cx+jitter_x:.2f},{cy+jitter_y:.2f} " \
                   f"{x+dx+jitter_x:.2f},{y+dy+jitter_y:.2f}"

        draw_variable_width_bezier(
            svg_group,
            d_jitter,
            max_w=width,
            min_w=width*0.4,
            layers=1
        ) 

def draw_longdian(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw a long calligraphic dot:
    - slightly slanted toward bottom-right (more horizontal)
    - thick at start, tapering at tip
    - wet-dry jitter for natural ink effect
    """
    x, y = map_point(stroke["start"], size)

    # Angle slightly to right
    angle = radians(35)  # more horizontal
    length = stroke_width * 10.0  # long dot

    dx = cos(angle) * length
    dy = sin(angle) * length

    # Control point for slight curve
    cx = x + dx * 0.45
    cy = y + dy * 0.25

    # Base Bezier path
    d = f"M {x:.2f},{y:.2f} Q {cx:.2f},{cy:.2f} {x+dx:.2f},{y+dy:.2f}"

    # Wet-dry layers: thick at start, thin at tip, jitter for natural ink
    layers = 6
    for i in range(layers):
        t = i / (layers - 1)
        width = stroke_width * (2.5 - 1.2 * t)  # start thicker, taper more
        jitter_x = random.uniform(-0.8, 0.8) * t * stroke_width
        jitter_y = random.uniform(-0.8, 0.8) * t * stroke_width

        d_jitter = f"M {x+jitter_x:.2f},{y+jitter_y:.2f} " \
                   f"Q {cx+jitter_x:.2f},{cy+jitter_y:.2f} " \
                   f"{x+dx+jitter_x:.2f},{y+dy+jitter_y:.2f}"

        draw_variable_width_bezier(
            svg_group,
            d_jitter,
            max_w=width,
            min_w=width * 0.3,
            layers=1,
            base_opacity=1.0 - 0.2*t  # slightly fade toward tip
        ) 

def draw_heng(svg_group, stroke, connections, size, stroke_width=2):
    sx, sy = map_point(stroke["start"], size)
    ex, ey = map_point(stroke["end"], size)

    lift = size * 0.03
    points = [
        (sx, sy),
        ((sx + ex)/2, sy - lift),
        (ex, ey)
    ]

    pressures = [0.7, 1.1, 0.6]

    samples = simulate_gesture(points, pressures)
    render_ink(svg_group, samples)

def draw_heng_old(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw a horizontal stroke (heng) with:
    - variable width (press → lift)
    - subtle Bezier curvature
    - dry–wet ink jitter
    """
    sx, sy = map_point(stroke["start"], size)
    ex, ey = map_point(stroke["end"], size)

    # --- 1. Slight upward tension (Wang Xizhi style) ---
    dx = ex - sx
    cx = sx + dx * 0.5
    cy = sy - size * 0.03   # subtle lift, not flat mechanical

    # Bezier path
    d = (
        f"M {sx:.2f},{sy:.2f} "
        f"Q {cx:.2f},{cy:.2f} {ex:.2f},{ey:.2f}"
    )

    # --- 2. Main stroke: variable width ---
    draw_variable_width_bezier(
        svg_group,
        d,
        max_w=stroke_width * 2.6,   # press
        min_w=stroke_width * 0.8,   # lift
        layers=6,
        base_opacity=0.95
    )

    # --- 3. Ink texture (dry–wet) ---
    ink_state = stroke.get("art", {}).get("ink_state", "")
    draw_ink_jitter(
        svg_group,
        d,
        base_w=stroke_width * 2.0,
        ink_state=ink_state
    )
 
def draw_shu(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw a vertical stroke (shu) with calligraphy feeling:
    - lighter start
    - heavier end (gravity)
    - optional ink dry–wet texture
    """
    sx, sy = map_point(stroke["start"], size)
    ex, ey = map_point(stroke["end"], size)

    # Ensure top → bottom
    if sy > ey:
        sy, ey = ey, sy

    ink_state = stroke.get("art", {}).get("ink_state", "")

    # Core stroke (main body)
    path_d = f"M {sx:.2f} {sy:.2f} L {ex:.2f} {ey:.2f}"

    SubElement(
        svg_group,
        "path",
        d=path_d,
        fill="none",
        stroke="black",
        **{
            "stroke-width": str(stroke_width),
            "stroke-linecap": "round",
            "stroke-linejoin": "round"
        }
    )

    # Ink texture (dry / wet / transition)
    draw_ink_jitter(
        svg_group,
        path_d,
        base_w=stroke_width,
        ink_state=ink_state
    )

    # Slight bottom ink pooling (very subtle)
    SubElement(
        svg_group,
        "circle",
        cx=str(ex),
        cy=str(ey),
        r=str(stroke_width * 0.35),
        fill="black",
        opacity="0.35"
    ) 
 
def draw_pie(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw a left-falling stroke (pie):
    - heavy press at start
    - accelerating diagonal
    - light, sharp lift at end
    """
    sx, sy = map_point(stroke["start"], size)
    ex, ey = map_point(stroke["end"], size)

    ink_state = stroke.get("art", {}).get("ink_state", "")

    # Control point for acceleration (curve, not straight)
    cx = sx - (sx - ex) * 0.35
    cy = sy + (ey - sy) * 0.35

    # Main stroke body (Bezier)
    path_d = (
        f"M {sx:.2f} {sy:.2f} "
        f"Q {cx:.2f} {cy:.2f} {ex:.2f} {ey:.2f}"
    )

    # Core stroke
    SubElement(
        svg_group,
        "path",
        d=path_d,
        fill="none",
        stroke="black",
        **{
            "stroke-width": str(stroke_width * 1.15),  # heavier start
            "stroke-linecap": "round",
            "stroke-linejoin": "round"
        }
    )

    # Ink texture
    draw_ink_jitter(
        svg_group,
        path_d,
        base_w=stroke_width,
        ink_state=ink_state
    )

    # Sharp lift tail (thin, fast exit)
    tail_len = stroke_width * 1.6
    SubElement(
        svg_group,
        "line",
        x1=str(ex),
        y1=str(ey),
        x2=str(ex - tail_len),
        y2=str(ey + tail_len * 0.4),
        stroke="black",
        **{
            "stroke-width": str(stroke_width * 0.35),
            "stroke-linecap": "round",
            "opacity": "0.85"
        }
    )

def draw_na(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw a right-falling stroke (na):
    - restrained start
    - increasing pressure
    - heavy, settled ending
    """
    sx, sy = map_point(stroke["start"], size)
    ex, ey = map_point(stroke["end"], size)

    ink_state = stroke.get("art", {}).get("ink_state", "")

    # Control point: slow start, outward expansion
    cx = sx + (ex - sx) * 0.55
    cy = sy + (ey - sy) * 0.45

    path_d = (
        f"M {sx:.2f} {sy:.2f} "
        f"Q {cx:.2f} {cy:.2f} {ex:.2f} {ey:.2f}"
    )

    # Main body — slightly growing pressure
    SubElement(
        svg_group,
        "path",
        d=path_d,
        fill="none",
        stroke="black",
        **{
            "stroke-width": str(stroke_width * 0.9),
            "stroke-linecap": "round",
            "stroke-linejoin": "round"
        }
    )

    # Ink texture / dry–wet variation
    draw_ink_jitter(
        svg_group,
        path_d,
        base_w=stroke_width,
        ink_state=ink_state
    )

    # Heavy foot (捺脚) — short thick press
    foot_len = stroke_width * 2.0
    SubElement(
        svg_group,
        "line",
        x1=str(ex),
        y1=str(ey),
        x2=str(ex + foot_len),
        y2=str(ey),
        stroke="black",
        **{
            "stroke-width": str(stroke_width * 1.4),
            "stroke-linecap": "round",
            "opacity": "0.95"
        }
    ) 



# --- Combined strokes ---
def draw_heng_zhe(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw heng-zhe (horizontal → vertical) with rounded turn and pressure change.
    """
    segs = stroke.get("segments", [])
    if len(segs) < 2:
        return  # invalid

    # Segment 1: heng
    h_start = map_point(segs[0]["start"], size)
    h_end   = map_point(segs[0]["end"], size)

    # Segment 2: zhe (vertical)
    v_start = map_point(segs[1]["start"], size)
    v_end   = map_point(segs[1]["end"], size)

    # Turn control point (rounded corner)
    # Pull slightly inward to avoid sharp angle
    cx = h_end[0] + (v_end[0] - h_end[0]) * 0.15
    cy = h_end[1] + (v_end[1] - h_end[1]) * 0.15

    # Build Bezier path
    d = (
        f"M {h_start[0]:.2f} {h_start[1]:.2f} "
        f"L {h_end[0]:.2f} {h_end[1]:.2f} "
        f"Q {cx:.2f} {cy:.2f} {v_start[0]:.2f} {v_start[1]:.2f} "
        f"L {v_end[0]:.2f} {v_end[1]:.2f}"
    )

    # Main stroke
    SubElement(
        svg_group,
        "path",
        d=d,
        fill="none",
        stroke="black",
        **{
            "stroke-width": str(stroke_width),
            "stroke-linecap": "round",
            "stroke-linejoin": "round"
        }
    )

    # Optional ink texture
    ink_state = stroke.get("art", {}).get("ink_state", "")
    draw_ink_jitter(
        svg_group,
        d,
        base_w=stroke_width,
        ink_state=ink_state
    ) 
 

def draw_heng_pie(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw heng-pie (horizontal → left-falling) as ONE flowing stroke.
    """
    segs = stroke.get("segments", [])
    if len(segs) < 2:
        return

    # Horizontal segment
    h_start = map_point(segs[0]["start"], size)
    h_end   = map_point(segs[0]["end"], size)

    # Pie segment
    p_start = map_point(segs[1]["start"], size)
    p_end   = map_point(segs[1]["end"], size)

    # --- Calligraphic control ---
    # Turn control: pull slightly upward to "lift" before pie
    turn_cx = h_end[0] - (h_end[0] - p_end[0]) * 0.15
    turn_cy = h_end[1] - stroke_width * 0.6

    # Pie sweep control (flying tail)
    sweep_cx = (p_start[0] + p_end[0]) / 2 - stroke_width
    sweep_cy = (p_start[1] + p_end[1]) / 2 + stroke_width

    # Build smooth Bezier path
    d = (
        f"M {h_start[0]:.2f} {h_start[1]:.2f} "
        f"L {h_end[0]:.2f} {h_end[1]:.2f} "
        f"Q {turn_cx:.2f} {turn_cy:.2f} {p_start[0]:.2f} {p_start[1]:.2f} "
        f"Q {sweep_cx:.2f} {sweep_cy:.2f} {p_end[0]:.2f} {p_end[1]:.2f}"
    )

    # Main stroke
    SubElement(
        svg_group,
        "path",
        d=d,
        fill="none",
        stroke="black",
        **{
            "stroke-width": str(stroke_width),
            "stroke-linecap": "round",
            "stroke-linejoin": "round"
        }
    )

    # Optional ink texture (dry-wet effect)
    ink_state = stroke.get("art", {}).get("ink_state", "")
    draw_ink_jitter(
        svg_group,
        d,
        base_w=stroke_width,
        ink_state=ink_state
    ) 
 

def draw_heng_zhe_gou(svg_group, stroke, connections, size, stroke_width=2):
    pts = []
    prs = []

    for seg in stroke["segments"]:
        pts.append(map_point(seg["start"], size))
        prs.append(seg.get("pressure", 1.0))

    pts.append(map_point(stroke["segments"][-1]["end"], size))
    prs.append(0.3)  # lift at hook end

    samples = simulate_gesture(pts, prs)
    render_ink(svg_group, samples)
     
def draw_heng_zhe_gou_old(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw heng-zhe-gou (horizontal → turning → hook)
    as a single flowing stroke with calligraphic turn.
    """
    segs = stroke.get("segments", [])
    if len(segs) < 3:
        return  # must have horizontal, turn, hook

    # --- Map points ---
    h_start = map_point(segs[0]["start"], size)
    h_end   = map_point(segs[0]["end"], size)

    zhe_start = map_point(segs[1]["start"], size)
    zhe_end   = map_point(segs[1]["end"], size)

    gou_start = map_point(segs[2]["start"], size)
    gou_end   = map_point(segs[2]["end"], size)

    # --- Turn control ---
    turn_cx = (h_end[0] + zhe_end[0]) / 2
    turn_cy = h_end[1] - stroke_width * 0.5  # lift slightly

    # --- Hook control ---
    hook_cx = (zhe_end[0] + gou_end[0]) / 2 - stroke_width
    hook_cy = (zhe_end[1] + gou_end[1]) / 2 + stroke_width

    # --- Build path ---
    d = (
        f"M {h_start[0]:.2f} {h_start[1]:.2f} "
        f"L {h_end[0]:.2f} {h_end[1]:.2f} "
        f"Q {turn_cx:.2f} {turn_cy:.2f} {zhe_end[0]:.2f} {zhe_end[1]:.2f} "
        f"Q {hook_cx:.2f} {hook_cy:.2f} {gou_end[0]:.2f} {gou_end[1]:.2f}"
    )

    SubElement(
        svg_group,
        "path",
        d=d,
        fill="none",
        stroke="black",
        **{
            "stroke-width": str(stroke_width),
            "stroke-linecap": "round",
            "stroke-linejoin": "round"
        }
    )

    # Optional ink jitter for dry-wet effect
    ink_state = stroke.get("art", {}).get("ink_state", "")
    draw_ink_jitter(svg_group, d, base_w=stroke_width, ink_state=ink_state)
 
def draw_heng_zhe_heng_gou(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw heng-zhe-heng-gou: horizontal → turn → horizontal → hook
    as one continuous calligraphic stroke.
    """
    segs = stroke.get("segments", [])
    if len(segs) < 4:
        return  # need all 4 segments

    # Map segment points
    pts = [map_point(seg["start"], size) for seg in segs]
    pts.append(map_point(segs[-1]["end"], size))  # final end

    # Build SVG path with smooth Bezier turns
    d = f"M {pts[0][0]:.2f} {pts[0][1]:.2f} "
    # Horizontal to first turn
    d += f"L {pts[1][0]:.2f} {pts[1][1]:.2f} "
    # First turn (quadratic Bezier)
    turn1_cx = (pts[1][0] + pts[2][0]) / 2
    turn1_cy = pts[1][1] - stroke_width * 0.5
    d += f"Q {turn1_cx:.2f} {turn1_cy:.2f} {pts[2][0]:.2f} {pts[2][1]:.2f} "
    # Second horizontal
    d += f"L {pts[3][0]:.2f} {pts[3][1]:.2f} "
    # Hook (quadratic Bezier)
    hook_cx = (pts[3][0] + pts[4][0]) / 2
    hook_cy = (pts[3][1] + pts[4][1]) / 2 + stroke_width
    d += f"Q {hook_cx:.2f} {hook_cy:.2f} {pts[4][0]:.2f} {pts[4][1]:.2f}"

    SubElement(
        svg_group,
        "path",
        d=d,
        fill="none",
        stroke="black",
        **{
            "stroke-width": str(stroke_width),
            "stroke-linecap": "round",
            "stroke-linejoin": "round"
        }
    )

    # Optional ink jitter for dry-wet brush effect
    ink_state = stroke.get("art", {}).get("ink_state", "")
    draw_ink_jitter(svg_group, d, base_w=stroke_width, ink_state=ink_state)

def draw_stroke(svg_group, stroke, connections, size, stroke_width=2):
    t = stroke.get("stroke_type", "")
    if t == "dian":
        draw_dian(svg_group, stroke, connections, size, stroke_width)
    elif t == "ldian":
        draw_longdian(svg_group, stroke, connections, size, stroke_width)
  
    elif t == "heng":
        draw_heng(svg_group, stroke, connections, size, stroke_width)
    elif t == "shu":
        draw_shu(svg_group, stroke, connections, size, stroke_width)
    elif t == "pie":
        draw_pie(svg_group, stroke, connections, size, stroke_width)
    elif t == "na":
        draw_na(svg_group, stroke, connections, size, stroke_width)
    elif t in ("heng-zhe", "heng-zhe-gou"):
        draw_heng_zhe(svg_group, stroke, connections, size, stroke_width)
    elif t == "heng-zhe-gou":
        draw_heng_zhe_gou(svg_group, stroke, connections, size, stroke_width)
    elif t == "heng-pie":
        draw_heng_pie(svg_group, stroke, connections, size, stroke_width)
    elif t == "heng-zhe-heng-gou":
        draw_heng_zhe_heng_gou(svg_group, stroke, connections, size, stroke_width)
    else:
         # Raise warning instead of drawing wrong
        print(f"⚠ Warning: unknown stroke type '{t}' in stroke index {stroke.get('index')}")      
# --- 3. Draw a single character ---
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

 
 
def get_paper_px(paper):
    w_mm, h_mm = PAPER_SIZES_MM[paper["size"]]

    if paper.get("orientation") == "landscape":
        w_mm, h_mm = h_mm, w_mm

    return (
        w_mm * MM_TO_PX,
        h_mm * MM_TO_PX
    )
def get_paper_size(size):
    if size == "A4":
        return 210, 297  # mm
    if size == "A3":
        return 297, 420
    raise ValueError("Unknown paper size")
 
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
 
def arrange_characters(characters, paper, layout, geom):
    positions = []

    x_start = paper["margin"]["left"] * MM_TO_PX
    y_start = paper["margin"]["top"] * MM_TO_PX

    char_size = geom["char_size"]
    chars_per_line = geom["chars_per_line"]

    line_idx = 0
    char_idx = 0

    for item in characters:
        row = char_idx % chars_per_line
        col = line_idx

        if layout["direction"] == "top-to-bottom":
            y = y_start + row * char_size
        else:
            y = y_start

        if layout["line_direction"] == "right-to-left":
            x = geom["page"][0] - x_start - col * (char_size + geom["line_gap"])
        else:
            x = x_start + col * (char_size + geom["line_gap"])

        positions.append((x, y, char_size, item))

        char_idx += 1
        if char_idx % chars_per_line == 0:
            line_idx += 1

    return positions

def arrange_characters_by_lines_new(lines, geom):
    positions = []

    m = geom["margin"]
    char = geom["char_unit"]
    gap = geom["line_gap"]
    pw, ph = geom["page"]

    x = pw - m - char   # start from right (traditional vertical)
    y = m

    for line in  lines :
        direction = line["Zhangfa"]["line_direction"]

        if direction == "vertical":
            y = m
            for item in line["sequence"]:
                if item["type"] == "character":
                    positions.append((x, y, char, item))
                    y += char + gap
                elif item["type"] == "interval":
                    y += char * item.get("rhythm", 0.5)

            x -= char + gap  # next column

        else:  # horizontal (optional)
            x = m
            for item in line["sequence"]:
                if item["type"] == "character":
                    positions.append((x, y, char, item))
                    x += char + gap
            y += char + gap

    return positions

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
    print  (f" svg saved {output} ")


import os
import json
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

def save_pdf_from_json(json_data, pdf_file_path):
    """
    Save JSON to PDF preserving exact indentation and Chinese characters.
    """
    # --- Register a Unicode font ---
    font_path = "/System/Library/Fonts/STHeiti Medium.ttc"  # macOS example
    font_name = "STHeiti"
    pdfmetrics.registerFont(TTFont(font_name, font_path))

    c = canvas.Canvas(pdf_file_path, pagesize=A4)
    font_size = 10
    c.setFont(font_name, font_size)

    json_text = json.dumps(json_data, ensure_ascii=False, indent=2)
    lines = json_text.splitlines()

    x_margin = 28  # left margin
    y_start = A4[1] - 28  # start from top
    y = y_start
    line_height = font_size * 1.2

    for line in lines:
        if y < 28:
            c.showPage()
            c.setFont(font_name, font_size)
            y = y_start
        c.drawString(x_margin, y, line)
        y -= line_height

    c.showPage()
    c.save()
    print("PDF saved with exact JSON formatting to:", pdf_file_path) 

def save_score(score_json, base_dir=None):
    """
    Save Shu Dao score JSON to both JSON file and a PDF placeholder.

    Args:
        score_json (dict): The JSON structure of the score.
        base_dir (str, optional): Directory to save files. Defaults to current directory.
    """
    if base_dir is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    # --- Save JSON ---
    json_path = os.path.join(base_dir, "shu_dao_score.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(score_json, f, ensure_ascii=False, indent=2)
    print("JSON saved to:", json_path)

    
    # --- Call sub-function ---
    pdf_path = os.path.join(base_dir, "shu_dao_score_json.pdf")
    save_pdf_from_json(score_json, pdf_path)

# MAIN PIPELINE
# -----------------------------
if __name__ == "__main__":
    paragraph = ["永和", "九年"]
    score_json = generate_notes_from_templates_with_lines(paragraph, example_strokes_characters)
    # Save JSON for reference
    import os, json

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(BASE_DIR, "shu_dao_score.json")
    # Example usage
    save_score(score_json)
       
    # Render PDF score
    out_path = os.path.join(BASE_DIR, "shu_dao_score.pdf")
 
    render_score_pdf_with_char_left(score_json,output_pdf=out_path )
    # Render SVG score
    out_path = os.path.join(BASE_DIR, "shu_dao_real_calligraphy.svg")
    render_real_calligraphy_pages_svg(score_json, output= out_path)
    # Render cartography
    
