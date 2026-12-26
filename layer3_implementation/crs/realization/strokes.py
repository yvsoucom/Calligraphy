"""Dedicated handler function for each of the 32 Kaishu WORK stroke-type IDs.

The handlers share a source-geometry-only primitive. They do not encode inferred
brush mechanics; the taxonomy's proposed status is not changed by dispatch.
"""
from ..geometry import source_median_points

def _geometry_only(node,context):
    return source_median_points(node,context.cell_size,context.source_canvas_size)

def realize_wo_gou(node,context):
    """Explicit Kaishu taxonomy handler: wo_gou."""
    return _geometry_only(node,context)

def realize_wan_gou(node,context):
    """Explicit Kaishu taxonomy handler: wan_gou."""
    return _geometry_only(node,context)

def realize_na(node,context):
    """Explicit Kaishu taxonomy handler: na."""
    return _geometry_only(node,context)

def realize_ti(node,context):
    """Explicit Kaishu taxonomy handler: ti."""
    return _geometry_only(node,context)

def realize_pie(node,context):
    """Explicit Kaishu taxonomy handler: pie."""
    return _geometry_only(node,context)

def realize_pie_zhe(node,context):
    """Explicit Kaishu taxonomy handler: pie_zhe."""
    return _geometry_only(node,context)

def realize_pie_dian(node,context):
    """Explicit Kaishu taxonomy handler: pie_dian."""
    return _geometry_only(node,context)

def realize_xie_gou(node,context):
    """Explicit Kaishu taxonomy handler: xie_gou."""
    return _geometry_only(node,context)

def realize_heng(node,context):
    """Explicit Kaishu taxonomy handler: heng."""
    return _geometry_only(node,context)

def realize_heng_zhe(node,context):
    """Explicit Kaishu taxonomy handler: heng_zhe."""
    return _geometry_only(node,context)

def realize_heng_zhe_wan(node,context):
    """Explicit Kaishu taxonomy handler: heng_zhe_wan."""
    return _geometry_only(node,context)

def realize_heng_zhe_wan_gou(node,context):
    """Explicit Kaishu taxonomy handler: heng_zhe_wan_gou."""
    return _geometry_only(node,context)

def realize_heng_zhe_zhe(node,context):
    """Explicit Kaishu taxonomy handler: heng_zhe_zhe."""
    return _geometry_only(node,context)

def realize_heng_zhe_zhe_zhe(node,context):
    """Explicit Kaishu taxonomy handler: heng_zhe_zhe_zhe."""
    return _geometry_only(node,context)

def realize_heng_zhe_zhe_zhe_gou(node,context):
    """Explicit Kaishu taxonomy handler: heng_zhe_zhe_zhe_gou."""
    return _geometry_only(node,context)

def realize_heng_zhe_zhe_pie(node,context):
    """Explicit Kaishu taxonomy handler: heng_zhe_zhe_pie."""
    return _geometry_only(node,context)

def realize_heng_zhe_ti(node,context):
    """Explicit Kaishu taxonomy handler: heng_zhe_ti."""
    return _geometry_only(node,context)

def realize_heng_zhe_gou(node,context):
    """Explicit Kaishu taxonomy handler: heng_zhe_gou."""
    return _geometry_only(node,context)

def realize_heng_pie(node,context):
    """Explicit Kaishu taxonomy handler: heng_pie."""
    return _geometry_only(node,context)

def realize_heng_pie_wan_gou(node,context):
    """Explicit Kaishu taxonomy handler: heng_pie_wan_gou."""
    return _geometry_only(node,context)

def realize_heng_xie_gou(node,context):
    """Explicit Kaishu taxonomy handler: heng_xie_gou."""
    return _geometry_only(node,context)

def realize_heng_gou(node,context):
    """Explicit Kaishu taxonomy handler: heng_gou."""
    return _geometry_only(node,context)

def realize_dian(node,context):
    """Explicit Kaishu taxonomy handler: dian."""
    return _geometry_only(node,context)

def realize_shu(node,context):
    """Explicit Kaishu taxonomy handler: shu."""
    return _geometry_only(node,context)

def realize_shu_wan(node,context):
    """Explicit Kaishu taxonomy handler: shu_wan."""
    return _geometry_only(node,context)

def realize_shu_wan_gou(node,context):
    """Explicit Kaishu taxonomy handler: shu_wan_gou."""
    return _geometry_only(node,context)

