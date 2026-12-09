"""Character-level semantic analysis using reviewed character knowledge records.

The analyzer retrieves an authored, evidence-linked stroke sequence for a
character and converts it into CWSR semantic notation. It does not ask users
to enter strokes, coordinates, grids, or trajectories. Unsupported characters
fail explicitly instead of being guessed from Unicode decomposition alone.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

from real_calligraphy.semantic import make_semantic_document

CHARACTER_KNOWLEDGE: dict[str, dict[str, Any]] = {

    "門": {
        "unicode": "U+9580",
        "style": "lishu",
        "stroke_count": 8,
        "structure_type": "single_block_enclosure",
        "structure_note": (
            "A paired-door enclosure derived from the traditional semantic form "
            "of two facing door leaves. The left half is written before the right "
            "half. This is a semantic topology model, not a traced contour."
        ),
        "components": [
            {
                "label": "門",
                "description": "paired door leaves treated as one enclosing character structure",
                "layout_pattern": "double_door_enclosure",
            }
        ],
        "stroke_sequence": [
            ("竖", "left_leaf_outer_vertical", "left_leaf_vertical", "門"),
            ("横折", "left_leaf_upper_turn", "left_leaf_top_fold", "門"),
            ("横", "left_leaf_inner_upper", "left_leaf_upper_bar", "門"),
            ("横", "left_leaf_inner_lower_primary_wave", "left_leaf_lower_bar", "門"),
            ("竖", "right_leaf_inner_vertical", "right_leaf_inner_vertical", "門"),
            ("横", "right_leaf_upper_horizontal", "right_leaf_top_bar", "門"),
            ("横", "right_leaf_inner_horizontal", "right_leaf_inner_bar", "門"),
            ("横折钩", "right_leaf_outer_hooked_boundary", "right_leaf_outer_hook", "門"),
        ],
        "brushwork": [
            {"entry": "reverse_tip_entry", "travel": "center_brush", "finish": "controlled_return", "emphasis": "vertical_structure"},
            {"entry": "reverse_tip_entry", "travel": "center_brush", "finish": "pause_then_turn", "emphasis": "angular_fold"},
            {"entry": "reverse_tip_entry", "travel": "center_brush", "finish": "restrained_return", "emphasis": "flat_horizontal"},
            {"entry": "reverse_tip_entry", "travel": "center_brush", "finish": "slight_press_then_lift", "emphasis": "single_primary_wave_horizontal"},
            {"entry": "reverse_tip_entry", "travel": "center_brush", "finish": "controlled_return", "emphasis": "vertical_structure"},
            {"entry": "reverse_tip_entry", "travel": "center_brush", "finish": "restrained_return", "emphasis": "flat_horizontal"},
            {"entry": "reverse_tip_entry", "travel": "center_brush", "finish": "restrained_return", "emphasis": "flat_horizontal"},
            {"entry": "reverse_tip_entry", "travel": "center_brush", "finish": "pause_turn_and_hook", "emphasis": "outer_boundary"},
        ],
        "sources": [
            {
                "title": "Ministry of Education, Dictionary of Chinese Character Variants — 門",
                "url": "https://dict.variants.moe.edu.tw/dictView.jsp?educode=A04370",
                "supports": ["U+9580", "eight_strokes", "paired_door_semantics", "left_half_then_right_half", "final_horizontal_fold_hook"],
                "scope": "canonical character form and stroke-order convention; not He Shaoji-specific historical stroke evidence",
            },
            {
                "title": "National Palace Museum — Ink Rubbings of Kong Zhou's Stele and Inscription on the Back Side, Yin Side",
                "url": "https://digitalarchive.npm.gov.tw/Collection/Detail/34658?dep=P",
                "supports": ["transcription_of_門生", "identification_of_character_in_inscription"],
                "scope": "textual identification only; does not establish He Shaoji's stroke order",
            },
            {
                "title": "Chinese national digital textbook — Basic characteristics of clerical-script strokes",
                "url": "https://r3-ndr.ykt.cbern.com.cn/edu_product/esp/assets_document/a4a312f4-1689-4e56-ab95-660905db81ec.pkg/pdf.pdf",
                "supports": ["reverse_tip_entry", "center_brush", "flat_horizontal", "wave_horizontal", "vertical", "fold", "turn", "hook"],
                "scope": "general Lishu writing conventions, not a He Shaoji-specific prescription",
            },
            {
                "title": "Chinese calligraphy textbook — Clerical-script structure and brushwork",
                "url": "https://mooc1.chaoxing.com/mooc-ans/ztnodedetailcontroller/visitnodetail?_fromV2_=&_from_=&courseId=200024533&knowledgeId=103217643&nohead=1&rtag=",
                "supports": ["horizontal_emphasis", "silkworm_head_and_wild_goose_tail", "one_primary_wave_per_character"],
                "scope": "general Lishu principles; selected primary wave assignment is an implementation hypothesis",
            },
        ],
        "evidence_status": "canonical_eight_stroke_order_and_general_lishu_brush_conventions_source_documented; He_Shaoji_specific_sequence_and_role_annotations_unverified",
    },

    "龍": {
        "unicode": "U+9F8D",
        "stroke_count": 16,
        "structure_type": "complex_single_block",
        "structure_note": (
            "The character is traditionally treated as a complex single-block "
            "form in some modern writing references; component analyses differ. "
            "Preserve the complete character structure rather than forcing a "
            "simple left-right decomposition."
        ),
        "components": [
            {
                "label": "left_upper_form",
                "description": "upper-left structural region; relational description only",
            },
            {
                "label": "left_lower_form",
                "description": "lower-left structural region; relational description only",
            },
            {
                "label": "right_enclosing_and_internal_form",
                "description": "right-side structural region with enclosing and internal strokes",
            },
        ],
        # Stroke order follows the Taiwan Ministry of Education standard
        # stroke-order entry for 龍 (U+9F8D), cross-checked against a
        # Taiwan-order-reviewed secondary sequence. Stroke names are semantic
        # classes, not manually supplied path geometry.
        "stroke_sequence": [
            ("竖", "upper_structure", "initial_vertical"),
            ("横", "upper_structure", "upper_crossbar"),
            ("点", "left_upper_detail", "left_dot"),
            ("撇", "left_upper_detail", "left_falling"),
            ("横", "middle_structure", "middle_horizontal"),
            ("竖", "middle_structure", "middle_vertical"),
            ("横折", "right_structure", "upper_fold"),
            ("横", "right_structure", "upper_internal_horizontal"),
            ("横", "right_structure", "middle_internal_horizontal"),
            ("横", "right_structure", "lower_internal_horizontal"),
            ("竖折", "right_structure", "double_turn_vertical"),
            ("横", "right_structure", "lower_crossbar"),
            ("竖弯钩", "right_structure", "curved_hook"),
            ("横", "lower_structure", "lower_horizontal_1"),
            ("横", "lower_structure", "lower_horizontal_2"),
            ("横", "lower_structure", "lower_horizontal_3"),
        ],
        "sources": [
            {
                "title": "Ministry of Education, Taiwan: Standard Character Stroke Order Learning Network",
                "url": "https://stroke-order.learningweb.moe.edu.tw/dictView.jsp?ID=40845",
                "supports": ["龍_standard_stroke_order_animation", "standard_character_form"],
            },
            {
                "title": "Ministry of Education, Taiwan: Dictionary of Chinese Character Variants",
                "url": "https://dict.variants.moe.edu.tw/searchS.jsp?ID=16&ID=212&la=0",
                "supports": ["U+9F8D", "16_strokes"],
            },
            {
                "title": "Hanzi Move: 龍 stroke order (Taiwan-order-reviewed reference)",
                "url": "https://hanzi.zzxxccvv.com/en/c/%E9%BE%8D",
                "supports": ["16_stroke_sequence_cross_check"],
            },
            {
                "title": "CJK Component Set V3.1",
                "url": "https://hanzi.unihan.com.cn/downloads/CJKComponentSet080425V312%EF%BC%88CJK%E6%B1%89%E5%AD%97%E6%9E%84%E4%BB%B6%E9%9B%86%EF%BC%89.pdf",
                "supports": ["traditional_character_component_reference"],
            },
        ],
        "evidence_status": "stroke_count_and_order_reference_recorded; component_model_requires_expert_review",
    },
    "明": {
        "unicode": "U+660E",
        "stroke_count": 8,
        "structure_type": "left_right",
        "structure_note": (
            "Two source-backed components in left-to-right order: 日 followed by 月. "
            "Component membership is semantic knowledge; no reference outline is used "
            "to position generated strokes."
        ),
        "components": [
            {"label": "日", "description": "left component; four standard-script strokes", "layout_pattern": "rectangular_enclosure"},
            {"label": "月", "description": "right component; four standard-script strokes", "layout_pattern": "slant_hooked_enclosure"},
        ],
        # Roles describe topological function, not coordinates or traced paths.
        "stroke_sequence": [
            ("竖", "left_boundary", "sun_left_boundary", "日"),
            ("横折", "upper_right_turn", "sun_upper_right_turn", "日"),
            ("横", "inner_horizontal_middle", "sun_inner_horizontal", "日"),
            ("横", "lower_closing_horizontal", "sun_lower_closure", "日"),
            ("撇", "left_falling_boundary", "moon_left_falling", "月"),
            ("横折钩", "upper_right_hook", "moon_upper_right_hook", "月"),
            ("横", "inner_horizontal_upper", "moon_inner_horizontal_upper", "月"),
            ("横", "inner_horizontal_lower", "moon_inner_horizontal_lower", "月"),
        ],
        "sources": [
            {
                "title": "Ministry of Education, Taiwan: Standard Character Stroke Order Learning Network — 明",
                "url": "https://stroke-order.learningweb.moe.edu.tw/dictView.jsp?ID=26126",
                "supports": ["standard_kaishu_stroke_order", "eight_strokes"],
            },
            {
                "title": "Ministry of Education, Taiwan: Revised Mandarin Dictionary — 明",
                "url": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=1483&la=0&powerMode=0",
                "supports": ["日_radical", "four_residual_strokes", "eight_strokes_total"],
            },
            {
                "title": "A Reference Grammar of Chinese, Cambridge University Press",
                "url": "https://assets.cambridge.org/97805217/69396/excerpt/9780521769396_excerpt.pdf",
                "supports": ["明_composed_of_left_日_then_right_月"],
            },
        ],
        "evidence_status": "standard_kaishu_sequence_and_left_right_component_relation_source_documented; role_annotations_require_calligraphy_expert_review",
    }
}

 
def list_known_characters() -> list[str]:
    """List characters with explicit reviewed knowledge records."""
    return sorted(CHARACTER_KNOWLEDGE)


def analyze_character(
    character: str,
    style: str = "kaishu",
    *,
    tradition: str | None = None,
) -> dict[str, Any]:
    """Analyze a known character and compile it into semantic notation."""
    if not isinstance(character, str) or len(character) != 1:
        raise ValueError("analyze_character currently accepts one Unicode character")
    record = CHARACTER_KNOWLEDGE.get(character)
    if character == "門" and style != "lishu":
        raise ValueError("the current 門 record is Lishu-specific; no other script sequence is registered")
    if style != "kaishu" and not (character == "門" and style == "lishu"):
        raise ValueError(
            f"No exemplar-validated {style} stroke sequence exists for {character!r}; "
            "the standard Kaishu sequence will not be reused for another script."
        )
    if record is None:
        raise KeyError(
            f"No reviewed character knowledge record for {character!r}; "
            "add a sourced character record before attempting reconstruction."
        )

    strokes = []
    for stroke_index, item in enumerate(record["stroke_sequence"]):
        stroke_type, role, label = item[:3]
        stroke = {
            "stroke_type": stroke_type,
            "role": role,
            "semantic_label": label,
            "connection": "disconnected",
        }
        if len(item) > 3:
            stroke["component_id"] = item[3]
        if record.get("brushwork"):
            stroke["brushwork"] = deepcopy(record["brushwork"][stroke_index])
        strokes.append(stroke)
    structure = {
        "structure_type": record["structure_type"],
        "description": record["structure_note"],
        "components": deepcopy(record["components"]),
        "analysis_status": record["evidence_status"],
    }
    document = make_semantic_document(
        character,
        style,
        strokes,
        tradition=tradition,
        structure=structure,
        composition={
            "layout_policy": "infer_internally_from_character_structure_and_exemplar",
            "author_geometry_required": False,
        },
    )
    return {
        "analysis_version": "character-analysis-1.0",
        "character": character,
        "unicode": record["unicode"],
        "stroke_count": record["stroke_count"],
        "style": style,
        "tradition": tradition,
        "semantic_document": document,
        "sources": deepcopy(record["sources"]),
        "evidence_status": record["evidence_status"],
        "sequence_scope": "canonical_lishu_writing_convention_not_he_shaoji_historical_reconstruction" if character == "門" and style == "lishu" else "recorded_character_knowledge",
        "geometry_supplied_by_author": False,
        "rendering_status": "semantic_analysis_ready_for_execution",
    }
