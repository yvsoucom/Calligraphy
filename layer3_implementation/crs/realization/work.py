"""Whole-work hierarchy module."""
from .page import realize_page
def realize_work(hierarchy,context):
    node=context.source_node(hierarchy.get("source_node_ref"))
    local=dict(node.get("source_context",{})); local.update(hierarchy.get("layout_context",{}))
    return {"source_node_ref":hierarchy.get("source_node_ref"),"context":local,
      "pages":[realize_page(p,context,local) for p in hierarchy.get("pages",[])]}