def realize_shu_zhe(node,context):
    """Explicit Kaishu taxonomy handler: shu_zhe."""
    return _geometry_only(node,context)

def realize_shu_zhe_zhe(node,context):
    """Explicit Kaishu taxonomy handler: shu_zhe_zhe."""
    return _geometry_only(node,context)

def realize_shu_zhe_zhe_gou(node,context):
    """Explicit Kaishu taxonomy handler: shu_zhe_zhe_gou."""
    return _geometry_only(node,context)

def realize_shu_zhe_pie(node,context):
    """Explicit Kaishu taxonomy handler: shu_zhe_pie."""
    return _geometry_only(node,context)

def realize_shu_ti(node,context):
    """Explicit Kaishu taxonomy handler: shu_ti."""
    return _geometry_only(node,context)

def realize_shu_gou(node,context):
    """Explicit Kaishu taxonomy handler: shu_gou."""
    return _geometry_only(node,context)

def realize_family_dot(node,context):
    """Explicit broad-family handler used by current CRS fixtures."""
    return _geometry_only(node,context)

def realize_family_horizontal(node,context):
    """Explicit broad-family handler used by current CRS fixtures."""
    return _geometry_only(node,context)

def realize_family_vertical(node,context):
    """Explicit broad-family handler used by current CRS fixtures."""
    return _geometry_only(node,context)

def realize_family_left_falling(node,context):
    """Explicit broad-family handler used by current CRS fixtures."""
    return _geometry_only(node,context)

def realize_family_right_falling(node,context):
    """Explicit broad-family handler used by current CRS fixtures."""
    return _geometry_only(node,context)

def realize_family_rising(node,context):
    """Explicit broad-family handler used by current CRS fixtures."""
    return _geometry_only(node,context)

def realize_family_turning(node,context):
    """Explicit broad-family handler used by current CRS fixtures."""
    return _geometry_only(node,context)

def realize_family_compound(node,context):
    """Explicit broad-family handler used by current CRS fixtures."""
    return _geometry_only(node,context)

