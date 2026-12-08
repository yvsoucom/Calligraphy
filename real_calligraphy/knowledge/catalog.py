"""Evidence-aware calligraphy knowledge, expressed as qualitative rules.

This catalog encodes documented principles and teaching vocabulary. It does not
claim to reproduce any individual master's hand, and it deliberately avoids
requiring grids, triangulation, fixed coordinates, or measured trajectories.
Computational execution cues are interpretations of the cited knowledge and
must remain distinguishable from source statements.
"""
from __future__ import annotations

import copy

CALLIGRAPHY_SOURCES = {
    "smithsonian_calligraphic_arts": {
        "title": "China's Calligraphic Arts",
        "publisher": "Smithsonian National Museum of Asian Art",
        "url": "https://asia-archive.si.edu/learn/chinas-calligraphic-arts/",
        "supports": ["script_distinctions", "seal_script", "clerical_script",
                     "running_script", "cursive_script", "historical_development"],
        "evidence_type": "museum_educational_reference",
    },
    "met_chinese_calligraphy": {
        "title": "Chinese Calligraphy",
        "publisher": "The Metropolitan Museum of Art",
        "url": "https://www.metmuseum.org/ja/essays/chinese-calligraphy",
        "supports": ["five_scripts", "brush_history", "clerical_flourish",
                     "running_and_cursive_connections", "regular_script_articulation",
                     "calligrapher_specific_style"],
        "evidence_type": "museum_scholarly_essay",
    },
    "asian_art_scripts": {
        "title": "An Introduction to Chinese Calligraphy: Scripts",
        "publisher": "Asian Art Museum Education",
        "url": "https://education.asianart.org/wp-content/uploads/sites/6/2019/09/Chinese_Calligraphy_Scripts.pdf",
        "supports": ["five_scripts", "script_legibility", "running_connections",
                     "cursive_abbreviation"],
        "evidence_type": "museum_educational_reference",
    },
    "pku_brush_to_creation": {
        "title": "中国书法——从笔法到创作",
        "publisher": "Peking University Library; lecture by calligraphy scholar Zhu Tianshu",
        "url": "https://www.lib.pku.edu.cn/2xxzzfw/26xwgg/261xwlb/04cd93dbe62b4897a3366a90fa68d88a.htm",
        "supports": ["brush_method", "structure", "center_of_gravity",
                     "spatial_balance", "composition", "line_rhythm"],
        "evidence_type": "university_hosted_expert_lecture",
    },
    "gpnu_brush_technique": {
        "title": "书法用笔教学材料：提按、中侧、藏露",
        "publisher": "Guangdong Polytechnic Normal University",
        "url": "https://wxycb.gpnu.edu.cn/__local/B/97/AB/1D338FC96F1F8FB9CED7D296A65_AFEC8B6B_5325C9.pdf",
        "supports": ["lifting_and_pressing", "center_and_side_brush",
                     "concealed_and_exposed_tip", "square_and_round_turns"],
        "evidence_type": "university_teaching_material",
    },
    "shutcm_brush_basics": {
        "title": "中国汉字的书写艺术：笔法、字法与章法",
        "publisher": "Shanghai University of Traditional Chinese Medicine",
        "url": "https://hl.shutcm.edu.cn/2023/0325/c7613a165511/page.htm",
        "supports": ["brush_entry_travel_exit", "concealed_and_exposed_tip",
                     "center_brush", "structure", "composition"],
        "evidence_type": "university_educational_demonstration",
    },
}

