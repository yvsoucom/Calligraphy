# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

from config import *
 
from layer1_intelligence.notation_authoring.rendering.pdf.legacy_symbolic.draw_symbol import *
from reportlab.pdfgen import canvas


def draw_hint_symbol(hint):
    """
    Generate a symbolic representation of character hints.
    hint: dict, e.g.,
        {
            "motion": "flowing",
            "pressure": "crescendo",
            "gesture": "press-lift-turn",
            "emphasis": "central"
        }
    Returns: str symbol
    """
    # Mapping hints to symbols
    motion_map = {
        "flowing": "≈",
        "balanced": "↔",
        "angular": "∧",
        "jerky": "⚡"
    }
    pressure_map = {
        "crescendo": "▁▂▃▅▆",
        "peak_middle": "▂▇▂",
        "even": "▅▅▅",
        "soft": "▁▁▁"
    }
    gesture_map = {
        "press-lift-turn": "⤴",
        "press-lift": "↗",
        "sliding-flick": "⤳",
        "slow": "→"
    }
    emphasis_map = {
        "central": "◎",
        "left-heavy": "◀",
        "right-heavy": "▶",
        "top-heavy": "△",
        "bottom-heavy": "▽"
    }

    # Compose symbol string
    symbols = [
        motion_map.get(hint.get("motion"), "?"),
        pressure_map.get(hint.get("pressure"), "?"),
        gesture_map.get(hint.get("gesture"), "?"),
        emphasis_map.get(hint.get("emphasis"), "?")
    ]

    return " ".join(symbols)

# Example usage
hint_example = {
    "motion": "flowing",
    "pressure": "crescendo",
    "gesture": "press-lift-turn",
    "emphasis": "central"
}

 

def draw_stroke_art(c, x, y, height, stroke_art, width):
    """
    Draw stroke style info in the Stroke/Art column using only simple symbols.
    
    stroke_art: dict with keys like 'emotion', 'ink_state', 'artist_style'
    """
    # Text color
    c.setFillColor(colors.black)
    c.setFont("DejaVuSans", 10)
    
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
    c.setFont("DejaVuSans", 8)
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

    elif t in ["longdian", "longdot"]:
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

    elif t in ["heng-zhe","heng-shu"]:
        # horizontal then vertical
        c.line(x + pad, cy, x + width - pad, cy)
        c.line(x + width - pad, cy, x + width - pad, y - height + pad)

    elif t in ["heng-pie"]:
        # horizontal then slant
        c.line(x + pad, cy, x + width - pad, cy)
        c.line(x + width - pad, cy, x + pad, y - height + pad)
    elif t in ["heng-zhe-gou", "heng-shu-gou"]:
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
    
    elif t in ["heng-zhe-heng-gou", "heng-shu-heng-gou"]:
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

def draw_rhythm(c, x, y_top, row_height, rhythm_value, col_width):
    c.setFont("DejaVuSans", 8)
    c.drawCentredString(x + col_width/2, y_top - row_height/2 + 3, rhythm_symbol(rhythm_value))

def draw_stroke_number(c, x, y_top, row_height, stroke_idx, col_width):
    c.setFont("DejaVuSans", 8)
    c.drawCentredString(x + col_width/2, y_top - row_height/2 + 3, str(stroke_idx))

def draw_stroke_coordinates(c, x, y_top, row_height, stroke, col_width):
    c.setFont("DejaVuSans", 6)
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
    c.setFont("DejaVuSans", 8)
    c.setFillColor(colors.black)
    c.drawString(x + 2, y_top - row_height/2 + 3, symbol_text) 
 
 

def draw_character_column(c, x, y, char, width, height):
    c.setFont(CJK_FONT, 20)  # Use the registered Chinese font
    # center vertically
    c.drawCentredString(x + width/2, y - height/2 + 4, char)  


def draw_interval_block(c, x, y, row_height, col_widths, interval):
    """
    Draw a single interval row showing rhythm and gesture as symbols.
    No grids are drawn.
    """
    row_y_center = y - row_height / 2

    # 1. Rhythm (draw as text or symbol)
    rhythm_val = interval.get("rhythm", "-")
    c.setFont("DejaVuSans", 10)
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
    c.setFont("DejaVuSans", 12)

    cursor_x = x + 6
    baseline_y = y - row_height / 2 - 4  # vertical center

    # ① Zhangfa self rhythm (time origin)
    c.drawString(cursor_x, baseline_y, rhythm_symbol(zhangfa.get("rhythm_beats", 2)))
    cursor_x += 22

    # ② Line number right after rhythm
    if line_number is not None:
        c.setFont("DejaVuSans", 12)
        c.drawString(cursor_x, baseline_y, f"{line_number}")
        cursor_x += 18  # spacing after number
        c.setFont("DejaVuSans", 12)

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
     


def draw_whole_art(c, x, y, row_height, col_widths, Art_Whole):
    """
    Draw symbolic representation of a full calligraphy artwork (Art/Whole),
    centered vertically, with rhythm in the first column, including paper and layout,
    without zhangfa or line numbers.
    """

    # --- Setup ---
    c.setFillColor(colors.black)
    c.setFont("DejaVuSans", 12)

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
    c.setFont("DejaVuSans", 14)
    c.drawString(margin_x, current_y, "Descriptive Notes")
    current_y -= 30

    for section_name, section_data in score_json.get("descriptive", {}).items():
        c.setFont("DejaVuSans", 12)
        c.drawString(margin_x, current_y, f"{section_name}")
        current_y -= 18
        c.setFont("DejaVuSans", 11)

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


  

def draw_character_structure(c, x, y, width, height, structure):
    """
    Draw character structure:
      - First row: character_size with symbol
      - Subsequent rows: each defined connection in JSON
    """
    connections = structure.get("connections", {})
    character_size = structure.get("character_size", 1.0)  # default to 1.0

    c.setFont("DejaVuSans", 8)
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

    # -------------------------
    # 3. Draw hint symbol at the end (after all connections)
    # -------------------------
    hint = structure.get("hint")
    if hint:
        hint_symbol = draw_hint_symbol(hint)
        c.drawCentredString(x + width/2, current_y - 4, hint_symbol)  # small offset