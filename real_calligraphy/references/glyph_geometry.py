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
_NON_PATH_GRAPHICS = {"circle", "ellipse", "image", "line", "polygon", "polyline", "rect", "text", "use"}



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
    character = data.get("character")
    records = {}
    for item in data.get("references", []):
        record = dict(item)
        record.setdefault("character", character)
        records[item["filename"]] = record
    return records



def _normalized_contour_samples(points, bounds, limit=384):
    """Return a deterministic, aspect-preserving point-cloud sample in unit coordinates."""
    if not points or not bounds:
        return []
    min_x, min_y, max_x, max_y = bounds
    scale = max(max_x-min_x, max_y-min_y)
    if scale <= 0:
        return []
    stride = max(1, math.ceil(len(points)/limit))
    selected = points[::stride][:limit]
    return [[round((x-min_x)/scale, 6), round((y-min_y)/scale, 6)]
            for x, y in selected]


def _chamfer_distance(left, right):
    """Symmetric mean nearest-neighbour distance between normalized contour samples."""
    if not left or not right:
        return None
    def directed(source, target):
        total = 0.0
        for x, y in source:
            nearest = min(math.hypot(x-u, y-v) for u, v in target)
            total += nearest
        return total / len(source)
    return round((directed(left, right) + directed(right, left))/2.0, 6)

def _path_shape_features(subpaths, glyph_bounds):
    metrics = _path_metrics(subpaths)
    bounds = metrics.get("bounds")
    if not bounds or not glyph_bounds:
        return {**metrics, "shape_class": "empty", "normalized_center": None, "normalized_bounds": None}
    x0, y0, x1, y1 = bounds
    width, height = x1-x0, y1-y0
    pts = [p for sub in subpaths for p in sub]
    cx = sum(p[0] for p in pts)/len(pts)
    cy = sum(p[1] for p in pts)/len(pts)
    scale = max(glyph_bounds[2]-glyph_bounds[0], glyph_bounds[3]-glyph_bounds[1]) or 1.0
    elongation = max(width, height)/max(min(width, height), 1e-9)
    if elongation < 1.35:
        shape_class = "compact_or_near_square"
    elif width > height:
        shape_class = "horizontally_elongated"
    else:
        shape_class = "vertically_elongated"
    area = 0.0
    for sub in subpaths:
        if len(sub) > 2:
            area += sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(sub, sub[1:]+sub[:1]))/2.0
    return {**metrics, "width": round(width,4), "height": round(height,4),
        "aspect_ratio": round(width/height,6) if height else None,
        "elongation": round(elongation,6), "shape_class": shape_class,
        "normalized_center": [round((cx-glyph_bounds[0])/scale,6), round((cy-glyph_bounds[1])/scale,6)],
        "normalized_bounds": [round((x0-glyph_bounds[0])/scale,6), round((y0-glyph_bounds[1])/scale,6),
                              round((x1-glyph_bounds[0])/scale,6), round((y1-glyph_bounds[1])/scale,6)],
        "signed_area_estimate": round(area,4),
        "area_method": "shoelace_on_sampled_subpaths_approximation"}

def _path_spatial_relations(features):
    relations = []
    for i, left in enumerate(features):
        lb = left.get("normalized_bounds")
        if not lb: continue
        for j in range(i+1, len(features)):
            rb = features[j].get("normalized_bounds")
            if not rb: continue
            ox = max(0.0, min(lb[2],rb[2])-max(lb[0],rb[0]))
            oy = max(0.0, min(lb[3],rb[3])-max(lb[1],rb[1]))
            gx = max(0.0, max(lb[0],rb[0])-min(lb[2],rb[2]))
            gy = max(0.0, max(lb[1],rb[1])-min(lb[3],rb[3]))
            relation = "bounding_boxes_overlap" if ox and oy else (
                "primarily_horizontal_separation" if gx > gy else "primarily_vertical_separation")
            relations.append({"path_indices":[i,j], "relation":relation,
                "horizontal_gap":round(gx,6), "vertical_gap":round(gy,6),
                "overlap_area":round(ox*oy,6)})
    return relations