COMMON_BRUSHWORK = {
    "movement_phases": {
        "description": "A useful conceptual decomposition of brush movement; not every stroke exposes every phase as a visible pause.",
        "phases": [
            {"id": "approach", "name_zh": "凌空取势", "meaning": "Prepare direction, posture, and intended force before contact."},
            {"id": "entry", "name_zh": "起笔", "meaning": "Establish contact and the initial direction/shape; may use 藏锋, 露锋, 顺锋, or 逆锋 according to the model and stroke."},
            {"id": "travel", "name_zh": "行笔", "meaning": "Move the brush while coordinating 中锋/侧锋, 平动/摆动/绞转, and 提按 as appropriate."},
            {"id": "turn", "name_zh": "转折", "meaning": "Change direction through 圆转 or 方折; adjust the brush tip rather than treating every corner as a geometric vertex."},
            {"id": "exit", "name_zh": "收笔", "meaning": "Complete the stroke through 回锋, 顿笔, 提笔出锋, or another context-appropriate finish."},
            {"id": "lift", "name_zh": "提笔离纸", "meaning": "Release contact and preserve the intended terminal energy or connection."},
        ],
        "source_refs": ["shutcm_brush_basics", "gpnu_brush_technique", "pku_brush_to_creation"],
    },
    "brush_control": [
        {"term": "中锋", "meaning": "The brush tip is maintained around the stroke's central path; commonly associated with full, controlled line quality.", "computational_interpretation": "Prefer a balanced, centered contact model; do not equate this with a perfectly symmetric outline.", "source_refs": ["gpnu_brush_technique", "shutcm_brush_basics"]},
        {"term": "侧锋", "meaning": "The tip works toward one side of the stroke, producing directional and edge variation.", "computational_interpretation": "Allow asymmetric contact and edge density when the selected model calls for it.", "source_refs": ["gpnu_brush_technique", "shutcm_brush_basics"]},
        {"term": "藏锋", "meaning": "The tip is contained within the stroke at entry or exit, producing a more restrained beginning or ending.", "computational_interpretation": "Model a contained entry/exit rather than an exposed pointed endpoint.", "source_refs": ["gpnu_brush_technique", "shutcm_brush_basics"]},
        {"term": "露锋", "meaning": "The tip is exposed at entry or exit, often producing a more direct or pointed gesture.", "computational_interpretation": "Permit a visible directional taper when appropriate.", "source_refs": ["gpnu_brush_technique", "shutcm_brush_basics"]},
        {"term": "提按", "meaning": "Lifting and pressing regulate contact, line weight, and expressive emphasis.", "computational_interpretation": "Treat pressure as a context-dependent action, not a fixed three-point profile for an entire script.", "source_refs": ["gpnu_brush_technique", "pku_brush_to_creation"]},
        {"term": "方折与圆转", "meaning": "A directional change may be articulated as an angular fold or a rounded turn.", "computational_interpretation": "Represent turn intent explicitly; do not smooth every corner with the same spline.", "source_refs": ["gpnu_brush_technique", "pku_brush_to_creation"]},
    ],
    "important_caveat": "These are traditional technical concepts with context-dependent use. They are not universal mandatory rules for every stroke, script, period, or calligrapher.",
}

