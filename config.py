# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors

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
    "heng","heng-shu", "heng-shu-heng-gou",  "heng-shu-gou","heng-wan-gou","heng-pie", "shu","shu-gou","pie","na","ti","gou","zhe","dian","longdian""wan","fei","fan","ti-gou","zhe-tian","pie-na"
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


CJK_FONT = "STSong-Light"

# -----------------------------
# Stroke Hint Constants
# -----------------------------

# Motion types
HINT_MOTION = {
    "flowing": "flowing, continuous movement",
    "balanced": "balanced strokes with central harmony",
    "angular": "angular, sharp turns",
    "circular": "round, smooth curve",
    "ascending": "rising trajectory",
    "descending": "falling trajectory"
}

# Pressure patterns
HINT_PRESSURE = {
    "crescendo": "start light, middle heavier, end light",
    "peak_middle": "light start, peak at middle, taper at end",
    "even": "constant pressure throughout",
    "start_light": "light at beginning, increase",
    "end_firm": "gradually stronger toward end"
}

# Gesture types
HINT_GESTURE = {
    "press-lift": "press then lift smoothly",
    "press-lift-turn": "press, lift, then turn",
    "sliding-flick": "slide with flick at end",
    "flowing-pull": "continuous pull",
    "quick-snap": "fast, energetic flick"
}

# Emphasis/focus
HINT_EMPHASIS = {
    "central": "emphasize center of character",
    "left-heavy": "heavier left side",
    "right-heavy": "heavier right side",
    "stroke-end": "emphasis at stroke endpoint",
    "corner-turn": "highlight corner turns"
}

 
# Map semantic hint to numeric pressure curve
PRESSURE_MAP = {
    "light": {"start": 0.4, "peak": 0.6, "end": 0.2},
    "medium": {"start": 0.6, "peak": 0.8, "end": 0.3},
    "heavy": {"start": 0.8, "peak": 1.0, "end": 0.5},
}

# Map motion to stroke speed / spacing factor
MOTION_MAP = {
    "flowing": 1.0,
    "controlled": 0.8,
    "abrupt": 1.2,
}

# Map emphasis to width scaling
EMPHASIS_MAP = {
    "central": 1.0,
    "start": 0.9,
    "end": 1.1,
}

# Map gesture style to default trajectory
GESTURE_MAP = {
    "press-lift": "press-lift",
    "press-turn-lift": "press-turn-lift",
    "drag": "drag",
}