"""Automatic geometric analysis of downloaded SVG glyph references.

This module measures vector contours. It deliberately does not equate SVG path
segments with historical brush strokes or infer stroke order from XML order.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

from .svg_inspector import inspect_svg_file

_TOKEN = re.compile(r"[AaCcHhLlMmQqSsTtVvZz]|[-+]?(?:\d*\.)?\d+(?:[eE][-+]?\d+)?")
_ARITY = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7}


def _lerp(a, b, t):
    return a + (b - a) * t


def _sample_path(data: str, curve_steps: int = 12):
    """Sample supported SVG path commands into subpaths; arcs are flagged."""
    tokens = _TOKEN.findall(data.replace(",", " "))
    subpaths, current_path = [], []
    x = y = sx = sy = 0.0
    previous_control = None
    command = None
    i = 0
    unsupported = []
    segment_count = 0

    def point(px, py):
        current_path.append((px, py))

    def ensure_path():
        nonlocal current_path
        if not current_path:
            current_path = [(x, y)]

    while i < len(tokens):
        if tokens[i].isalpha():
            command = tokens[i]
            i += 1
            if command.upper() == "Z":
                if current_path:
                    point(sx, sy)
                    subpaths.append(current_path)
                    current_path = []
                x, y = sx, sy
                previous_control = None
                command = None
                continue
        if command is None:
            break
        upper, relative = command.upper(), command.islower()
        if upper not in _ARITY:
            unsupported.append(upper)
            break
        arity = _ARITY[upper]
        if i + arity > len(tokens) or any(t.isalpha() for t in tokens[i:i + arity]):
            break
        vals = [float(v) for v in tokens[i:i + arity]]
        i += arity
        ox, oy = (x, y) if relative else (0.0, 0.0)
        if upper != "M":
            ensure_path()

        if upper in ("M", "L", "T"):
            nx, ny = vals[0] + ox, vals[1] + oy
            if upper == "M":
                if current_path:
                    subpaths.append(current_path)
                    current_path = []
                sx, sy = nx, ny
                point(nx, ny)
                command = "l" if relative else "L"
            elif upper == "T":
                cx, cy = (2*x-previous_control[0], 2*y-previous_control[1]) if previous_control else (x, y)
                for step in range(1, curve_steps + 1):
                    t = step / curve_steps
                    px = (1-t)**2*x + 2*(1-t)*t*cx + t*t*nx
                    py = (1-t)**2*y + 2*(1-t)*t*cy + t*t*ny
                    point(px, py)
                previous_control = (cx, cy)
            else:
                point(nx, ny)
                previous_control = None
            x, y = nx, ny
        elif upper in ("H", "V"):
            if upper == "H":
                x = vals[0] + ox
            else:
                y = vals[0] + oy
            point(x, y)
            previous_control = None
        elif upper == "Q":
            cx, cy, nx, ny = vals
            cx, cy, nx, ny = cx+ox, cy+oy, nx+ox, ny+oy
            for step in range(1, curve_steps + 1):
                t = step / curve_steps
                point((1-t)**2*x + 2*(1-t)*t*cx + t*t*nx,
                      (1-t)**2*y + 2*(1-t)*t*cy + t*t*ny)
            x, y, previous_control = nx, ny, (cx, cy)
        elif upper == "C":
            c1x,c1y,c2x,c2y,nx,ny = vals
            c1x,c1y,c2x,c2y,nx,ny = (c1x+ox,c1y+oy,c2x+ox,c2y+oy,nx+ox,ny+oy)
            for step in range(1, curve_steps + 1):
                t=step/curve_steps; u=1-t
                point(u**3*x+3*u*u*t*c1x+3*u*t*t*c2x+t**3*nx,
                      u**3*y+3*u*u*t*c1y+3*u*t*t*c2y+t**3*ny)
            x,y,previous_control=nx,ny,(c2x,c2y)
        elif upper == "S":
            c2x,c2y,nx,ny=vals
            c1x,c1y=(2*x-previous_control[0],2*y-previous_control[1]) if previous_control else (x,y)
            c2x,c2y,nx,ny=c2x+ox,c2y+oy,nx+ox,ny+oy
            for step in range(1,curve_steps+1):
                t=step/curve_steps; u=1-t
                point(u**3*x+3*u*u*t*c1x+3*u*t*t*c2x+t**3*nx,
                      u**3*y+3*u*u*t*c1y+3*u*t*t*c2y+t**3*ny)
            x,y,previous_control=nx,ny,(c2x,c2y)
        elif upper == "A":
            unsupported.append("A")
            # Endpoint is still useful for a conservative partial extent.
            nx,ny=vals[5]+ox,vals[6]+oy
            point(nx,ny); x,y=nx,ny
            previous_control=None
        segment_count += 1
    if current_path:
        subpaths.append(current_path)
    return subpaths, segment_count, sorted(set(unsupported))


def _path_metrics(subpaths):
    points=[p for sub in subpaths for p in sub]
    if not points:
        return {"sampled_points":0,"subpath_count":len(subpaths)}
    xs=[p[0] for p in points]; ys=[p[1] for p in points]
    lengths=[]
    for sub in subpaths:
        lengths.extend(math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(sub,sub[1:]))
    return {
        "sampled_points":len(points),
        "subpath_count":len(subpaths),
        "bounds":[min(xs),min(ys),max(xs),max(ys)],
        "sampled_length":round(sum(lengths),4),
    }


def analyze_svg_glyph(path: str | Path, curve_steps: int = 12) -> dict:
    """Extract reproducible contour metrics from a local SVG file."""
    path=Path(path)
    inspection=inspect_svg_file(path)
    root=ET.fromstring(path.read_bytes())
    records=[]
    command_totals=Counter()
    unsupported=[]
    all_points=[]
    for node in root.iter():
        if node.tag.rsplit("}",1)[-1] != "path":
            continue
        data=node.attrib.get("d","")
        subpaths,segments,unhandled=_sample_path(data,curve_steps)
        metrics=_path_metrics(subpaths)
        if metrics.get("bounds"):
            all_points.extend([ (metrics["bounds"][0],metrics["bounds"][1]),
                                (metrics["bounds"][2],metrics["bounds"][3]) ])
        unsupported.extend(unhandled)
        records.append({"id":node.attrib.get("id"),"segments_parsed":segments,
                        "metrics":metrics,"fill":node.attrib.get("fill"),
                        "stroke":node.attrib.get("stroke"),
                        "transform_present":bool(node.attrib.get("transform"))})
    aggregate=_path_metrics([all_points]) if all_points else {"sampled_points":0}
    vb=inspection.get("viewBox_numbers")
    if vb and vb[2] and vb[3]:
        canvas_ratio=round(vb[2]/vb[3],6)
    else:
        canvas_ratio=None
    return {
        "file":path.name,
        "file_bytes":inspection["file_bytes"],
        "viewBox":inspection.get("viewBox"),
        "canvas_aspect_ratio":canvas_ratio,
        "path_count":len(records),
        "paths":records,
        "aggregate_bounds":aggregate.get("bounds"),
        "unsupported_path_commands":sorted(set(unsupported)),
        "transform_warning":any(bool(node.attrib.get("transform")) for node in root.iter()),
        "analysis_limits":{
            "curves_sampled_at":curve_steps,
            "svg_transforms_applied":False,
            "svg_arcs_approximated_as_endpoint_only":"A" in unsupported,
            "only_path_elements_analysed":True,
            "brush_strokes_inferred":False,
            "stroke_order_inferred":False,
            "pressure_inferred":False,
        },
    }


def analyze_reference_directory(directory: str | Path, output: str | Path | None = None) -> dict:
    """Analyse all SVGs in a reference folder and emit a machine-readable report."""
    directory=Path(directory)
    reports=[]
    for path in sorted(directory.glob("*.svg")):
        reports.append(analyze_svg_glyph(path))
    report={
        "schema_version":"1.0",
        "directory":str(directory),
        "glyph_count":len(reports),
        "glyphs":reports,
        "cross_style_comparison":{
            "available":len(reports)>1,
            "comparison_basis":"observed vector contour metrics only",
            "does_not_claim":"historical brush trajectories or stroke order",
        },
    }
    if output is not None:
        target=Path(output)
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return report