SCRIPT_KNOWLEDGE = {
    "zhuanshu": {
        "name_zh": "篆书",
        "name_en": "Seal script",
        "classification": "formal_script",
        "historical_note": "A broad family with historical forms; small seal script is one important tradition, not the only form of seal writing.",
        "tradition_variants": [
            {"name": "大篆", "notes": "A broad designation covering early seal-related traditions; do not treat it as one uniform hand."},
            {"name": "小篆", "notes": "A major standardized seal-script tradition, often associated with controlled central-brush movement and returning finishes."},
            {"name": "金文", "notes": "Bronze inscriptions can show ring-like line forms and clustered marks; their forms depend on the object and period."},
            {"name": "汉篆", "notes": "Some examples incorporate entry and exit traits associated with clerical brushwork."},
            {"name": "清篆", "notes": "Later practitioners reinterpreted earlier seal forms and could introduce varied pressure and stroke inflection."},
        ],
        "visual_character": ["deliberate", "balanced", "often symmetrical", "relatively even line character"],
        "brushwork_emphasis": ["steady brush travel", "controlled line continuity", "careful rounded turns where appropriate", "consistent structural rhythm"],
        "stroke_behavior": ["avoid assuming abrupt hooks and sharp corners are universal", "line weight may be comparatively even in many small-seal models", "curves and proportions depend on the chosen historical model"],
        "connection_policy": "Do not infer running-style ligatures. Preserve the stroke conventions of the selected seal-script model.",
        "structure_principles": ["balanced distribution", "coherent enclosing forms", "rhythmic repetition without mechanical uniformity"],
        "not_to_assume": ["all seal script has identical geometry", "all lines are mathematically straight", "uniform width means a pressure-free brush"],
        "source_refs": ["smithsonian_calligraphic_arts", "met_chinese_calligraphy"],
        "validation_status": "documented_general_knowledge_requires_model_specific_validation",
    },
    "lishu": {
        "name_zh": "隶书",
        "name_en": "Clerical script",
        "classification": "formal_script",
        "historical_note": "A historical script family with substantial variation across Han clerical writing, steles, and later revival styles.",
        "tradition_variants": [
            {"name": "汉简隶书", "notes": "Bamboo-slip writing can differ from monumental stele models in scale, speed, and line character."},
            {"name": "汉碑隶书", "notes": "Stele traditions include diverse structures and terminal treatments; do not infer one universal clerical hand."},
            {"name": "后世隶书", "notes": "Later revival styles reinterpret historical clerical models and may vary in wave-stroke treatment."},
        ],
        "visual_character": ["horizontal emphasis in many canonical models", "distinctive wave-like or flared endings in characteristic strokes", "strong contrast between horizontal and vertical movement"],
        "brushwork_emphasis": ["deliberate horizontal movement", "controlled changes of pressure and brush spread", "distinctive terminal treatment where the model exhibits it"],
        "stroke_behavior": ["do not add a wave-tail to every horizontal", "model silkworm-head/swallow-tail forms only where supported by the selected exemplar", "retain historical variation between clerical models"],
        "connection_policy": "Keep stroke identity and separation unless the chosen exemplar explicitly supports a connection.",
        "structure_principles": ["horizontal expansion may be prominent", "balance width and vertical compression according to the exemplar", "coordinate the character's internal spacing with its horizontal rhythm"],
        "not_to_assume": ["every clerical horizontal has the same flourish", "all clerical script is wide and flat", "a fixed numeric wave is an authentic rule"],
        "source_refs": ["smithsonian_calligraphic_arts", "met_chinese_calligraphy", "asian_art_scripts"],
        "validation_status": "documented_general_knowledge_requires_model_specific_validation",
    },
    "kaishu": {
        "name_zh": "楷书",
        "name_en": "Regular / standard script",
        "classification": "formal_script",
        "historical_note": "A family of regularized forms with distinct historical and calligrapher-specific models.",
        "tradition_variants": [
            {"name": "晋楷", "notes": "A major lineage associated with the Two Wangs and a particular balance of elegance and articulation."},
            {"name": "魏碑 / 魏楷", "notes": "Northern Wei inscriptional models retain varied earlier features and cannot be collapsed into Tang regular script."},
            {"name": "唐楷", "notes": "Tang models include distinct calligrapher-specific approaches; Yan Zhenqing's broad, weighty manner is one important example, not the universal norm."},
        ],
        "visual_character": ["clearly articulated strokes", "legible structure", "controlled but lively line quality"],
        "brushwork_emphasis": ["clear entry, travel, turns, and exit", "coordinated lifting and pressing", "intentional tip adjustment at turns", "stroke-to-stroke rhythm"],
        "stroke_behavior": ["do not reduce strokes to rigid polygons", "distinguish visible stroke shape from the brush action that produces it", "allow model-specific variation in exposed or concealed starts and finishes"],
        "connection_policy": "Normally preserve the articulation of individual strokes; do not invent ligatures merely because endpoints are close.",
        "structure_principles": ["stable but not static center of gravity", "主笔 and supporting strokes have differentiated roles", "balance density, openness, and mutual response"],
        "not_to_assume": ["every stroke is isolated in the calligrapher's movement", "all regular-script masters use identical stroke recipes", "geometric symmetry is the goal"],
        "source_refs": ["met_chinese_calligraphy", "asian_art_scripts", "pku_brush_to_creation"],
        "validation_status": "documented_general_knowledge_requires_model_specific_validation",
    },
    "xingshu": {
        "name_zh": "行书",
        "name_en": "Running / semi-cursive script",
        "classification": "informal_script",
        "tradition_variants": [
            {"name": "王羲之系行书", "notes": "A major historical lineage, not a universal template for all running script."},
            {"name": "颜行", "notes": "A distinct running-script lineage associated with Yan Zhenqing's reinterpretation."},
            {"name": "魏行", "notes": "Another historically recognized running-script lineage."},
        ],
        "visual_character": ["flowing movement", "selective connections or implied connections", "greater continuity than regular script while retaining substantial legibility"],
        "brushwork_emphasis": ["movement continuity", "transitions between strokes", "controlled acceleration and release", "preserving character recognition"],
        "stroke_behavior": ["connections may be visible, implied, or absent", "some strokes may be simplified or transformed", "connection decisions belong to the notation/model, not proximity heuristics"],
        "connection_policy": "Represent each connection explicitly as visible, implied, or disconnected; never infer it solely from endpoint distance.",
        "structure_principles": ["balance flow with legibility", "allow responsive changes in center of gravity", "coordinate neighboring strokes through momentum and spacing"],
        "not_to_assume": ["all strokes connect", "running script is simply regular script rendered faster", "one universal connection pattern exists"],
        "source_refs": ["met_chinese_calligraphy", "asian_art_scripts", "smithsonian_calligraphic_arts"],
        "validation_status": "documented_general_knowledge_requires_model_specific_validation",
    },
    "caoshu": {
        "name_zh": "草书",
        "name_en": "Cursive script",
        "classification": "informal_script",
        "tradition_variants": [
            {"name": "章草", "notes": "An earlier cursive tradition with its own conventions and stroke segmentation."},
            {"name": "今草", "notes": "A developed cursive tradition with conventional simplification and connected movement."},
            {"name": "狂草", "notes": "A highly expressive tradition; its apparent freedom remains grounded in learned conventions."},
        ],
        "visual_character": ["high continuity and expressive variation", "conventional abbreviation and transformation", "strong individual rhythm"],
        "brushwork_emphasis": ["continuous movement where appropriate", "turning and redirection", "rhythmic changes in speed and pressure", "recognizable conventional forms"],
        "stroke_behavior": ["abbreviations must follow a recognized cursive convention", "several regular-script strokes may transform into a cursive gesture", "character-to-character links are model- and context-dependent"],
        "connection_policy": "Support intra-character and inter-character connections only when the selected cursive tradition or exemplar justifies them.",
        "structure_principles": ["evaluate the whole gesture and character sequence", "preserve rhythm and directional coherence", "legibility is judged relative to cursive conventions, not regular-script stroke separation"],
        "not_to_assume": ["randomly joining strokes creates cursive script", "cursive is merely faster regular script", "abbreviation can be invented without checking established forms"],
        "source_refs": ["met_chinese_calligraphy", "asian_art_scripts", "smithsonian_calligraphic_arts"],
        "validation_status": "documented_general_knowledge_requires_model_specific_validation",
    },
}

