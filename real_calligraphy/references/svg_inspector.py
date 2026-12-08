"""Inspect SVG contour assets without interpreting paths as pen trajectories.

SVG path data encodes visible vector geometry. This module reports structural
metadata only; it does not infer stroke order, brush movement, pressure, or speed.
"""
from __future__ import annotations

import re
from pathlib import Path
from xml.etree import ElementTree as ET

_COMMAND_RE = re.compile(r"[AaCcHhLlMmQqSsTtVvZz]")
_DIMENSION_RE = re.compile(r"^\s*([0-9]+(?:\.[0-9]+)?)\s*(px)?\s*$", re.I)


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _dimension(value: str | None):
    if value is None:
        return None
    match = _DIMENSION_RE.match(value)
    return float(match.group(1)) if match else value


def inspect_svg_bytes(payload: bytes) -> dict:
    """Return conservative metadata about an SVG byte sequence."""
    upper = payload[: min(len(payload), 65536)].upper()
    if b"<!DOCTYPE" in upper or b"<!ENTITY" in upper:
        raise ValueError("SVG with DTD/entity declarations is not accepted")

    try:
        root = ET.fromstring(payload)
    except ET.ParseError as exc:
        raise ValueError(f"Invalid SVG XML: {exc}") from exc

    if _local_name(root.tag) != "svg":
        raise ValueError("XML root element is not <svg>")

    elements = {}
    path_records = []
    for node in root.iter():
        name = _local_name(node.tag)
        elements[name] = elements.get(name, 0) + 1
        if name == "path":
            path_data = node.attrib.get("d", "")
            commands = _COMMAND_RE.findall(path_data)
            path_records.append({
                "data_characters": len(path_data),
                "command_count": len(commands),
                "command_histogram": {
                    command: commands.count(command)
                    for command in sorted(set(commands))
                },
                "fill": node.attrib.get("fill"),
                "stroke": node.attrib.get("stroke"),
                "transform": node.attrib.get("transform"),
            })

    view_box = root.attrib.get("viewBox")
    parsed_view_box = None
    if view_box:
        parts = re.split(r"[\s,]+", view_box.strip())
        if len(parts) == 4:
            try:
                parsed_view_box = [float(part) for part in parts]
            except ValueError:
                parsed_view_box = None

    return {
        "valid_svg_xml": True,
        "root_attributes": dict(root.attrib),
        "width": _dimension(root.attrib.get("width")),
        "height": _dimension(root.attrib.get("height")),
        "viewBox": view_box,
        "viewBox_numbers": parsed_view_box,
        "element_counts": elements,
        "path_count": len(path_records),
        "paths": path_records,
        "interpretation": {
            "observed_data": "vector contour/path representation",
            "brush_trajectory_inferred": False,
            "stroke_order_inferred": False,
            "pressure_inferred": False,
        },
    }


def inspect_svg_file(path: str | Path) -> dict:
    """Inspect an SVG file and include its local path."""
    source = Path(path)
    result = inspect_svg_bytes(source.read_bytes())
    result["file"] = str(source)
    result["file_bytes"] = source.stat().st_size
    return result
