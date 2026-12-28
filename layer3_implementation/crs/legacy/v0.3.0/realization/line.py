"""Line hierarchy module."""
from .character import realize_character
from .context import merge_scope_context
def realize_line(line,context,parent_context=None):
    node=context.source_node(line.get("source_node_ref"))
    local=merge_scope_context(parent_context,node,line.get("flow_context"))
    return {"source_node_ref":line.get("source_node_ref"),"context":local,
      "characters":[realize_character(c,context,local) for c in line.get("characters",[])]}
