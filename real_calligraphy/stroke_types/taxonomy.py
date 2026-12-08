"""Stroke identities separated from style-specific calligraphic realizations.

The catalog is an engineering vocabulary, not a universal historical canon.
Style realizations remain hypotheses until linked to reviewed reference evidence.
"""
from __future__ import annotations

STYLES = ("kaishu", "xingshu", "caoshu", "lishu", "zhuanshu")

# id: (Chinese display name, family, aliases)
_ROWS = (
    ("dian", "点", "basic", ("点", "dian", "dot")),
    ("heng", "横", "basic", ("横", "橫", "heng", "horizontal")),
    ("shu", "竖", "basic", ("竖", "豎", "shu", "vertical")),
    ("pie", "撇", "basic", ("撇", "pie", "left_falling")),
    ("na", "捺", "basic", ("捺", "na", "right_falling")),
    ("ti", "提", "basic", ("提", "ti", "rising")),
    ("zhe", "折", "turning", ("折", "zhe", "turn")),
    ("gou", "钩", "ending", ("钩", "鉤", "gou", "hook")),
    ("heng_shu", "横竖", "compound", ("横竖", "hengshu")),
    ("heng_zhe", "横折", "compound", ("横折", "hengzhe")),
    ("shu_zhe", "竖折", "compound", ("竖折", "shuzhe")),
    ("heng_gou", "横钩", "compound", ("横钩", "henggou")),
    ("shu_gou", "竖钩", "compound", ("竖钩", "shugou")),
    ("heng_zhe_gou", "横折钩", "compound", ("横折钩", "hengzhegou")),
    ("heng_zhe_ti", "横折提", "compound", ("横折提", "hengzheti")),
    ("heng_pie", "横撇", "compound", ("横撇", "hengpie")),
    ("pie_dian", "撇点", "compound", ("撇点", "piedian")),
    ("pie_zhe", "撇折", "compound", ("撇折", "piezhe")),
    ("shu_wan_gou", "竖弯钩", "compound", ("竖弯钩", "shuwangou")),
    ("xie_gou", "斜钩", "compound", ("斜钩", "xiegou")),
    ("wo_gou", "卧钩", "compound", ("卧钩", "wogou")),
)

STROKES = {
    row[0]: {"id": row[0], "name_zh": row[1], "family": row[2], "aliases": row[3]}
    for row in _ROWS
}
_ALIAS = {alias: key for key, _, _, aliases in _ROWS for alias in aliases}
_ALIAS.update({key: key for key, *_ in _ROWS})

STYLE_REALIZATION_DIMENSIONS = {
    "kaishu": ("entry", "body", "turn", "exit", "lift", "separation", "pressure"),
    "xingshu": ("entry", "body", "turn", "exit", "connection", "lift", "abbreviation"),
    "caoshu": ("trajectory", "continuity", "abbreviation", "stroke_merging", "legibility"),
    "lishu": ("entry", "body", "horizontal_wave", "terminal_flare", "proportion"),
    "zhuanshu": ("curvature", "turning_radius", "line_uniformity", "continuity", "proportion"),
}

def normalize_stroke_type(value: str) -> str:
    """Resolve a known Chinese/English alias to its stable CWSR identity."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("stroke type must be a non-empty string")
    key = value.strip().lower().replace("-", "_").replace(" ", "_")
    resolved = _ALIAS.get(key) or _ALIAS.get(value.strip())
    if resolved is None:
        raise KeyError(f"Unknown stroke type: {value}")
    return resolved

def get_stroke(value: str) -> dict:
    """Return a copy of a stroke definition, avoiding mutation of the catalog."""
    import copy
    return copy.deepcopy(STROKES[normalize_stroke_type(value)])

def validate_stroke_record(record: dict, *, require_geometry: bool = False) -> list[str]:
    errors = []
    if not isinstance(record, dict):
        return ["stroke record must be an object"]
    try:
        normalize_stroke_type(record.get("stroke_type", record.get("type", "")))
    except (ValueError, KeyError) as exc:
        errors.append(str(exc))
    style = record.get("style")
    if style is not None and style not in STYLES:
        errors.append(f"unsupported style: {style}")
    if require_geometry and not record.get("segments") and ("start" not in record or "end" not in record):
        errors.append("geometry requires start/end or non-empty segments")
    return errors

def style_realization_template(style: str, stroke_type: str) -> dict:
    """Return an explicitly unresolved, evidence-aware realization record."""
    if style not in STYLES:
        raise KeyError(f"Unknown script style: {style}")
    stroke = get_stroke(stroke_type)
    from ..knowledge import get_script_knowledge

    knowledge = get_script_knowledge(style)
    return {
        "stroke_id": stroke["id"], "style": style,
        "dimensions_to_annotate": list(STYLE_REALIZATION_DIMENSIONS[style]),
        "geometry": None,
        "geometry_policy": "optional_reference_derived_no_grid_required",
        "execution": None,
        "evidence_refs": [],
        "background_knowledge_refs": list(knowledge["source_refs"]),
        "historical_models": [item["name"] for item in knowledge.get("tradition_variants", [])],
        "knowledge_status": knowledge["validation_status"],
        "style_brushwork_emphasis": list(knowledge["brushwork_emphasis"]),
        "confidence": None,
        "validation_status": "requires_exemplar_specific_review",
    }
