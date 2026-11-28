# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

class StrokePhysics:

  
    
    def simulate_gesture(self,points, params):
        """
        params MUST be output of normalize_gesture_kwargs()
        Uses ALL normalized parameters.
        """

        samples = []

        # --------------------
        # Extract normalized params
        # -------------------- 
       
        ink_info = params.get("ink", {})

        feibai = ink_info.get("feibai", 0.0)
     
        ink = ink_info.get("wetness", 0.8)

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
    
    def simulate_gesture_v2(
        self,
        size=100.0,
        stroke_width=2.0,
        pressure_curve="medium",
        wetness=0.8,
        feibai=0.1,
        gesture="press-lift",
        motion="flowing",
        emphasis="central",
        num_points=20,
        points=None,
        region=None,  # {"x":0,"y":0,"w":1,"h":1}
        connections=None
    ):
        """
        Generate stroke samples for calligraphy.

        - points: list of (x,y). If None, generate default horizontal line.
        - num_points: points per segment.
        - region: automatically adjust points inside region.
        """
        s = size

        # -------------------------
        # 1. Pressure normalization
        # -------------------------
        pressure_map = {
            "light":  {"start": 0.6, "peak": 0.8, "end": 0.4},
            "medium": {"start": 1.0, "peak": 1.2, "end": 0.8},
            "heavy":  {"start": 1.4, "peak": 1.8, "end": 1.2},
            "flowing":{"start": 0.9, "peak": 1.1, "end": 0.7},
        }
        if isinstance(pressure_curve, str):
            pressure_curve = pressure_map.get(pressure_curve, pressure_map["medium"])
        ps, pp, pe = pressure_curve["start"], pressure_curve["peak"], pressure_curve["end"]

        # -------------------------
        # 2. Default points
        # -------------------------
        if points is None:
            points = [(0.1*s, 0.5*s), (0.9*s, 0.5*s)]

        # -------------------------
        # 3. Constraint auto-adjust
        # -------------------------
        if region:
            cx, cy, cw, ch = (
                region.get("x",0)*s,
                region.get("y",0)*s,
                region.get("w",1)*s,
                region.get("h",1)*s,
            )
            def adjust_point(px, py):
                # slide inside box
                x = min(max(px, cx), cx+cw)
                y = min(max(py, cy), cy+ch)
                return x, y
            points = [adjust_point(x, y) for x, y in points]

        # -------------------------
        # 4. Interpolate segments and adjust each point
        # -------------------------
        interpolated = []
        for i in range(len(points)-1):
            x0, y0 = points[i]
            x1, y1 = points[i+1]

            for j in range(num_points):
                t = j / max(num_points-1,1)
                xi = x0 + (x1 - x0) * t
                yi = y0 + (y1 - y0) * t

                # Auto-adjust segment points
                if region:
                    xi, yi = adjust_point(xi, yi)

                interpolated.append((xi, yi))

        # -------------------------
        # 5. Width, pressure, ink dynamics
        # -------------------------
        ws, wp, we = stroke_width, stroke_width*1.2, stroke_width*0.8
        ink_val = wetness

        motion_smooth = {"static":0.6,"controlled":0.9,"flowing":1.0,"wild":1.3}.get(motion,1.0)
        ink_decay = {"static":0.001,"controlled":0.002,"flowing":0.004,"wild":0.007}.get(motion,0.004)

        if gesture in ("press-heavy","press-turn"): pp *= 1.15
        elif gesture in ("lift-fast","flick"): pe *= 0.6
        if emphasis=="central": wp *= 1.15
        elif emphasis=="edge": ws*=1.2; we*=1.2

        # -------------------------
        # 6. Generate final samples
        # -------------------------
        samples = []
        N = len(interpolated)
        for i, (x, y) in enumerate(interpolated):
            t = i / max(N-1,1)
            pressure = ps*(1-t) + pe*t
            width = ws*(1-t) + we*t

            r = width * pressure * (1 - feibai*(1 - ink_val))
            opacity = 0.35 + 0.65*ink_val
            ink_val = max(0.05, ink_val - ink_decay)

            samples.append({
                "x": x,
                "y": y,
                "r": r,
                "opacity": opacity,
                "pressure": pressure,
                "width": width,
                "wetness": wetness,
                "feibai": feibai
            })

        return samples