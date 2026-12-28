"""Deterministic Layer-3 page, line and character layout.

All coordinates are output-space pixels with a top-left origin and +x/+y axes.
Source score/page format is never mutated. The default A4 page is an output
profile selected by this renderer, not evidence about a historical witness.
"""
from __future__ import annotations

MM_PER_INCH = 25.4
DEFAULT_DPI = 96.0
A4_MM = (210.0, 297.0)


def _merge(*values):
    result = {}
    for value in values:
        if isinstance(value, dict):
            result.update(value)
    return result


def _page_dimensions(config):
    cfg = dict(config or {})
    fmt = str(cfg.get("format", "A4")).lower()
    units = str(cfg.get("units", "mm")).lower()
    dpi = float(cfg.get("dpi", DEFAULT_DPI))
    if dpi <= 0:
        raise ValueError("output_page.dpi must be positive")
    if fmt == "a4":
        width, height = A4_MM
        units = "mm"
    elif fmt == "square":
        side = float(cfg.get("side", cfg.get("width", 210.0)))
        width = height = side
    elif fmt == "custom":
        if "width" not in cfg or "height" not in cfg:
            raise ValueError("custom output_page requires width and height")
        width, height = float(cfg["width"]), float(cfg["height"])
    else:
        raise ValueError(f"unsupported output page format: {cfg.get('format')!r}")
    if width <= 0 or height <= 0:
        raise ValueError("output page dimensions must be positive")
    if units == "mm":
        factor = dpi / 25.4
    elif units in {"in", "inch", "inches"}:
        factor = dpi
    elif units == "px":
        factor = 1.0
    else:
        raise ValueError(f"unsupported output page units: {units!r}")
    width_px, height_px = width * factor, height * factor
    orientation = str(cfg.get("orientation", "portrait")).lower()
    if orientation not in {"portrait", "landscape"}:
        raise ValueError("output_page.orientation must be portrait or landscape")
    if orientation == "portrait" and width_px > height_px:
        width_px, height_px = height_px, width_px
    if orientation == "landscape" and height_px > width_px:
        width_px, height_px = height_px, width_px
    return width_px, height_px, {"format": cfg.get("format", "A4"),
        "orientation": orientation, "units": units, "dpi": dpi,
        "origin": "implementation_default" if not config else cfg.get("origin", "runtime_profile")}


def _margins(layout):
    margins = layout.get("margins") if isinstance(layout, dict) else None
    margins = margins if isinstance(margins, dict) else {}
    result = {key: float(margins.get(key, 0.08))
              for key in ("top", "right", "bottom", "left")}
    for key, value in result.items():
        if not 0 <= value < 0.5:
            raise ValueError(f"layout margin {key} must be in [0, 0.5)")
    if result["left"] + result["right"] >= 1 or result["top"] + result["bottom"] >= 1:
        raise ValueError("opposing margins leave no content rectangle")
    return result


def _grid_spec(layout):
    spec = layout.get("guide_grid", layout.get("grid")) if isinstance(layout, dict) else None
    if not isinstance(spec, dict):
        return None
    kind = str(spec.get("type", spec.get("kind", ""))).lower()
    divisions = 3 if kind in {"jiugongge", "nine_palace", "3x3"} else 9 if kind in {"shu_dao_9x9", "9x9"} else spec.get("divisions")
    if divisions not in (3, 9):
        return None
    return {"type": kind or f"{divisions}x{divisions}", "divisions": divisions,
            "advisory": True, "visible": bool(spec.get("visible", False))}


