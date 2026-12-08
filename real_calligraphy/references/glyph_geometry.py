"""Conservative geometric analysis of SVG glyph references.

SVG contours describe visible vector shapes, not historical brush trajectories.
This module measures geometry and attaches source metadata without inferring
stroke order, pressure, speed, or tip orientation.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
from xml.etree import ElementTree as ET

from .svg_inspector import inspect_svg_file

_TOKEN = re.compile(r"[AaCcHhLlMmQqSsTtVvZz]|[-+]?(?:\d*\.)?\d+(?:[eE][-+]?\d+)?")
_ARITY = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7}
_SUPPORTED_ELEMENTS = {"svg", "g", "defs", "metadata", "title", "desc", "namedview", "path"}



def _sample_arc(x1, y1, rx, ry, rotation, large_arc, sweep, x2, y2, steps):
    """Sample an SVG elliptical arc using the SVG endpoint-to-center conversion."""
    rx, ry = abs(rx), abs(ry)
    if rx == 0 or ry == 0 or (x1 == x2 and y1 == y2):
        return [(x2, y2)]
    phi = math.radians(rotation % 360.0)
    cos_phi, sin_phi = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2.0, (y1 - y2) / 2.0
    xp = cos_phi * dx + sin_phi * dy
    yp = -sin_phi * dx + cos_phi * dy
    scale = xp*xp/(rx*rx) + yp*yp/(ry*ry)
    if scale > 1:
        factor = math.sqrt(scale)
        rx, ry = rx*factor, ry*factor
    numerator = max(0.0, rx*rx*ry*ry-rx*rx*yp*yp-ry*ry*xp*xp)
    denominator = rx*rx*yp*yp+ry*ry*xp*xp
    coefficient = 0.0 if denominator == 0 else math.sqrt(numerator/denominator)
    if bool(large_arc) == bool(sweep):
        coefficient = -coefficient
    cxp = coefficient * (rx * yp / ry)
    cyp = coefficient * (-ry * xp / rx)
    cx = cos_phi*cxp - sin_phi*cyp + (x1+x2)/2.0
    cy = sin_phi*cxp + cos_phi*cyp + (y1+y2)/2.0

    ux, uy = (xp-cxp)/rx, (yp-cyp)/ry
    vx, vy = (-xp-cxp)/rx, (-yp-cyp)/ry
    theta = math.atan2(uy, ux)
    delta = math.atan2(ux*vy-uy*vx, ux*vx+uy*vy)
    if not sweep and delta > 0:
        delta -= 2*math.pi
    elif sweep and delta < 0:
        delta += 2*math.pi
    points = []
    for index in range(1, steps+1):
        angle = theta + delta*index/steps
        px = rx*math.cos(angle)
        py = ry*math.sin(angle)
        points.append((cx+cos_phi*px-sin_phi*py,
                       cy+sin_phi*px+cos_phi*py))
    points[-1] = (x2, y2)
    return points

def _sample_path(data: str, curve_steps: int = 16):
    """Sample M/L/H/V/C/S/Q/T commands; report arcs and malformed tails."""
    tokens = _TOKEN.findall(data.replace(",", " "))
    subpaths, current_path = [], []
    x = y = sx = sy = 0.0
    previous_control = None
    previous_curve_kind = None
    command = None
    i = 0
    unsupported = []

    def point(px, py):
        current_path.append((px, py))

    def ensure_path():
        if not current_path:
            current_path.append((x, y))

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
                previous_curve_kind = None
                command = None
                continue
        if command is None:
            unsupported.append("MALFORMED")
            break
        upper, relative = command.upper(), command.islower()
        if upper not in _ARITY:
            unsupported.append(upper)
            break
        arity = _ARITY[upper]
        if i + arity > len(tokens) or any(t.isalpha() for t in tokens[i:i + arity]):
            unsupported.append("MALFORMED")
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
                previous_control = None
                previous_curve_kind = None
            elif upper == "T":
                if previous_curve_kind in ("Q", "T") and previous_control is not None:
                    cx, cy = 2*x-previous_control[0], 2*y-previous_control[1]
                else:
                    cx, cy = x, y
                for step in range(1, curve_steps + 1):
                    t = step / curve_steps
                    point((1-t)**2*x + 2*(1-t)*t*cx + t*t*nx,
                          (1-t)**2*y + 2*(1-t)*t*cy + t*t*ny)
                previous_control = (cx, cy)
                previous_curve_kind = "T"
            else:
                point(nx, ny)
                previous_control = None
                previous_curve_kind = None
            x, y = nx, ny
        elif upper in ("H", "V"):
            if upper == "H":
                x = vals[0] + ox
            else:
                y = vals[0] + oy
            point(x, y)
            previous_control = None
            previous_curve_kind = None
        elif upper == "Q":
            cx, cy, nx, ny = vals
            cx, cy, nx, ny = cx+ox, cy+oy, nx+ox, ny+oy
            for step in range(1, curve_steps + 1):
                t = step / curve_steps
                point((1-t)**2*x + 2*(1-t)*t*cx + t*t*nx,
                      (1-t)**2*y + 2*(1-t)*t*cy + t*t*ny)
            x, y, previous_control, previous_curve_kind = nx, ny, (cx, cy), "Q"
        elif upper == "C":
            c1x,c1y,c2x,c2y,nx,ny = vals
            c1x,c1y,c2x,c2y,nx,ny = (c1x+ox,c1y+oy,c2x+ox,c2y+oy,nx+ox,ny+oy)
            for step in range(1, curve_steps + 1):
                t=step/curve_steps
                u=1-t
                point(u**3*x+3*u*u*t*c1x+3*u*t*t*c2x+t**3*nx,
                      u**3*y+3*u*u*t*c1y+3*u*t*t*c2y+t**3*ny)
            x,y,previous_control,previous_curve_kind=nx,ny,(c2x,c2y),"C"
        elif upper == "S":
            c2x,c2y,nx,ny=vals
            if previous_curve_kind in ("C", "S") and previous_control is not None:
                c1x,c1y=2*x-previous_control[0],2*y-previous_control[1]
            else:
                c1x,c1y=x,y
            c2x,c2y,nx,ny=c2x+ox,c2y+oy,nx+ox,ny+oy
            for step in range(1,curve_steps+1):
                t=step/curve_steps
                u=1-t
                point(u**3*x+3*u*u*t*c1x+3*u*t*t*c2x+t**3*nx,
                      u**3*y+3*u*u*t*c1y+3*u*t*t*c2y+t**3*ny)
            x,y,previous_control,previous_curve_kind=nx,ny,(c2x,c2y),"S"
        elif upper == "A":
            rx,ry,rotation,large_arc,sweep,nx,ny=vals
            nx,ny=nx+ox,ny+oy
            for arc_point in _sample_arc(x,y,rx,ry,rotation,int(large_arc),int(sweep),nx,ny,curve_steps):
                point(*arc_point)
            x,y=nx,ny
            previous_control=None
            previous_curve_kind=None
    if current_path:
        subpaths.append(current_path)
    if i < len(tokens):
        unsupported.append("UNPARSED_TAIL")
    return subpaths, sorted(set(unsupported))


def _path_metrics(subpaths):
    points=[p for sub in subpaths for p in sub]
    if not points:
        return {"sampled_points":0,"subpath_count":len(subpaths),"sampled_length":0.0}
    xs=[p[0] for p in points]
    ys=[p[1] for p in points]
    length=sum(math.hypot(b[0]-a[0],b[1]-a[1])
               for sub in subpaths for a,b in zip(sub,sub[1:]))
    return {"sampled_points":len(points),"subpath_count":len(subpaths),
            "bounds":[min(xs),min(ys),max(xs),max(ys)],
            "sampled_length":round(length,4)}


def _load_manifest(manifest):
    if manifest is None:
        return {}
    data=json.loads(Path(manifest).read_text(encoding="utf-8"))
    return {item["filename"]: item for item in data.get("references", [])}


def analyze_svg_glyph(path: str | Path, curve_steps: int = 16, source_metadata: dict | None = None) -> dict:
    """Extract contour metrics and provenance for one SVG."""
    path=Path(path)
    inspection=inspect_svg_file(path)
    payload=path.read_bytes()
    root=ET.fromstring(payload)
    records=[]
    unsupported=[]
    all_bounds=[]
    non_path_elements={}
    transforms=[]
    for node in root.iter():
        tag=node.tag.rsplit("}",1)[-1]
        if tag == "path":
            subpaths,unhandled=_sample_path(node.attrib.get("d",""),curve_steps)
            metrics=_path_metrics(subpaths)
            if metrics.get("bounds"):
                all_bounds.append(metrics["bounds"])
            unsupported.extend(unhandled)
            records.append({"id":node.attrib.get("id"),"metrics":metrics,
                            "fill":node.attrib.get("fill"),"stroke":node.attrib.get("stroke"),
                            "transform":node.attrib.get("transform")})
        elif tag not in _SUPPORTED_ELEMENTS:
            non_path_elements[tag]=non_path_elements.get(tag,0)+1
        if node.attrib.get("transform"):
            transforms.append({"element":tag,"value":node.attrib["transform"]})
    aggregate=([min(b[0] for b in all_bounds),min(b[1] for b in all_bounds),
                max(b[2] for b in all_bounds),max(b[3] for b in all_bounds)] if all_bounds else None)
    vb=inspection.get("viewBox_numbers")
    ratio=round(vb[2]/vb[3],6) if vb and vb[2] and vb[3] else None
    return {
        "file":path.name,"sha256":hashlib.sha256(payload).hexdigest(),"file_bytes":len(payload),
        "viewBox":inspection.get("viewBox"),"canvas_aspect_ratio":ratio,
        "element_counts":inspection.get("element_counts",{}),"path_count":len(records),
        "paths":records,"aggregate_bounds":aggregate,
        "unsupported_path_commands":sorted(set(unsupported)),
        "non_path_graphics_elements":non_path_elements,"transforms_found":transforms,
        "source":source_metadata or {},
        "analysis_limits":{
            "curves_sampled_at":curve_steps,"svg_transforms_applied":False,
            "svg_arcs_sampled":True,
            "non_path_graphics_analysed":False,"brush_strokes_inferred":False,
            "stroke_order_inferred":False,"pressure_inferred":False,"tip_orientation_inferred":False,
        },
    }


def analyze_reference_directory(directory: str | Path, output: str | Path | None = None,
                                manifest: str | Path | None = None) -> dict:
    """Analyse SVG references and associate exact manifest metadata by filename."""
    directory=Path(directory)
    metadata=_load_manifest(manifest)
    reports=[]
    for path in sorted(directory.glob("*.svg")):
        reports.append(analyze_svg_glyph(path, source_metadata=metadata.get(path.name, {})))
    style_groups={}
    for glyph in reports:
        style=glyph.get("source",{}).get("style","unclassified")
        style_groups.setdefault(style,[]).append(glyph["file"])
    report={
        "schema_version":"1.1","directory":str(directory),
        "manifest":str(manifest) if manifest else None,"glyph_count":len(reports),
        "glyphs":reports,"style_groups":style_groups,
        "cross_style_comparison":{
            "available":len(reports)>1,
            "comparison_basis":"sampled visible SVG vector contours and bounds",
            "does_not_claim":"historical brush trajectories, stroke order, pressure, or tip orientation",
        },
    }
    if output is not None:
        target=Path(output)
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return report
