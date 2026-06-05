class Stroke:
    def __init__(self, data: dict, char_hint: dict = None):

        self.raw = data  # always keep original

        # --- semantic layer ---
        self.type = data.get("type")          # heng / shu / pie
        self.category = data.get("category")  # kaishu / xingshu / caoshu
        self.style = data.get("style")        # angshizi etc.

        # --- geometry layer ---
        self.start = tuple(data.get("start", (0, 0)))
        self.end = tuple(data.get("end", (0, 0)))
        self.segments = data.get("segments", [])

        # --- physics layer ---
        params = data.get("params", {})

        self.width_variation = params.get("width_variation")
        self.pressure_curve = params.get("pressure_curve")
        self.gesture = params.get("gesture_trajectory")
        self.ink = params.get("ink")

        # --- AI / context layer ---
        self.char_hint = char_hint or {} 