KAISHU_TYPE_IDS=(
    "cwsr.work.stroke.type.kaishu.wo_gou",
    "cwsr.work.stroke.type.kaishu.wan_gou",
    "cwsr.work.stroke.type.kaishu.na",
    "cwsr.work.stroke.type.kaishu.ti",
    "cwsr.work.stroke.type.kaishu.pie",
    "cwsr.work.stroke.type.kaishu.pie_zhe",
    "cwsr.work.stroke.type.kaishu.pie_dian",
    "cwsr.work.stroke.type.kaishu.xie_gou",
    "cwsr.work.stroke.type.kaishu.heng",
    "cwsr.work.stroke.type.kaishu.heng_zhe",
    "cwsr.work.stroke.type.kaishu.heng_zhe_wan",
    "cwsr.work.stroke.type.kaishu.heng_zhe_wan_gou",
    "cwsr.work.stroke.type.kaishu.heng_zhe_zhe",
    "cwsr.work.stroke.type.kaishu.heng_zhe_zhe_zhe",
    "cwsr.work.stroke.type.kaishu.heng_zhe_zhe_zhe_gou",
    "cwsr.work.stroke.type.kaishu.heng_zhe_zhe_pie",
    "cwsr.work.stroke.type.kaishu.heng_zhe_ti",
    "cwsr.work.stroke.type.kaishu.heng_zhe_gou",
    "cwsr.work.stroke.type.kaishu.heng_pie",
    "cwsr.work.stroke.type.kaishu.heng_pie_wan_gou",
    "cwsr.work.stroke.type.kaishu.heng_xie_gou",
    "cwsr.work.stroke.type.kaishu.heng_gou",
    "cwsr.work.stroke.type.kaishu.dian",
    "cwsr.work.stroke.type.kaishu.shu",
    "cwsr.work.stroke.type.kaishu.shu_wan",
    "cwsr.work.stroke.type.kaishu.shu_wan_gou",
    "cwsr.work.stroke.type.kaishu.shu_zhe",
    "cwsr.work.stroke.type.kaishu.shu_zhe_zhe",
    "cwsr.work.stroke.type.kaishu.shu_zhe_zhe_gou",
    "cwsr.work.stroke.type.kaishu.shu_zhe_pie",
    "cwsr.work.stroke.type.kaishu.shu_ti",
    "cwsr.work.stroke.type.kaishu.shu_gou",
)
STROKE_HANDLERS={
    "cwsr.work.stroke.type.kaishu.wo_gou":realize_wo_gou,
    "cwsr.work.stroke.type.kaishu.wan_gou":realize_wan_gou,
    "cwsr.work.stroke.type.kaishu.na":realize_na,
    "cwsr.work.stroke.type.kaishu.ti":realize_ti,
    "cwsr.work.stroke.type.kaishu.pie":realize_pie,
    "cwsr.work.stroke.type.kaishu.pie_zhe":realize_pie_zhe,
    "cwsr.work.stroke.type.kaishu.pie_dian":realize_pie_dian,
    "cwsr.work.stroke.type.kaishu.xie_gou":realize_xie_gou,
    "cwsr.work.stroke.type.kaishu.heng":realize_heng,
    "cwsr.work.stroke.type.kaishu.heng_zhe":realize_heng_zhe,
    "cwsr.work.stroke.type.kaishu.heng_zhe_wan":realize_heng_zhe_wan,
    "cwsr.work.stroke.type.kaishu.heng_zhe_wan_gou":realize_heng_zhe_wan_gou,
    "cwsr.work.stroke.type.kaishu.heng_zhe_zhe":realize_heng_zhe_zhe,
    "cwsr.work.stroke.type.kaishu.heng_zhe_zhe_zhe":realize_heng_zhe_zhe_zhe,
    "cwsr.work.stroke.type.kaishu.heng_zhe_zhe_zhe_gou":realize_heng_zhe_zhe_zhe_gou,
    "cwsr.work.stroke.type.kaishu.heng_zhe_zhe_pie":realize_heng_zhe_zhe_pie,
    "cwsr.work.stroke.type.kaishu.heng_zhe_ti":realize_heng_zhe_ti,
    "cwsr.work.stroke.type.kaishu.heng_zhe_gou":realize_heng_zhe_gou,
    "cwsr.work.stroke.type.kaishu.heng_pie":realize_heng_pie,
    "cwsr.work.stroke.type.kaishu.heng_pie_wan_gou":realize_heng_pie_wan_gou,
    "cwsr.work.stroke.type.kaishu.heng_xie_gou":realize_heng_xie_gou,
    "cwsr.work.stroke.type.kaishu.heng_gou":realize_heng_gou,
    "cwsr.work.stroke.type.kaishu.dian":realize_dian,
    "cwsr.work.stroke.type.kaishu.shu":realize_shu,
    "cwsr.work.stroke.type.kaishu.shu_wan":realize_shu_wan,
    "cwsr.work.stroke.type.kaishu.shu_wan_gou":realize_shu_wan_gou,
    "cwsr.work.stroke.type.kaishu.shu_zhe":realize_shu_zhe,
    "cwsr.work.stroke.type.kaishu.shu_zhe_zhe":realize_shu_zhe_zhe,
    "cwsr.work.stroke.type.kaishu.shu_zhe_zhe_gou":realize_shu_zhe_zhe_gou,
    "cwsr.work.stroke.type.kaishu.shu_zhe_pie":realize_shu_zhe_pie,
    "cwsr.work.stroke.type.kaishu.shu_ti":realize_shu_ti,
    "cwsr.work.stroke.type.kaishu.shu_gou":realize_shu_gou,
    "cwsr.work.stroke.family.dot":realize_family_dot,
    "cwsr.work.stroke.family.horizontal":realize_family_horizontal,
    "cwsr.work.stroke.family.vertical":realize_family_vertical,
    "cwsr.work.stroke.family.left_falling":realize_family_left_falling,
    "cwsr.work.stroke.family.right_falling":realize_family_right_falling,
    "cwsr.work.stroke.family.rising":realize_family_rising,
    "cwsr.work.stroke.family.turning":realize_family_turning,
    "cwsr.work.stroke.family.compound":realize_family_compound,
}
def realize_path_geometry(node,context):
    """Explicit handler for the CRS path_geometry realization capability marker."""
    return _geometry_only(node,context)

STROKE_HANDLERS["cwsr.work.stroke.path_geometry"]=realize_path_geometry

def resolve_stroke_handler(concept_id):
    return STROKE_HANDLERS.get(concept_id)
