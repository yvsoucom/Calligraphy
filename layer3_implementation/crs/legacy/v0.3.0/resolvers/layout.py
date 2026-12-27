"""Resolve layout inheritance without mutating the Layer-2 score."""
from __future__ import annotations
from copy import deepcopy

_PRECEDENCE = {"explicit": 4, "inherited": 3, "composer_default": 2, "layer3_resolved": 1, "unspecified": 0}

def _merge_layout(parent, own):
    result = deepcopy(parent) if isinstance(parent, dict) else {}
    if not isinstance(own, dict):
        if result:
            result["origin"] = "inherited"
        return result
    parent_origin = result.get("origin", "unspecified")
    own_origin = own.get("origin", "explicit")
    if _PRECEDENCE.get(own_origin, 0) >= _PRECEDENCE.get(parent_origin, 0):
        for key, value in own.items():
            if key != "origin":
                result[key] = deepcopy(value)
        result["origin"] = own_origin
    else:
        result["origin"] = parent_origin
    return result

def resolve_layout(score: dict) -> dict:
    """Resolve each scope with explicit > inherited > Composer-default precedence."""
    work = score.get("work", {}) if isinstance(score, dict) else {}
    resolved = {"work_id": work.get("work_id"), "layout": deepcopy(work.get("layout", {})), "pages": []}
    for page in work.get("pages", []):
        page_layout = _merge_layout(resolved["layout"], page.get("layout"))
        page_out = {"page_id": page.get("page_id"), "layout": page_layout, "lines": []}
        for line in page.get("lines", []):
            line_layout = _merge_layout(page_layout, line.get("layout"))
            line_out = {"line_id": line.get("line_id"), "layout": line_layout, "characters": []}
            for char in line.get("characters", []):
                line_out["characters"].append({
                    "character_id": char.get("character_id"),
                    "layout": _merge_layout(line_layout, char.get("layout")),
                    "size": deepcopy(char.get("size", {})),
                })
            page_out["lines"].append(line_out)
        resolved["pages"].append(page_out)
    return resolved