def analyze_svg_glyph(path: str | Path, curve_steps: int = 16, source_metadata: dict | None = None) -> dict:
    """Extract contour metrics and provenance for one SVG."""
    path=Path(path)
    inspection=inspect_svg_file(path)
    payload=path.read_bytes()
    root=ET.fromstring(payload)
    records=[]
    unsupported=[]
    all_bounds=[]
    all_sample_points=[]
    total_contour_length=0.0
    total_subpaths=0
    non_path_elements={}
    transforms=[]
    path_subpaths=[]
    for node in root.iter():
        tag=node.tag.rsplit("}",1)[-1]
        if tag == "path":
            subpaths,unhandled=_sample_path(node.attrib.get("d",""),curve_steps)
            metrics=_path_metrics(subpaths)
            if metrics.get("bounds"):
                all_bounds.append(metrics["bounds"])
            path_subpaths.append(subpaths)
            all_sample_points.extend(point for subpath in subpaths for point in subpath)
            total_contour_length += metrics.get("sampled_length", 0.0)
            total_subpaths += metrics.get("subpath_count", 0)
            unsupported.extend(unhandled)
            records.append({"id":node.attrib.get("id"),"metrics":metrics,
                            "fill":node.attrib.get("fill"),"stroke":node.attrib.get("stroke"),
                            "transform":node.attrib.get("transform")})
        elif tag in _NON_PATH_GRAPHICS:
            non_path_elements[tag]=non_path_elements.get(tag,0)+1
        if node.attrib.get("transform"):
            transforms.append({"element":tag,"value":node.attrib["transform"]})
    aggregate=([min(b[0] for b in all_bounds),min(b[1] for b in all_bounds),
                max(b[2] for b in all_bounds),max(b[3] for b in all_bounds)] if all_bounds else None)
    vb=inspection.get("viewBox_numbers")
    ratio=round(vb[2]/vb[3],6) if vb and vb[2] and vb[3] else None
    normalized_samples=_normalized_contour_samples(all_sample_points,aggregate)
    path_features=[_path_shape_features(subpaths,aggregate) for subpaths in path_subpaths]
    path_relations=_path_spatial_relations(path_features)
    glyph_width=(aggregate[2]-aggregate[0]) if aggregate else 0.0
    glyph_height=(aggregate[3]-aggregate[1]) if aggregate else 0.0
    glyph_aspect=round(glyph_width/glyph_height,6) if glyph_height else None
    shape_descriptor={
        "aspect_ratio":glyph_aspect,
        "sampled_contour_length":round(total_contour_length,4),
        "sampled_point_count":len(all_sample_points),
        "subpath_count":total_subpaths,
        "comparison_sample_count":len(normalized_samples),
        "normalization":"uniform_scale_to_max_glyph_dimension; aspect_ratio_preserved",
    }
    return {
        "file":path.name,"sha256":hashlib.sha256(payload).hexdigest(),"file_bytes":len(payload),
        "viewBox":inspection.get("viewBox"),"canvas_aspect_ratio":ratio,
        "element_counts":inspection.get("element_counts",{}),"path_count":len(records),
        "paths":records,"aggregate_bounds":aggregate,
        "path_shape_features":path_features,
        "path_spatial_relations":path_relations,
        "shape_descriptor":shape_descriptor,
        "normalized_contour_samples":normalized_samples,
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
    comparisons=[]
    for index, left in enumerate(reports):
        for right in reports[index+1:]:
            comparisons.append({
                "left":left["file"],
                "right":right["file"],
                "symmetric_chamfer_distance":_chamfer_distance(
                    left["normalized_contour_samples"], right["normalized_contour_samples"]),
                "aspect_ratio_difference":(
                    round(abs(left["shape_descriptor"]["aspect_ratio"]-
                              right["shape_descriptor"]["aspect_ratio"]),6)
                    if left["shape_descriptor"]["aspect_ratio"] is not None and
                       right["shape_descriptor"]["aspect_ratio"] is not None else None
                ),
            })
    report={
        "schema_version":"1.2","directory":str(directory),
        "manifest":str(manifest) if manifest else None,"glyph_count":len(reports),
        "glyphs":reports,"style_groups":style_groups,
        "pairwise_shape_comparison":comparisons,
        "cross_style_comparison":{
            "available":len(reports)>1,
            "comparison_basis":"aspect-preserving normalized contour point clouds; symmetric Chamfer distance",
            "interpretation":"approximate vector-outline similarity only; not pixel IoU, source-image validation, or brush-motion similarity",
            "does_not_claim":"historical brush trajectories, stroke order, pressure, or tip orientation",
        },
    }
    if output is not None:
        target=Path(output)
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return report
