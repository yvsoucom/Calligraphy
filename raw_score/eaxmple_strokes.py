 
# -----------------------------
# Example template
# -----------------------------

# -----------------------------
# Global metadata (SCORE_METADATA)
# -----------------------------
SCORE_METADATA = {
    "name": "raw_shu_dao_score1", 
    "description": "A raw score for practicing the art of Shu Dao calligraphy .",
    "paragraph":["永和", "九年"],

    "descriptive": {
        "Beginning": {
            "title": "Shu Dao Score",
            "category": "Kaishu",
            "style": "Wang Xizhi"
        }
    },
    "Art/Whole": {
        "paper": {
            "type": "silk imitation",
            "texture": "fine fiber",
            "absorbency": "medium-low"
            # Optional: margin can be auto-filled by generator
        },
        "layout": {
            "direction": "top-to-bottom",
            "line_direction": "right-to-left"
            # Optional: line_length, paragraph_gap auto-filled
        },
        "brush": {
            "type": "traditional_chinese_brush",
            "size": 6.0
        },
        "ink": {
            "type": "carbon_ink"
        },
        "rhythm": {
            "time_basis": "continuous",
            "self_rhythm_time": 100
        },
        "performance": {
            "gesture_style": "controlled_fluid",
            "motion_origin": "wrist_elbow",
            "force_profile": "variable_controlled"
        },
        "pre_performance_expression": {
            "vocalization": {
                "type": "chanting_or_exclamation",
                "intensity": "low_to_moderate"
            },
            "body_engagement": "whole_body",
            "breath_state": "deep_regulated"
        },
        "performance_effect": {
            "energy_flow": "coherent",
            "expressiveness": "restrained_intense",
            "momentum": "internally_driven"
        }
    }
}

# -----------------------------
# Example strokes per character
# -----------------------------
example_strokes_characters = {
    
    "永": {
        "composition": {
            "type": "independent"
            },
        "strokes": [
            { "id": 1, "type": "dian", "start": [3, 5], "end": [3, 5] },
            {
               "id": 2,
                "type": "heng-zhe-gou",
                "segments": [
                    { "subtype": "heng", "start": [4, 4], "end": [4, 5] },
                    { "subtype": "zhe",  "start": [4, 5], "end": [7, 5] },
                    { "subtype": "gou",  "start": [7, 5], "end": [6, 4] }
                ]
            },
            {
                "id": 3,
                "type": "heng-pie",
                "segments": [
                    { "subtype": "heng", "start": [5, 3], "end": [5, 4] },
                    { "subtype": "pie",  "start": [5, 5], "end": [7, 4] }
                ]
            },
            { "id": 4, "type": "pie", "start": [4, 6], "end": [5, 5] },
            { "id": 5, "type": "na",  "start": [5, 5], "end": [7, 7] }
        ],
        "Structure": {
            "comment": "中宫紧收，欹正相生",
            "character_size": 1.0,
            "connections": {
                "end_start": [[4, 5]],
                "middle_end":[[2,4]],
                "middle_start":[[2,5]]

            }
         
           
        },
         "hint": {
                "motion": "flowing",
                "pressure": "crescendo",
                "gesture": "press-lift-turn",
                "emphasis": "central"
            }
    },

    "和": {
        
        "composition": {
        "type": "left-right",
        "balance": "left-tight-right-open",
        "components": [
            {
            "name": "禾",
            "stroke_ids": [1,2,3,4,5],
            "region": {
                "x": 0.0,
                "y": 0.0,
                "w": 0.52,
                "h": 1.0
                }
            },
            {
            "name": "口",
            "stroke_ids": [6,7,8],
            "region": {
                "x": 0.52,
                "y": 0.15,
                "w": 0.48,
                "h": 0.7
            }
            }
        ]
        },
        "strokes": [
            { "id": 1,"type": "pie",  "start": [2,4], "end": [3, 2] },
            { "id": 2,"type": "heng", "start": [4, 2], "end": [4, 4] },
            { "id": 3,"type": "shu",  "start": [3, 3], "end": [7, 3] },
            { "id": 4,"type": "pie",  "start": [4, 3], "end": [5, 2] },
            { "id": 5,"type": "longdian", "start": [4, 3], "end": [4, 3] },

            { "id": 6,"type": "shu",  "start": [3, 5], "end": [5, 5] },

            {
                "id": 7,
                "type": "heng-shu",
                "segments": [
                    { "subtype": "heng", "start": [3, 5], "end": [3, 7] },
                    { "subtype": "shu",  "start": [3, 7], "end": [5, 7] }
                ]
            },
            { "id": 8,"type": "heng", "start": [5, 5], "end": [5, 7] }
        ],
        "Structure": {
            "character_size": 1.0,
            "connections": {
                "start_start": [[1, 3],[4,5],[6,7]],
                "end_start": [[7, 8],[6,8]],
                "end_end": [[7, 8]]
            },
     
            
        },
        "hint": {
            "motion": "balanced",
            "pressure": "peak_middle",
            "gesture": "press-lift"
            }
    },

    

    "九": {
        "composition": {
            "type": "independent"
            },
        "strokes": [
            { "id": 1, "type": "pie", "start": [3, 5], "end": [7, 4] },
            {
                "id": 2,
                "type": "heng-zhe-heng-gou",
                "segments": [
                    { "subtype": "heng", "start": [4, 4], "end": [4, 6] },
                    { "subtype": "zhe",  "start": [4, 6], "end": [7, 6] },
                    { "subtype": "heng",  "start": [7, 6], "end": [7, 7] },
                    { "subtype": "gou",  "start": [7, 7], "end": [7, 7] },
                ]
            }
        ],
        "Structure": {
            "comment": "撇短捺势，重心偏左",
            "character_size": 1.0,            
         
            },

        "hint": {
            "motion": "angular",
            "pressure": "even",
            "gesture": "sliding-flick",
            "emphasis": "left-heavy"
        }
    },

    "年": {
        "composition": {
            "type": "independent"
        },
        "strokes": [
            { "id": 1, "type": "pie",  "start": [2, 3], "end": [4, 2] },
            { "id": 2, "type": "heng", "start": [3, 3], "end": [3, 7] },
            { "id": 3, "type": "heng", "start": [4, 3], "end": [4, 6] },
            { "id": 4, "type": "shu",  "start": [4, 3], "end": [5, 3] },
            { "id": 5, "type": "heng", "start": [5, 2], "end": [5, 8] },
            { "id": 6, "type": "shu",  "start": [3, 5], "end": [8, 5] }
        ],
        "Structure": {
            "comment": "横画平稳，中轴贯通",
            "character_size": 1.0,
            "connections": {
                "end_start": [[3, 4], [5, 6]]
            }
        },

        "hint": {
            "motion": "angular",
            "pressure": "even",
            "gesture": "sliding-flick",
            "emphasis": "left-heavy"
        }
    }
} 
