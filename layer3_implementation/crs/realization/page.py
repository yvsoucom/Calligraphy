"""Page hierarchy module."""
from .line import realize_line
def realize_page(page,context,parent_context=None):
    local=dict(parent_context or {}); local.update(page.get("composition_context",{}))
    return {"source_node_ref":page.get("source_node_ref"),"context":local,
      "lines":[realize_line(line,context,local) for line in page.get("lines",[])]}
