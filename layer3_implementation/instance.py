"""Compile a Layer-2 character description into a detailed machine notation instance.

Coordinates and brush dynamics are explicit machine parameters. The compiler does
not claim that estimated geometry is an authoritative historical trace.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations
import hashlib
import json
from copy import deepcopy

SUPPORTED_SCRIPTS = {"kaishu", "xingshu", "caoshu", "lishu", "zhuanshu"}
STROKE_TYPES = {"dian", "heng", "shu", "pie", "na", "ti", "zhe", "gou", "compound"}

class NotationValidationError(ValueError):
    """Raised when a Layer-2 notation description is invalid."""

def _point(value, label):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise NotationValidationError(f"{label} must be [x, y]")
    x, y = value
    if not all(isinstance(v, (int, float)) for v in (x, y)):
        raise NotationValidationError(f"{label} coordinates must be numeric")
    if not (0 <= x <= 1 and 0 <= y <= 1):
        raise NotationValidationError(f"{label} must be within normalized 0..1 bounds")
    return [round(float(x), 5), round(float(y), 5)]

def compile_instance(description, *, canvas_px=1024):
    """Compile {character, script, source, strokes} into an executable instance.

    Each stroke contains order, type, and path. A path point is [x,y] or
    {point:[x,y], pressure:0..1, speed:0..1}.
    """
    if not isinstance(description, dict):
        raise NotationValidationError("description must be an object")
    character = description.get("character")
    script = description.get("script", "kaishu")
    strokes = description.get("strokes")
    if not isinstance(character, str) or not character.strip():
        raise NotationValidationError("character is required")
    if script not in SUPPORTED_SCRIPTS:
        raise NotationValidationError(f"unsupported script: {script}")
    if not isinstance(strokes, list) or not strokes:
        raise NotationValidationError("strokes must be a non-empty list")
    if not isinstance(canvas_px, int) or canvas_px < 64:
        raise NotationValidationError("canvas_px must be an integer >= 64")
    if any(not isinstance(s, dict) for s in strokes):
        raise NotationValidationError("each stroke must be an object")
    ordered = sorted(strokes, key=lambda s: s.get("order", 0))
    if [s.get("order") for s in ordered] != list(range(1, len(ordered) + 1)):
        raise NotationValidationError("stroke order must be consecutive from 1")
    instructions, all_points = [], []
    for stroke in ordered:
        kind = stroke.get("type")
        if kind not in STROKE_TYPES:
            raise NotationValidationError(f"unknown stroke type: {kind}")
        raw_path = stroke.get("path")
        if not isinstance(raw_path, list) or len(raw_path) < 2:
            raise NotationValidationError(f"stroke {stroke['order']} needs at least two path points")
        path = []
        for index, raw in enumerate(raw_path):
            if isinstance(raw, dict):
                point = _point(raw.get("point"), f"stroke {stroke['order']} point {index}")
                pressure, speed = raw.get("pressure", 0.5), raw.get("speed", 0.5)
            else:
                point = _point(raw, f"stroke {stroke['order']} point {index}")
                pressure, speed = 0.5, 0.5
            if not isinstance(pressure, (int, float)) or not 0 <= pressure <= 1:
                raise NotationValidationError("pressure must be within 0..1")
            if not isinstance(speed, (int, float)) or not 0 <= speed <= 1:
                raise NotationValidationError("speed must be within 0..1")
            path.append({"point": point, "pixel": [round(point[0]*(canvas_px-1),2), round(point[1]*(canvas_px-1),2)],
                         "pressure": round(float(pressure),3), "speed": round(float(speed),3)})
            all_points.append(point)
        instructions.append({
            "instruction_id": f"stroke-{stroke['order']:02d}", "sequence": stroke["order"],
            "stroke_type": kind, "name": stroke.get("name", ""), "path": path,
            "brush": {"model": "generic_chinese_brush", "angle_degrees": stroke.get("brush_angle",45),
                      "pressure_interpolation": "linear", "speed_interpolation": "linear", "lift_at_end": True},
            "connection": stroke.get("connection", "separate"), "notes": stroke.get("notes", "")})
    xs, ys = [p[0] for p in all_points], [p[1] for p in all_points]
    payload = {"character": character, "script": script,
               "notation_version": description.get("notation_version","0.1.0"), "strokes": instructions}
    digest = hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True).encode("utf-8")).hexdigest()[:20]
    return {
        "machine_notation_version":"0.1.0", "instance_id":"calligraphy-"+digest,
        "domain":"chinese_calligraphy", "target":{"character":character,"script":script},
        "notation":{"name":"Calligraphy Stroke Notation","version":payload["notation_version"],
                    "coordinate_system":"normalized_top_left"},
        "canvas":{"width":canvas_px,"height":canvas_px,"background":"transparent"},
        "layout":{"bounding_box_normalized":[round(min(xs),5),round(min(ys),5),round(max(xs),5),round(max(ys),5)]},
        "execution":{"mode":"ordered_brush_strokes","stroke_count":len(instructions),
                     "preserve_sequence":True,"rendering_hint":"variable_width_brush_outline"},
        "brush_profile":{"brush_type":"generic_chinese_brush","ink":{"color":"#171411","opacity":1.0},
                         "width_model":"pressure_and_speed","calibration":"abstract_normalized_parameters"},
        "stroke_instructions":instructions,
        "provenance":deepcopy(description.get("source",{"kind":"human_or_agent_supplied_estimate",
                     "reference":None,"confidence":0.0,"validation":"unreviewed"})),
        "limitations":["Geometry reliability depends on its source description.",
                       "This is executable notation, not proof of calligraphic authenticity.",
                       "Physical brush dynamics require device-specific calibration."]}

def load_description(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)

def save_instance(instance, path):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(instance, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
