# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

from reportlab.lib import colors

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


def direction_symbol(direction):
    return "↓" if direction == "vertical" else "→"