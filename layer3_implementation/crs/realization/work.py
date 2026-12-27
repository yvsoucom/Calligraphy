"""Whole-work hierarchy module."""
from .page import realize_page
from .context import merge_scope_context
from .layout import calculate_layout


def realize_work(hierarchy, context, output_page=None):
    node = context.source_node(hierarchy.get("source_node_ref"))
    local = merge_scope_context({}, node, hierarchy.get("layout_context"))
    work = {"source_node_ref": hierarchy.get("source_node_ref"), "context": local,
            "pages": [realize_page(page, context, local) for page in hierarchy.get("pages", [])]}
    return calculate_layout(work, output_page=output_page)
