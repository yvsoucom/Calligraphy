"""Page hierarchy module."""
from .line import realize_line
from .context import merge_scope_context
def realize_page(page,context,parent_context=None):
    node=context.source_node(page.get("source_node_ref"))
    local=merge_scope_context(parent_context,node,page.get("composition_context"))
    return {"source_node_ref":page.get("source_node_ref"),"context":local,
      "lines":[realize_line(line,context,local) for line in page.get("lines",[])]}
