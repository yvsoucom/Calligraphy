class normalize_gesture:
    def __init__(self):
        pass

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