"""Stroke task/source resolution and explicit taxonomy dispatch."""
from .strokes import resolve_stroke_handler
from .physics import simulate_geometry
from .context import merge_scope_context
def realize_stroke(stroke,context,inherited=None):
    ref=stroke.get("source_node_ref"); node=context.source_node(ref); task=context.task_for(ref)
    payload=(task or {}).get("profile_payload",{}); concept=payload.get("stroke_type_concept_id")
    if not concept: concept=next((r.get("concept_id") for r in node.get("taxonomy_concept_refs",[]) if r.get("domain")=="WORK"),None)
    handler=resolve_stroke_handler(concept)
    local=merge_scope_context(inherited,node,None,payload)
    base={"source_node_ref":ref,"sequence_index":stroke.get("sequence_index"),
      "task_id":(task or {}).get("task_id"),"stroke_type_concept_id":concept,
      "task_status":(task or {}).get("status"),"provenance":(task or {}).get("provenance",{}),
      "unresolved_features":(task or {}).get("unresolved_features",[]),"context":local}
    if handler is None: return {**base,"status":"unsupported_stroke_type","samples":[],"geometry_metadata":{},"render_params":{}}
    points,meta=handler(node,context)
    if points is None: return {**base,"status":"unresolved_no_source_geometry","samples":[],"geometry_metadata":meta,"render_params":{}}
    samples,params=simulate_geometry(points,context.profile)
    return {**base,"status":"simulated_from_source_geometry","samples":samples,"geometry_metadata":meta,"render_params":params}
