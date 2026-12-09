# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT


import random
from math import cos, sin, radians
from xml.etree.ElementTree import Element, SubElement, ElementTree
from config import map_point
 
class draw_strokes: 
    
    def render_ink(self,svg_group, samples, params=None, default_opacity=0.8, default_color="black"):
        """
        Render gesture samples as ink dots in SVG using width/pressure/ink from params.
        """
        # fallback width if no params provided
        ws = {"start": 2.0, "peak": 2.5, "end": 1.0}  
        pressures = {"start": 0.6, "peak": 0.8, "end": 0.3}

        if params is not None:
            ws = {
                "start": params.get("width_start", ws["start"]),
                "peak": params.get("width_peak", ws["peak"]),
                "end": params.get("width_end", ws["end"])
            }
            pressures = {
                "start": params.get("pressure_start", pressures["start"]),
                "peak": params.get("pressure_peak", pressures["peak"]),
                "end": params.get("pressure_end", pressures["end"])
            }

        n = len(samples)
        for i, s in enumerate(samples):
            t = i / max(1, n - 1)  # normalized 0~1 along stroke
            # simple quadratic interpolation: start → peak → end
            if t < 0.5:
                width = ws["start"] + (ws["peak"] - ws["start"]) * (t / 0.5)
                opacity = pressures["start"] + (pressures["peak"] - pressures["start"]) * (t / 0.5)
            else:
                width = ws["peak"] + (ws["end"] - ws["peak"]) * ((t - 0.5) / 0.5)
                opacity = pressures["peak"] + (pressures["end"] - pressures["peak"]) * ((t - 0.5) / 0.5)

            SubElement(
                svg_group,
                "circle",
                cx=f"{s['x']:.2f}",
                cy=f"{s['y']:.2f}",
                r=f"{width / 2:.2f}",       # radius = half width
                fill=default_color,
                opacity=f"{opacity:.3f}"
            ) 

    def normalize_gesture_kwargs(self,kwargs):
        """
        Normalize ALL stroke-related parameters into a flat, numeric form
        usable by simulate_gesture().
        NOTHING semantic should be lost here.
        """

        # --------------------
        # Pressure
        # --------------------
        pressure = kwargs.get("pressure_curve", {})
        ps = float(pressure.get("start", 1.0))
        pp = float(pressure.get("peak",  1.0))
        pe = float(pressure.get("end",   1.0))

        # --------------------
        # Width
        # --------------------
        width_var = kwargs.get("width_variation", (1.0, 1.0, 1.0))
        ws = float(width_var[0])
        wp = float(width_var[1])
        we = float(width_var[2])

        # --------------------
        # Ink
        # --------------------
        ink_cfg = kwargs.get("ink", {})
        ink = float(ink_cfg.get("wetness", 0.8))
        feibai = float(ink_cfg.get("feibai", 0.0))

        # --------------------
        # Gesture / Motion (semantic → numeric)
        # --------------------
        gesture = kwargs.get("gesture", "press-lift")
        motion  = kwargs.get("motion", "flowing")
        emphasis = kwargs.get("emphasis", "central")

        # Gesture affects pressure bias
        if gesture == "press-heavy":
            pp *= 1.2
        elif gesture == "lift-fast":
            pe *= 0.6

        # Motion affects smoothness
        motion_factor = {
            "static": 0.8,
            "controlled": 1.0,
            "flowing": 1.15,
            "wild": 1.3
        }.get(motion, 1.0)

        ws *= motion_factor
        wp *= motion_factor
        we *= motion_factor

        # Emphasis affects peak width
        if emphasis == "central":
            wp *= 1.15
        elif emphasis == "edge":
            ws *= 1.2
            we *= 1.2

        # --------------------
        # Step / Rhythm
        # --------------------
        step = float(kwargs.get("step", 1.8))
        step = max(0.3, step)   # safety clamp

        # --------------------
        # Final normalized output
        # --------------------
        return {
            # Pressure
            "pressure_start": ps,
            "pressure_peak":  pp,
            "pressure_end":   pe,

            # Width
            "width_start": ws,
            "width_peak":  wp,
            "width_end":   we,

            # Ink
            "ink": ink,
            "feibai": feibai,

            # Rhythm
            "step": step,

            # Semantic (kept for future use / debugging)
            "gesture": gesture,
            "motion": motion,
            "emphasis": emphasis,
            # (additional params can be added here as needed)
            "stroke_width": kwargs.get("stroke_width", 2.0)  # for convenience
        } 
        
    def simulate_gesture(self,points, params):
        """
        params MUST be output of normalize_gesture_kwargs()
        Uses ALL normalized parameters.
        """

        samples = []

        # --------------------
        # Extract normalized params
        # --------------------
        ink = params["ink"]
        feibai = params["feibai"]

        ps, pp, pe = (
            params["pressure_start"],
            params["pressure_peak"],
            params["pressure_end"]
        )

        ws, wp, we = (
            params["width_start"],
            params["width_peak"],
            params["width_end"]
        )

        step = params.get("step", 1.8)
        gesture = params.get("gesture", "press-lift")
        motion = params.get("motion", "flowing")
        emphasis = params.get("emphasis", "central")

        # --------------------
        # Motion & gesture factors
        # --------------------
        motion_smooth = {
            "static": 0.6,
            "controlled": 0.9,
            "flowing": 1.0,
            "wild": 1.3
        }.get(motion, 1.0)

        ink_decay = {
            "static": 0.001,
            "controlled": 0.002,
            "flowing": 0.004,
            "wild": 0.007
        }.get(motion, 0.004)

        # Gesture pressure bias
        if gesture in ("press-heavy", "press-turn"):
            pp *= 1.15
        elif gesture in ("lift-fast", "flick"):
            pe *= 0.6

        # Emphasis shaping
        if emphasis == "central":
            wp *= 1.15
        elif emphasis == "edge":
            ws *= 1.2
            we *= 1.2

        # --------------------
        # Iterate geometry
        # --------------------
        n_points = len(points)

        for i in range(n_points - 1):
            (x0, y0), (x1, y1) = points[i], points[i + 1]

            t0 = i / (n_points - 1)
            t1 = (i + 1) / (n_points - 1)

            # Pressure interpolation
            p0 = ps * (1 - t0) + pp * t0
            p1 = pp * (1 - t1) + pe * t1

            # Width interpolation
            w0 = ws * (1 - t0) + wp * t0
            w1 = wp * (1 - t1) + we * t1

            dist = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5

            # Pause detection (turn / stop)
            is_pause = dist < 0.3

            # Step controls density (rhythm!)
            n = max(int(dist * (4 / step) * motion_smooth), 2)

            for j in range(n):
                t = j / (n - 1)

                x = x0 + (x1 - x0) * t
                y = y0 + (y1 - y0) * t

                pressure = p0 + (p1 - p0) * t
                width = w0 + (w1 - w0) * t

                # Core brush radius formula
                r = width * pressure * (1 - feibai * (1 - ink))

                # Opacity follows ink load
                opacity = 0.35 + 0.65 * ink

                # Ink dynamics
                if is_pause:
                    # 积墨 (ink pooling)
                    ink = min(1.0, ink + 0.03)
                    r *= 1.15
                else:
                    ink = max(0.05, ink - ink_decay)

                samples.append({
                    "x": x,
                    "y": y,
                    "r": r,
                    "opacity": opacity,
                    "pause": is_pause
                })

        return samples 
    
    def draw_dian(self, svg_group, stroke, connections, size, **kwargs):
    

        params = self.normalize_gesture_kwargs(kwargs)
        stroke_width = params.get("stroke_width", 2.0)  # fallback default if missing
        x, y = map_point(stroke["start"], size)
        angle = radians(35)
        L = stroke_width * 2

        end = (x + cos(angle)*L, y + sin(angle)*L)

        points = [
            (x, y),
            (x, y),
            (end[0]*0.4 + x*0.6, end[1]*0.3 + y*0.7),
            end
        ]
    
        samples = self.simulate_gesture(
            points,
            params
        )
    
        self.render_ink(svg_group, samples, params=params) 
    
    def draw_longdian(self,svg_group, stroke, connections, size,   **kwargs):
        """
        Draw a long calligraphic dot (长点):
        - slight bottom-right slant
        - heavy press at start, clean lift at end
        - fully driven by gesture parameters (no hardcoded pressure list)
        """
        params = self.normalize_gesture_kwargs(kwargs)
        stroke_width = params.get("stroke_width", 2.0)  # fallback default if missing

        x, y = map_point(stroke["start"], size)

        angle = radians(35)
        length = stroke_width * 4.0

        end_x = x + cos(angle) * length
        end_y = y + sin(angle) * length

        # Gesture control points: press → move → lift
        points = [
            (x, y),
            (x + (end_x - x) * 0.45, y + (end_y - y) * 0.25),
            (end_x, end_y)
        ]

    

        # ---- physical ink simulation ----
        samples = self.simulate_gesture(points, params)

        # ---- render ink ----
        self.render_ink(svg_group, samples, params=params) 

    def draw_gou(
        self,
        svg_group,
        anchor,
        direction="right",
        **kwargs
    ):
        """
        钩 (gou):
        - press → slight pause → sharp snap
        - geometry only here
        - pressure / ink / width fully driven by kwargs
        """
        params = self.normalize_gesture_kwargs(kwargs)
        stroke_width = params.get("stroke_width", 2.0)  # fallback default if missing


        x, y = anchor
        w = stroke_width

        if direction == "right":
            points = [
                (x, y),
                (x - 0.35 * w, y + 0.2 * w),   # press / slight pause
                (x + 0.9 * w,  y + 1.1 * w),   # snap (钩锋)
            ]
        else:  # left hook
            points = [
                (x, y),
                (x + 0.35 * w, y + 0.2 * w),
                (x - 0.9 * w,  y + 1.1 * w),
            ]
    

        # ---- simulate physical ink behavior ----
        samples = self.simulate_gesture(points, params)

        # ---- render ----
        self.render_ink(svg_group, samples, params=params)
        
    def draw_heng(
        self,
        svg_group,
        stroke,
        connections,
        size,
        **kwargs
    ):
        """
        横 (heng):
        - slight upward lift in the middle
        - geometry only
        - pressure / width / ink driven by kwargs
        """
        params = self.normalize_gesture_kwargs(kwargs)
        stroke_width = params.get("stroke_width", 2.0)  # fallback default if missing
        sx, sy = map_point(stroke["start"], size)
        ex, ey = map_point(stroke["end"], size)

        # 微提中锋（横画呼吸感）
        lift = size * 0.03

        points = [
            (sx, sy),                    # 起笔
            ((sx + ex) / 2, sy - lift),  # 行笔微提
            (ex, ey)                     # 收笔
        ]
    

        # ---- gesture + ink simulation ----
        samples = self.simulate_gesture(points, params)

        # ---- render ----
        self.render_ink(svg_group, samples, params=params) 

    def draw_shu(
        self,    
        svg_group,
        stroke,
        connections,
        size,
        **kwargs
    ):
        """
        竖 (shu):
        - top → bottom gravity-driven stroke
        - geometry only
        - pressure / ink / width via kwargs
        """
        params = self.normalize_gesture_kwargs(kwargs)
        print
        stroke_width = params.get("stroke_width", 2.0)  # fallback default if missing

        sx, sy = map_point(stroke["start"], size)
        ex, ey = map_point(stroke["end"], size)

        # Ensure top → bottom
        if sy > ey:
            sy, ey = ey, sy

        # Gesture control points
        points = [
            (sx, sy),                               # 起笔（轻）
            (sx, sy + (ey - sy) * 0.5),             # 行笔（渐重）
            (ex, ey)                                # 收笔（最重）
        ]

    

        # ---- simulate stroke gesture ----
        samples = self.simulate_gesture(points, params)

        # ---- render ink ----
        self.render_ink(svg_group, samples, params=params)

        # ---- optional: bottom ink pooling (gravity effect) ----
        if params["ink"] > 0.6:
            cx, cy = ex, ey
            r = stroke_width * (0.25 + 0.25 * params["ink"])
            SubElement(
                svg_group,
                "circle",
                cx=str(cx),
                cy=str(cy),
                r=str(r),
                fill="black",
                opacity=str(0.2 + 0.25 * params["ink"])
            )

    def draw_pie(
        self,
        svg_group,
        stroke,
        connections,
        size,
        **kwargs
    ):
        """
        撇 (pie):
        - heavy press at start
        - accelerating left-falling diagonal
        - sharp, light lift tail
        """
        params = self.normalize_gesture_kwargs(kwargs)
        stroke_width = params.get("stroke_width", 2.0)  # fallback default if missing

        sx, sy = map_point(stroke["start"], size)
        ex, ey = map_point(stroke["end"], size)

        # Curvature control (acceleration bend)
        cx = sx - (sx - ex) * 0.35
        cy = sy + (ey - sy) * 0.35

        # Geometry only: start → curve → end → lift tail
        points = [
            (sx, sy),                                   # 起笔（重）
            (cx, cy),                                   # 行笔（加速）
            (ex, ey),                                   # 收笔
            (ex - stroke_width * 1.6, ey + stroke_width * 0.4)  # 出锋
        ]
    
        # ---- simulate gesture ----
        samples = self.simulate_gesture(points, params)

        # ---- render ink ----
        self.render_ink(svg_group, samples, params=params) 
    

    def draw_na(
        self,    
        svg_group,
        stroke,
        connections,
        size,
        **kwargs
    ):
        """
        捺 (na):
        - restrained start
        - gradually increasing pressure
        - heavy, settled ending with a thick foot (捺脚)
        """
        params = self.normalize_gesture_kwargs(kwargs)
        stroke_width = params.get("stroke_width", 2.0)  # fallback default if missing

        sx, sy = map_point(stroke["start"], size)
        ex, ey = map_point(stroke["end"], size)

        # Smooth right-falling curvature
        cx = sx + (ex - sx) * 0.55
        cy = sy + (ey - sy) * 0.45

        # Geometry only: start → curve → end → heavy foot
        points = [
            (sx, sy),                               # 起笔（收）
            (cx, cy),                               # 行笔
            (ex, ey),                               # 收势
            (ex + stroke_width * 2.0, ey)           # 捺脚（顿）
        ]

        # Normalize semantic parameters (pressure, width, emphasis, etc.)
        params = self.normalize_gesture_kwargs(kwargs)

        # Gesture simulation
        samples = self.simulate_gesture(points, params)

        # Ink rendering
        self.render_ink(svg_group, samples, params=params)

    # --- Combined strokes ---
    def draw_heng_shu(self, svg_group, stroke, connections, size,   **kwargs):
        """
        Draw a horizontal → vertical stroke (heng-zhe) using gesture simulation:
        - horizontal → rounded turn → vertical
        - variable pressure handled by kwargs
        """
        params = self.normalize_gesture_kwargs(kwargs)
        stroke_width = params.get("stroke_width", 2.0)  # fallback default if missing
        segs = stroke.get("segments", [])
        if len(segs) < 2:
            return  # invalid stroke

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

    
        # Simulate gesture using kwargs-driven pressure/width/ink
        samples = self.simulate_gesture(points, params)

        # Render stroke
        self.render_ink(svg_group, samples, params=params) 

    def draw_heng_pie(self,svg_group, stroke, connections, size,  **kwargs):
        """
        Draw heng-pie (horizontal → left-falling) as a flowing gesture:
        - horizontal → rounded turn → diagonal (pie)
        - pressure, width, and ink controlled via kwargs
        """
        params = self.normalize_gesture_kwargs(kwargs)
        stroke_width = params.get("stroke_width", 2.0)  # fallback default if missing
        segs = stroke.get("segments", [])
        if len(segs) < 2:
            return  # invalid stroke

        # Map segment points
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

    
        # Simulate gesture with variable width, ink, and flying-white effect
        samples = self.simulate_gesture(points, params)

        # Render stroke
        self.render_ink(svg_group, samples, params=params)
        

    def draw_heng_shu_gou(self, svg_group, stroke, connections, size,   **kwargs):
        """
        横折钩 — single gesture, pressure-driven
        起笔 → 行笔 → 顿 → 钩出
        Style parameters controlled via kwargs.
        """
        params = self.normalize_gesture_kwargs(kwargs)
        stroke_width = params.get("stroke_width", 2.0)  # fallback default if missing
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
            zhe_end,            # 顿（重复点，蓄墨）
            (hook_cx, hook_cy), # 钩势
            gou_end             # 钩尖
        ]
    
        # Simulate gesture with variable width, ink wetness, and feibai
        samples = self.simulate_gesture(points, params)

        # Render stroke
        self.render_ink(svg_group, samples, params=params) 
    
    def draw_heng_shu_heng_gou(self, svg_group, stroke, connections, size,   **kwargs):
        """
        Draw heng-zhe-heng-gou (horizontal → vertical → horizontal → hook) using
        calligraphic gesture simulation.
        
        Style parameters (pressure, width, ink) are controlled via kwargs.
        """
        params = self.normalize_gesture_kwargs(kwargs)
        stroke_width = params.get("stroke_width", 2.0)  # fallback default if missing 

        segs = stroke.get("segments", [])
        if len(segs) < 4:
            return

        # Base points
        pts = [map_point(seg["start"], size) for seg in segs]
        pts.append(map_point(segs[-1]["end"], size))

        # 起笔: slight backward touch
        entry_dx = stroke_width * 0.6
        entry_pt = (pts[0][0] - entry_dx, pts[0][1])

        # 转折控制点
        turn1_cx = (pts[1][0] + pts[2][0]) / 2
        turn1_cy = pts[1][1] - stroke_width * 0.6

        # 钩控制点（甩锋）
        # 钩控制点 — up-left
        hook_dx = -stroke_width * 1.0  # left
        hook_dy = -stroke_width * 1.5  # up
        hook_cx = pts[3][0] + hook_dx
        hook_cy = pts[3][1] + hook_dy 

        # Gesture path
        points = [
            entry_pt,                # 起笔（虚）
            pts[0],                  # 按下
            pts[1],                  # 横
            (turn1_cx, turn1_cy),    # 转折
            pts[2],                  # 竖
            pts[3],                  # 横
            pts[3],                  # 顿（停）
            (hook_cx, hook_cy),       # 钩势
            pts[4]                   # 钩锋
        ]
    
        # Simulate gesture
        samples = self.simulate_gesture(points, params)

        # Render stroke
        self.render_ink(svg_group, samples, params=params)