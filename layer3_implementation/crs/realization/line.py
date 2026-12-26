"""Line hierarchy module."""
from .character import realize_character
def realize_line(line,context,parent_context=None):
    local=dict(parent_context or {}); local.update(line.get("flow_context",{}))
    return {"source_node_ref":line.get("source_node_ref"),"context":local,
      "characters":[realize_character(c,context,local) for c in line.get("characters",[])]}
