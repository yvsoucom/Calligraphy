# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
"""Load explicit repository knowledge sources for CRS v0.4.0 enrichment.

This adapter does not download data or infer compound stroke types.
It converts already-reviewed source records into a compiler input bundle.
"""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]

def _read_json(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if text.startswith("<!--"):
        text = text.split("-->", 1)[1].strip()
    return json.loads(text)

def _landmark(point: list[float], bounds: tuple[float, float, float, float]) -> dict[str, Any]:
    min_x, min_y, max_x, max_y = bounds
    span_x, span_y = max(max_x-min_x, 1.0), max(max_y-min_y, 1.0)
    x = min(1.0, max(0.0, (float(point[0])-min_x)/span_x))
    y = min(1.0, max(0.0, (float(point[1])-min_y)/span_y))
    col, row = min(2, int(x*3)), min(2, int(y*3))
    cells = [["A1","A2","A3"],["B1","B2","B3"],["C1","C2","C3"]]
    vertical = "upper" if y < 1/3 else "lower" if y >= 2/3 else "middle"
    horizontal = "left" if x < 1/3 else "right" if x >= 2/3 else "center"
    label = "center" if vertical == "middle" and horizontal == "center" else f"{vertical}-{horizontal}"
    relations, eps = [], 0.035
    if abs(x-0.5) <= eps: relations.append("ON_VERTICAL_AXIS")
    elif x < 0.5: relations.append("LEFT_OF_CENTER")
    else: relations.append("RIGHT_OF_CENTER")
    if abs(y-0.5) <= eps: relations.append("ON_HORIZONTAL_AXIS")
    elif y < 0.5: relations.append("ABOVE_CENTER")
    else: relations.append("BELOW_CENTER")
    if abs(y-x) <= eps: relations.append("MAIN_DIAGONAL")
    if abs(y-(1-x)) <= eps: relations.append("ANTI_DIAGONAL")
    return {"x": round(x, 6), "y": round(y, 6), "direction_label": label,
            "jiugongge_cell": cells[row][col], "mizige_relation": relations}

def _geometry_by_glyph(record: dict[str, Any], dataset: dict[str, Any]) -> dict[str, Any] | None:
    medians = record.get("medians")
    if not isinstance(medians, list) or not medians:
        return None
    points = [p for stroke in medians for p in stroke if isinstance(p, (list, tuple)) and len(p) >= 2]
    if not points:
        return None
    xs, ys = [float(p[0]) for p in points], [float(p[1]) for p in points]
    bounds = (min(xs), min(ys), max(xs), max(ys))
    strokes = []
    for index, stroke_points in enumerate(medians, 1):
        if not isinstance(stroke_points, list) or len(stroke_points) < 2:
            continue
        strokes.append({"stroke_index": index,
            "start": _landmark(stroke_points[0], bounds),
            "middle": _landmark(stroke_points[len(stroke_points)//2], bounds),
            "end": _landmark(stroke_points[-1], bounds)})
    return {"source_id": "hanzi-writer-data-arphic", "source_kind": "FONT_DERIVED_CENTERLINE",
        "source_locator": record.get("upstream_record_url", dataset.get("source_repository")),
        "source_blob_sha": record.get("upstream_blob_sha"),
        "license": record.get("upstream_license", dataset.get("license")),
        "not_brush_execution": True, "grid_systems": ["JIUGONGGE", "MIZIGE"], "strokes": strokes}

def load_repository_knowledge(repo_root: str | Path | None = None) -> dict[str, Any]:
    """Return a deterministic local evidence bundle; never downloads sources."""
    root = Path(repo_root) if repo_root else ROOT
    base = root / "layer1_intelligence/knowledge/sources/calligraphy/foundations"
    sequence_path = base / "character_stroke_sequences_gf0023_2020.json"
    geometry_path = base / "hanzi_writer_stroke_geometry_fallback.json"
    decomposition_path = base / "character_decomposition_cjk_decomp_mit_2026.json"
    sequence = _read_json(sequence_path) if sequence_path.exists() else {"records": []}
    geometry = _read_json(geometry_path) if geometry_path.exists() else {"records": []}
    decomposition = _read_json(decomposition_path) if decomposition_path.exists() else {"records": []}
    stroke_sequences = {x["glyph"]: x for x in sequence.get("records", []) if isinstance(x, dict) and x.get("glyph")}
    stroke_geometry = {x["glyph"]: value for x in geometry.get("records", [])
        if isinstance(x, dict) and x.get("glyph") for value in [_geometry_by_glyph(x, geometry)] if value}
    decompositions = {}
    for item in decomposition.get("records", []):
        if not isinstance(item, dict) or not item.get("glyph"):
            continue
        decompositions[item["glyph"]] = {
            "operator": item.get("operator"), "components": item.get("components", []),
            "structure_status": "SOURCE_DECOMPOSITION_CANDIDATE",
            "source_id": "cjk-decomp-mit",
            "source_locator": "https://github.com/amake/cjk-decomp/blob/c29b391fd6267e7a3541387e03a3dd60b1cd34d1/cjk-decomp.txt",
            "license": "MIT", "provenance_ref": "prov:knowledge-cjk-decomp-mit",
            "source_line": item.get("source_line")
        }
    return {"stroke_sequences": stroke_sequences, "stroke_geometry": stroke_geometry,
        "character_decompositions": decompositions, "compound_stroke_types": {},
        "source_files": {"gf0023": sequence_path.as_posix(),
            "hanzi_writer_geometry": geometry_path.as_posix(),
            "character_decomposition": decomposition_path.as_posix()}}