def calculate_layout(work, output_page=None):
    """Attach deterministic output frames to an already realized work tree."""
    width, height, page_meta = _page_dimensions(output_page)
    root_layout = work.get("context", {}).get("layout", {})
    pages = work.get("pages", [])
    warnings = []
    page_frames = []
    min_cell = float((output_page or {}).get("min_character_cell_px", 24.0))
    if min_cell <= 0:
        raise ValueError("min_character_cell_px must be positive")

    for page_index, page in enumerate(pages):
        page_layout = _merge(root_layout, page.get("context", {}).get("layout", {}))
        margins = _margins(page_layout)
        left, right = width * margins["left"], width * (1 - margins["right"])
        top, bottom = height * margins["top"], height * (1 - margins["bottom"])
        content_w, content_h = right - left, bottom - top
        lines = page.get("lines", [])
        line_count = len(lines)
        if not line_count:
            page["layout_frame"] = {"bounds": [left, top, content_w, content_h]}
            continue
        writing_mode = str(page_layout.get("writing_mode", "vertical")).lower()
        if writing_mode not in {"vertical", "horizontal"}:
            raise ValueError(f"unsupported writing_mode: {writing_mode!r}")
        line_order = str(page_layout.get("line_order", "right-to-left" if writing_mode == "vertical" else "top-to-bottom")).lower()
        char_direction = str(page_layout.get("character_direction", "top-to-bottom" if writing_mode == "vertical" else "left-to-right")).lower()
        line_pitch = content_w / line_count if writing_mode == "vertical" else content_h / line_count
        line_frames = []
        for line_index, line in enumerate(lines):
            line_layout = _merge(page_layout, line.get("context", {}).get("layout", {}))
            chars = line.get("characters", [])
            char_count = len(chars)
            if writing_mode == "vertical":
                if line_order == "right-to-left":
                    line_center = right - line_pitch * (line_index + 0.5)
                elif line_order == "left-to-right":
                    line_center = left + line_pitch * (line_index + 0.5)
                else:
                    raise ValueError(f"unsupported vertical line_order: {line_order!r}")
                char_pitch = content_h / max(char_count, 1)
            else:
                if line_order == "top-to-bottom":
                    line_center = top + line_pitch * (line_index + 0.5)
                elif line_order == "bottom-to-top":
                    line_center = bottom - line_pitch * (line_index + 0.5)
                else:
                    raise ValueError(f"unsupported horizontal line_order: {line_order!r}")
                char_pitch = content_w / max(char_count, 1)
            char_frames = []
            for char_index, char in enumerate(chars):
                char_layout = _merge(line_layout, char.get("context", {}).get("layout", {}))
                size_context = char.get("context", {}).get("size", {})
                scale = float(size_context.get("relative_scale", 1.0)) if isinstance(size_context, dict) else 1.0
                if scale <= 0:
                    raise ValueError("character relative_scale must be positive")
                if writing_mode == "vertical":
                    if char_direction == "top-to-bottom":
                        center_x, center_y = line_center, top + char_pitch * (char_index + 0.5)
                    elif char_direction == "bottom-to-top":
                        center_x, center_y = line_center, bottom - char_pitch * (char_index + 0.5)
                    else:
                        raise ValueError(f"unsupported vertical character_direction: {char_direction!r}")
                else:
                    if char_direction == "left-to-right":
                        center_x, center_y = left + char_pitch * (char_index + 0.5), line_center
                    elif char_direction == "right-to-left":
                        center_x, center_y = right - char_pitch * (char_index + 0.5), line_center
                    else:
                        raise ValueError(f"unsupported horizontal character_direction: {char_direction!r}")
                nominal = min(line_pitch, char_pitch) * 0.84
                cell = nominal * scale
                offset = char_layout.get("offset", {})
                if isinstance(offset, dict):
                    center_x += float(offset.get("x", 0.0)) * content_w
                    center_y += float(offset.get("y", 0.0)) * content_h
                overflow = cell > min(line_pitch, char_pitch) or cell < min_cell
                if overflow:
                    warnings.append({"code": "character_cell_overflow" if cell > min(line_pitch, char_pitch) else "character_cell_below_minimum",
                        "character_ref": char.get("source_node_ref"), "cell_size_px": round(cell, 4),
                        "available_pitch_px": round(min(line_pitch, char_pitch), 4)})
                frame = {"coordinate_system": "output-pixel-top-left", "origin": "layer3_derived",
                    "bounds": [center_x - cell / 2, center_y - cell / 2, cell, cell],
                    "center": [center_x, center_y], "size_px": cell, "relative_scale": scale,
                    "overflow": overflow, "guide_grid": _grid_spec(char_layout)}
                char["layout_frame"] = frame
                char_frames.append(frame)
            line_frame = {"coordinate_system": "output-pixel-top-left", "origin": "layer3_derived",
                "axis": "x" if writing_mode == "vertical" else "y",
                "center": [line_center, (top + bottom) / 2] if writing_mode == "vertical" else [(left + right) / 2, line_center],
                "character_count": char_count, "characters": char_frames}
            line["layout_frame"] = line_frame
            line_frames.append(line_frame)
        page_frame = {"coordinate_system": "output-pixel-top-left", "origin": "layer3_derived",
            "bounds": [left, top, content_w, content_h], "writing_mode": writing_mode,
            "line_order": line_order, "character_direction": char_direction,
            "lines": line_frames}
        page["layout_frame"] = page_frame
        page_frames.append(page_frame)
    work["output_page"] = {"width_px": width, "height_px": height, **page_meta}
    work["layout_warnings"] = warnings
    work["layout_frames"] = page_frames
    return work
