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

