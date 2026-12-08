"""Evidence-aware, qualitative Chinese calligraphy knowledge for CWSR."""

from .catalog import (
    CALLIGRAPHY_SOURCES,
    COMMON_BRUSHWORK,
    SCRIPT_KNOWLEDGE,
    STRUCTURE_AND_COMPOSITION,
    build_execution_guidance,
    get_brushwork_knowledge,
    get_script_knowledge,
    get_stroke_variants,
    list_knowledge_sources,
)

__all__ = [
    "CALLIGRAPHY_SOURCES",
    "COMMON_BRUSHWORK",
    "SCRIPT_KNOWLEDGE",
    "STRUCTURE_AND_COMPOSITION",
    "build_execution_guidance",
    "get_brushwork_knowledge",
    "get_script_knowledge",
    "get_stroke_variants",
    "list_knowledge_sources",
]
