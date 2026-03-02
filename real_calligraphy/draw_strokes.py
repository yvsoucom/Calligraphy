
import random
from math import cos, sin, radians
from xml.etree.ElementTree import Element, SubElement, ElementTree
from config import map_point

 

def render_ink(svg_group, samples, base_width=2.0):
    """
    Render gesture samples as ink dots.
    Each sample MUST contain: x, y
    Optional: r, opacity
    """
    for s in samples:
        r = s.get("r", base_width * 0.5)
        opacity = s.get("opacity", 0.8)

        SubElement(
            svg_group,
            "circle",
            cx=f"{s['x']:.2f}",
            cy=f"{s['y']:.2f}",
            r=f"{r:.2f}",
            fill="black",
            opacity=f"{opacity:.3f}"
        ) 

def simulate_gesture(points, pressures, dts=None, step=1.8):
    """
    Gesture simulator with support for:
    - 起笔 (press-in)
    - 顿 (pause / ink pooling)
    - 落笔 (lift / flying white)
    """
    samples = []
    ink = 1.0

    if dts is None:
        dts = [1.0] * len(points)

    for i in range(len(points) - 1):
        (x0, y0), (x1, y1) = points[i], points[i + 1]
        p0, p1 = pressures[i], pressures[i + 1]
        dt = dts[i]

        dist = ((x1 - x0)**2 + (y1 - y0)**2) ** 0.5

        # 🔴 核心：顿 = 距离小 + 时间大
        is_pause = dist < 0.3 and dt > 1.2

        # 采样数：由「时间 + 距离」共同决定
        n = max(int((dist + 0.2) * dt / step * 8), 2)

        for j in range(n):
            t = j / (n - 1)

            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            p = p0 + (p1 - p0) * t

            # 速度感：顿 → 极慢
            speed = dist / n if not is_pause else 0.05

            # 半径 = 压力 / 速度（飞白自然出现）
            r = p * 6.0 / (1.0 + speed * 0.25)

            # 墨量模型
            if is_pause:
                ink = min(1.0, ink + 0.015)   # 顿 → 蓄墨
            else:
                ink = max(0.05, ink - 0.003) # 行笔 → 出墨

            samples.append({
                "x": x,
                "y": y,
                "r": r,
                "opacity": 0.4 + 0.6 * ink,
                "pause": is_pause
            })

    return samples

def draw_dian(svg_group, stroke, connections,size, stroke_width=2):
    x, y = map_point(stroke["start"], size)
    angle = radians(35)
    L = stroke_width * 6

    end = (x + cos(angle)*L, y + sin(angle)*L)

    points = [
        (x, y),          # 起笔
        (x, y),          # 顿（位置不变）
        (end[0]*0.4 + x*0.6, end[1]*0.3 + y*0.7),
        end              # 落笔
    ]

    pressures = [0.3, 1.3, 0.8, 0.2]
    dts       = [0.8, 2.0, 1.0, 0.5]  # 顿的 dt 最大

    samples = simulate_gesture(points, pressures, dts)
    render_ink(svg_group, samples, base_width=stroke_width)

def draw_dian_old(svg_group, stroke, connections, size, stroke_width=2):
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
 