STRUCTURE_AND_COMPOSITION = {
    "character_structure": [
        {"term": "重心", "meaning": "The perceived center and stability of a character; it may be deliberately shifted for vitality.", "source_refs": ["pku_brush_to_creation"]},
        {"term": "主次", "meaning": "Principal and supporting strokes or components have differentiated visual roles.", "source_refs": ["pku_brush_to_creation"]},
        {"term": "疏密", "meaning": "Open and dense regions are balanced rather than uniformly spaced.", "source_refs": ["pku_brush_to_creation"]},
        {"term": "呼应", "meaning": "Strokes and components respond to one another through direction, rhythm, and visual relation.", "source_refs": ["pku_brush_to_creation"]},
        {"term": "布白", "meaning": "The spaces between and around strokes are composed as active parts of the character.", "source_refs": ["pku_brush_to_creation"]},
        {"term": "欹正", "meaning": "Tilt and counterbalance contribute to dynamic stability.", "source_refs": ["pku_brush_to_creation"]},
    ],
    "composition": [
        {"term": "行气", "meaning": "The continuity and rhythm linking characters along a line or sequence.", "source_refs": ["pku_brush_to_creation"]},
        {"term": "字距与行距", "meaning": "Spacing is adjusted in relation to character size, rhythm, and the whole work.", "source_refs": ["pku_brush_to_creation"]},
        {"term": "整体章法", "meaning": "The arrangement of lines, spacing, and visual weight across the complete work.", "source_refs": ["pku_brush_to_creation"]},
    ],
    "evaluation_warning": "Do not reduce character structure or composition to fixed grid coordinates. Use relational descriptions and exemplar-relative review.",
}


def list_knowledge_sources() -> dict:
    """Return the source register with publisher, URL, and supported topics."""
    return copy.deepcopy(CALLIGRAPHY_SOURCES)


def get_script_knowledge(style: str) -> dict:
    """Return qualitative knowledge for one of CWSR's five script families."""
    if style not in SCRIPT_KNOWLEDGE:
        raise KeyError(f"Unknown CWSR script: {style}")
    return copy.deepcopy(SCRIPT_KNOWLEDGE[style])


def get_brushwork_knowledge() -> dict:
    """Return shared brush-action vocabulary and its documented caveats."""
    return copy.deepcopy(COMMON_BRUSHWORK)


def build_execution_guidance(style: str, stroke_type: str | None = None) -> dict:
    """Translate script knowledge into qualitative cues, without inventing geometry."""
    script = get_script_knowledge(style)
    phases = copy.deepcopy(COMMON_BRUSHWORK["movement_phases"]["phases"])
    return {
        "style": style,
        "style_name_zh": script["name_zh"],
        "stroke_type": stroke_type,
        "brushwork_emphasis": script["brushwork_emphasis"],
        "stroke_behavior": script["stroke_behavior"],
        "connection_policy": script["connection_policy"],
        "movement_phases": phases,
        "structure_principles": script["structure_principles"],
        "source_refs": sorted(set(script["source_refs"] + COMMON_BRUSHWORK["movement_phases"]["source_refs"])),
        "validation_status": "knowledge_based_guidance_not_exemplar_validated",
        "geometry_generated": False,
    }
