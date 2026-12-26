"""Resolve layout inheritance without mutating the Layer-2 score."""
from __future__ import annotations
from copy import deepcopy

_PRECEDENCE = {"explicit": 3, "inherited": 2, "composer_default": 1, "layer3_resolved": 0}

def resolve_layout(score: dict) -> dict:
    work = score.get("work", {}) if isinstance(score, dict) else {}
    resolved = {"work_id": work.get("work_id"), "layout": deepcopy(work.get("layout", {})), "pages": []}
    def merge(parent, own):
        result = deepcopy(parent) if isinstance(parent, dict) else {}
        if not isinstance(own, dict):
            return result
        for key, value in own.items():
            if key == "origin":
                continue
            result[key] = deepcopy(value)
        result["origin"] = own.get("origin", "inherited" if result else "unspecified")
        return result
    for page in work.get("pages", []):
        page_out = {"page_id": page.get("page_id"), "layout": merge(resolved["layout"], page.get("layout")), "lines": []}
        for line in page.get("lines", []):
            line_out = {"line_id": line.get("line_id"), "layout": merge(page_out["layout"], line.get("layout")), "characters": []}
            for char in line.get("characters", []):
                line_out["characters"].append({
                    "character_id": char.get("character_id"),
                    "layout": merge(line_out["layout"], char.get("layout")),
                    "size": deepcopy(char.get("size", {})),
                })
            page_out["lines"].append(line_out)
        resolved["pages"].append(page_out)
    return resolved
