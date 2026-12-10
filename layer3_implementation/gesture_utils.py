# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

class normalize_gesture:

    def __init__(self):
        pass

    @staticmethod
    def normalize_gesture_kwargs(kwargs):
        # --------------------------
        # 1. PRESSURE (STRING → DICT)
        # --------------------------
        pressure = kwargs.get("pressure_curve") or kwargs.get("pressure")
        pressure_map = {
            "light":  {"start": 0.5, "peak": 0.8, "end": 0.3},
            "medium": {"start": 1.0, "peak": 1.2, "end": 0.8},
            "heavy":  {"start": 1.5, "peak": 2.0, "end": 1.2},
            "flowing": {"start": 0.9, "peak": 1.1, "end": 0.7},
        }
        if isinstance(pressure, str):
            pressure = pressure_map.get(
                pressure.lower(),
                {"start": 1.0, "peak": 1.0, "end": 1.0}
            )
        if not isinstance(pressure, dict):
            pressure = {"start": 1.0, "peak": 1.0, "end": 1.0}

        # --------------------------
        # 2. GESTURE
        # --------------------------
        gesture = kwargs.get("gesture", "press-lift")
        gesture_map = {"press-lift": "press-lift", "press": "press", "lift": "lift"}
        gesture = gesture_map.get(gesture, "press-lift")

        # --------------------------
        # 3. MOTION
        # --------------------------
        motion = kwargs.get("motion", "flowing")

        # --------------------------
        # 4. INK
        # --------------------------
        ink = kwargs.get("ink", {})
        if isinstance(ink, dict):
            wetness = ink.get("wetness", 0.8)
            feibai = ink.get("feibai", 0.0)
        else:
            wetness = 0.8
            feibai = 0.0
        ink = {"wetness": wetness, "feibai": feibai}

        # --------------------------
        # 5. WIDTH VARIATION (STRING / dict → dict)
        # --------------------------
        width_var = kwargs.get("width_variation", {})
        # default stroke width profile
        default_width = {"start": 2.0, "peak": 2.4, "end": 0.8}
        if isinstance(width_var, dict):
            width_start = width_var.get("start", default_width["start"])
            width_peak  = width_var.get("peak", default_width["peak"])
            width_end   = width_var.get("end", default_width["end"])
        else:
            width_start = default_width["start"]
            width_peak  = default_width["peak"]
            width_end   = default_width["end"]

        # --------------------------
        # 6. RETURN NORMALIZED RESULT
        # --------------------------
        return {
            **kwargs,

            "pressure_curve": pressure,
            "gesture": gesture,
            "motion": motion,
            "ink": ink,
            "width_variation": {"start": width_start, "peak": width_peak, "end": width_end},

            # unpacked for fast rendering / physics
            "pressure_start": pressure["start"],
            "pressure_peak": pressure["peak"],
            "pressure_end": pressure["end"],
            "wetness": wetness,
            "feibai": feibai,
            "width_start": width_start,
            "width_peak": width_peak,
            "width_end": width_end,
        }