"""Character hierarchy module."""
from .stroke import realize_stroke
from .context import merge_scope_context
def realize_character(character,context,parent_context=None):
    node=context.source_node(character.get("source_node_ref"))
    local=merge_scope_context(parent_context,node,character.get("composition_context"))
    strokes=[realize_stroke(s,context,local) for s in character.get("strokes",[])]
    done=sum(s["status"]=="simulated_from_source_geometry" for s in strokes)
    return {"source_node_ref":character.get("source_node_ref"),"glyph":character.get("glyph","�"),
      "context":local,"strokes":strokes,"status":"simulated" if done==len(strokes) and strokes else "partial" if done else "unresolved"}