def draw_longdian(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw a long calligraphic dot using gesture-based simulation:
    - slightly slanted toward bottom-right
    - thick at start, tapering at tip
    - supports wet-dry jitter via simulate_gesture
    """
    x, y = map_point(stroke["start"], size)

    angle = radians(35)  # slightly horizontal
    length = stroke_width * 10.0  # long dot

    # Calculate end point
    end_x = x + cos(angle) * length
    end_y = y + sin(angle) * length

    # Gesture control points (press → lift)
    points = [
        (x, y),  # start press
        (x + (end_x - x) * 0.45, y + (end_y - y) * 0.25),  # curve / mid
        (end_x, end_y)  # tip lift
    ]

    # Pressure curve: thick → taper → thin
    pressures = [2.5, 1.8, 0.6]

    # Simulate the gesture to generate intermediate points + pressure
    samples = simulate_gesture(points, pressures)

    # Render with variable ink width and optional jitter
    render_ink(svg_group, samples)


def draw_gou(svg_group, anchor, direction="right", stroke_width=2):
    """
    钩 = dian-like press + pause + sharp snap
    anchor: (x, y) where hook begins
    """
    x, y = anchor
    w = stroke_width

    if direction == "right":
        points = [
            (x, y),
            (x - 0.35*w, y + 0.2*w),   # dian-like press (upper-left)
            (x + 0.9*w, y + 1.1*w),    # snap
        ]
    else:  # left hook
        points = [
            (x, y),
            (x + 0.35*w, y + 0.2*w),
            (x - 0.9*w, y + 1.1*w),
        ]

    pressures = [1.2, 1.4, 0.25]

    samples = simulate_gesture(points, pressures)
    render_ink(svg_group, samples, base_width=w)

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
 
def draw_shu(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw a vertical stroke (shu) using gesture-based simulation:
    - lighter start → heavier end (gravity)
    - supports optional ink dry–wet texture
    """
    sx, sy = map_point(stroke["start"], size)
    ex, ey = map_point(stroke["end"], size)

    # Ensure top → bottom
    if sy > ey:
        sy, ey = ey, sy

    # Gesture control points: start → middle → end
    points = [
        (sx, sy),  # start light press
        (sx, sy + (ey - sy) * 0.5),  # middle, gradually heavier
        (ex, ey)  # end, heaviest
    ]

    # Pressure curve: light → medium → heavy
    pressures = [0.6, 1.1, 1.6]

    # Simulate gesture: interpolate points along stroke with pressure
    samples = simulate_gesture(points, pressures)

    # Render stroke with width and ink effects
    render_ink(svg_group, samples)

    # Optional: add subtle ink pooling at bottom
    cx, cy = ex, ey
    r = stroke_width * 0.35
    SubElement(
        svg_group,
        "circle",
        cx=str(cx),
        cy=str(cy),
        r=str(r),
        fill="black",
        opacity="0.35"
    ) 
 
def draw_pie(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw a left-falling stroke (pie) using gesture simulation:
    - heavy press at start
    - accelerating diagonal
    - light, sharp lift at end
    """
    sx, sy = map_point(stroke["start"], size)
    ex, ey = map_point(stroke["end"], size)

    # Control point for curved acceleration
    cx = sx - (sx - ex) * 0.35
    cy = sy + (ey - sy) * 0.35

    # Gesture points: start → curve → end → lift tail
    points = [
        (sx, sy),               # heavy press start
        (cx, cy),               # mid-curve
        (ex, ey),               # end diagonal
        (ex - stroke_width * 1.6, ey + stroke_width * 0.4)  # lift tail
    ]

    # Pressure curve: heavy → medium → light → very light
    pressures = [1.8, 1.2, 0.6, 0.35]

    # Simulate gesture
    samples = simulate_gesture(points, pressures)

    # Render stroke with variable width + ink texture
    render_ink(svg_group, samples) 
 
def draw_na(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw a right-falling stroke (na) using gesture simulation:
    - restrained start
    - gradually increasing pressure
    - heavy, settled ending with a thick foot
    """
    sx, sy = map_point(stroke["start"], size)
    ex, ey = map_point(stroke["end"], size)

    # Control point for smooth curve
    cx = sx + (ex - sx) * 0.55
    cy = sy + (ey - sy) * 0.45

    # Gesture points: start → mid curve → end → heavy foot
    points = [
        (sx, sy),                         # restrained start
        (cx, cy),                         # mid curve
        (ex, ey),                         # end diagonal
        (ex + stroke_width * 2.0, ey)     # heavy foot (na脚)
    ]

    # Pressure: start light → mid → heavy → foot very heavy
    pressures = [0.6, 1.0, 1.4, 1.8]

    # Simulate gesture: interpolated positions with pressure
    samples = simulate_gesture(points, pressures)

    # Render stroke with variable width + ink jitter
    render_ink(svg_group, samples) 


# --- Combined strokes ---

def draw_heng_shu(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw heng-zhe (horizontal → vertical) using gesture simulation:
    - horizontal → rounded turn → vertical
    - variable pressure: press → lift → press
    """
    segs = stroke.get("segments", [])
    if len(segs) < 2:
        return  # invalid

    # Map segment points
    h_start = map_point(segs[0]["start"], size)
    h_end   = map_point(segs[0]["end"], size)
    v_start = map_point(segs[1]["start"], size)
    v_end   = map_point(segs[1]["end"], size)

    # Rounded turn control point (pull slightly inward)
    cx = h_end[0] + (v_end[0] - h_end[0]) * 0.15
    cy = h_end[1] + (v_end[1] - h_end[1]) * 0.15

    # Gesture points: horizontal → turn → vertical
    points = [
        h_start,        # start horizontal
        h_end,          # end horizontal / start turn
        (cx, cy),       # control turn point
        v_end           # end vertical
    ]

    # Pressure: medium start → lift at turn → press down vertical
    pressures = [1.0, 0.8, 1.2, 1.4]

    # Simulate gesture
    samples = simulate_gesture(points, pressures)

    # Render stroke with variable width + ink jitter
    render_ink(svg_group, samples) 
 
def draw_heng_pie(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw heng-pie (horizontal → left-falling) as a single flowing gesture:
    - horizontal → rounded turn → diagonal (pie)
    - variable pressure: press → lift → press
    """
    segs = stroke.get("segments", [])
    if len(segs) < 2:
        return

    # Map points
    h_start = map_point(segs[0]["start"], size)
    h_end   = map_point(segs[0]["end"], size)
    p_start = map_point(segs[1]["start"], size)
    p_end   = map_point(segs[1]["end"], size)

    # Rounded turn control point: slightly lifted before pie
    turn_cx = h_end[0] + (p_start[0] - h_end[0]) * 0.2
    turn_cy = h_end[1] + (p_start[1] - h_end[1]) * 0.15

    # Gesture points: horizontal → turn → pie
    points = [
        h_start,             # start horizontal
        h_end,               # horizontal end / start turn
        (turn_cx, turn_cy),  # turn control
        p_end                # end of pie stroke
    ]

    # Pressure profile: press horizontal → lift at turn → heavier pie
    pressures = [1.0, 0.7, 1.2, 1.4]

    # Simulate gesture (variable width, ink texture, flying-white)
    samples = simulate_gesture(points, pressures)
    render_ink(svg_group, samples) 


def draw_heng_shu_gou(svg_group, stroke, connections, size, stroke_width=2):
    """
    横折钩 — single gesture, pressure-driven
    起笔 → 行笔 → 顿 → 钩出
    """
    segs = stroke.get("segments", [])
    if len(segs) < 3:
        return

    # --- Map points ---
    h_start = map_point(segs[0]["start"], size)
    h_end   = map_point(segs[0]["end"], size)
    zhe_end = map_point(segs[1]["end"], size)
    gou_end = map_point(segs[2]["end"], size)

    # --- Control points ---
    turn_cx = (h_end[0] + zhe_end[0]) / 2
    turn_cy = h_end[1] - stroke_width * 0.6

    hook_cx = zhe_end[0] - stroke_width * 0.8
    hook_cy = zhe_end[1] + stroke_width * 0.9

    # --- Gesture path ---
    points = [
        h_start,            # 横起
        h_end,              # 横行
        (turn_cx, turn_cy), # 转折（提）
        zhe_end,            # 竖行
        zhe_end,            # 顿（关键！重复点）
        (hook_cx, hook_cy), # 钩势
        gou_end             # 钩尖
    ]

    # --- Pressure timeline ---
    pressures = [
        1.1,   # 横起（实）
        0.85,  # 行笔稍提
        0.9,   # 转折
        1.0,   # 竖行
        1.45,  # 顿（墨团）
        0.6,   # 出钩（迅速提笔）
        0.25   # 钩尖（飞白）
    ]

    samples = simulate_gesture(points, pressures)
    render_ink(svg_group, samples)

def draw_heng_shu_gou_old(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw heng-zhe-gou (horizontal → turning → hook)
    as a single flowing gesture:
    - variable pressure: press → lift → press
    - rounded turn, hook sweep
    - pause-aware ink pooling / flying-white
    """
    segs = stroke.get("segments", [])
    if len(segs) < 3:
        return  # invalid

    # Map segment points
    h_start = map_point(segs[0]["start"], size)
    h_end   = map_point(segs[0]["end"], size)
    zhe_end = map_point(segs[1]["end"], size)
    gou_end = map_point(segs[2]["end"], size)

    # Turn control: smooth rounded corner between horizontal → zhe
    turn_cx = (h_end[0] + zhe_end[0]) / 2
    turn_cy = h_end[1] - stroke_width * 0.5

    # Hook control: sweep for final hook
    hook_cx = (zhe_end[0] + gou_end[0]) / 2 - stroke_width
    hook_cy = (zhe_end[1] + gou_end[1]) / 2 + stroke_width

    # Gesture points sequence: horizontal → turn → hook
    points = [
        h_start,         # horizontal start
        h_end,           # horizontal end / start turn
        (turn_cx, turn_cy),  # rounded turn control
        zhe_end,         # vertical end
        (hook_cx, hook_cy),  # hook control
        gou_end          # hook tip
    ]

    # Pressure profile: press → lift → press → strong hook
    pressures = [1.0, 0.7, 1.2, 1.0, 1.3, 1.5]

    # Simulate gesture (variable width, flying-white, ink texture)
    samples = simulate_gesture(points, pressures)
    render_ink(svg_group, samples) 


def draw_heng_shu_heng_gou(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw heng-zhe-heng-gou with calligraphic gesture:
    起笔 → 行笔 → 顿 → 钩
    """
    segs = stroke.get("segments", [])
    if len(segs) < 4:
        return

    # Base points
    pts = [map_point(seg["start"], size) for seg in segs]
    pts.append(map_point(segs[-1]["end"], size))

    # --- 起笔：slight backward touch ---
    entry_dx = stroke_width * 0.6
    entry_pt = (pts[0][0] - entry_dx, pts[0][1])

    # --- 转折控制 ---
    turn1_cx = (pts[1][0] + pts[2][0]) / 2
    turn1_cy = pts[1][1] - stroke_width * 0.6

    # --- 钩控制（甩锋） ---
    hook_cx = pts[4][0] - stroke_width * 0.8
    hook_cy = pts[4][1] + stroke_width * 1.2

    # Gesture path
    points = [
        entry_pt,      # 起笔（虚）
        pts[0],         # 按下
        pts[1],         # 横
        (turn1_cx, turn1_cy),  # 转
        pts[2],         # 竖
        pts[3],         # 横
        pts[3],         # 顿（停）
        (hook_cx, hook_cy),    # 钩势
        pts[4]          # 钩锋
    ]

    # Pressure design (very important)
    pressures = [
        0.2,   # 起笔虚
        1.1,   # 按下
        0.9,   # 行笔
        1.2,   # 转折加压
        1.0,   # 竖行
        0.95,  # 横行
        1.35,  # 顿（重）
        1.0,   # 钩起
        0.4    # 出锋（提）
    ]

    samples = simulate_gesture(points, pressures, step=1.6)
    render_ink(svg_group, samples)

def draw_heng_shu_heng_gou_old(svg_group, stroke, connections, size, stroke_width=2):
    """
    Draw heng-zhe-heng-gou: horizontal → turn → horizontal → hook
    as one flowing gesture with pressure dynamics and ink texture.
    """
    segs = stroke.get("segments", [])
    if len(segs) < 4:
        return  # need all 4 segments

    # Map segment start points + final end
    pts = [map_point(seg["start"], size) for seg in segs]
    pts.append(map_point(segs[-1]["end"], size))  # final tip

    # --- Control points for smooth corners ---
    turn1_cx = (pts[1][0] + pts[2][0]) / 2
    turn1_cy = pts[1][1] - stroke_width * 0.5

    hook_cx = (pts[3][0] + pts[4][0]) / 2
    hook_cy = (pts[3][1] + pts[4][1]) / 2 + stroke_width

    # Gesture points sequence
    points = [
        pts[0],         # horizontal start
        pts[1],         # horizontal end / start first turn
        (turn1_cx, turn1_cy),  # first rounded turn control
        pts[2],         # vertical/second segment end
        pts[3],         # second horizontal end / start hook
        (hook_cx, hook_cy),    # hook control
        pts[4]          # hook tip
    ]

    # Pressure profile: horizontal → turn → horizontal → hook
    pressures = [1.0, 0.7, 1.2, 1.0, 1.1, 1.3, 1.5]

    # Generate gesture samples (variable width + flying-white)
    samples = simulate_gesture(points, pressures)
    render_ink(svg_group, samples)  
 