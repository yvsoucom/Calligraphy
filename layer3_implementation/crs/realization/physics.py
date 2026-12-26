"""Adapter to the existing brush-physics engine; defaults are implementation-selected."""
from layer3_implementation.real_calligraphy.stroke_physics import StrokePhysics
BASELINE_PROFILE={"profile_id":"crs.baseline.heuristic.calligraphy.v1","origin":"implementation_selected",
 "stroke_width_cell_px":6.0,"pressure_curve":{"start":0.9,"peak":1.2,"end":0.7},
 "wetness":0.82,"feibai":0.04,"gesture":"press-lift","motion":"controlled","emphasis":"central","samples_per_segment":16}
def simulate_geometry(points,profile=None):
    cfg=dict(BASELINE_PROFILE); cfg.update(profile or {})
    width=float(cfg["stroke_width_cell_px"]); pressure=dict(cfg["pressure_curve"])
    samples=StrokePhysics().simulate_gesture_v2(size=160.0,stroke_width=width,pressure_curve=pressure,
      wetness=float(cfg["wetness"]),feibai=float(cfg["feibai"]),gesture=cfg["gesture"],motion=cfg["motion"],
      emphasis=cfg["emphasis"],num_points=int(cfg["samples_per_segment"]),points=points)
    params={"width_start":width,"width_peak":width*1.18,"width_end":width*0.82,
      "pressure_start":pressure["start"],"pressure_peak":pressure["peak"],"pressure_end":pressure["end"]}
    return samples,params
