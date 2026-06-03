 
# -----------------------------
# Example template
# -----------------------------

# -----------------------------
# Global metadata (SCORE_METADATA)
# -----------------------------
SCORE_METADATA = {
    "name": "raw_shu_dao_score2", 
    "description": "A raw score for practicing the art of Shu Dao calligraphy .",
    "paragraph":["能與諸賢齊品目", "不將世故係情懷"],

    "descriptive": {
        "Beginning": {
            "title": "Shu Dao Score",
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
    "能": {
        "strokes": [
            {"type":"dian","start":[3,1],"end":[3,1]},
            {"type":"heng-zhe-gou","segments":[
                {"subtype":"heng","start":[2,2],"end":[6,2]},
                {"subtype":"zhe","start":[6,2],"end":[6,5]},
                {"subtype":"gou","start":[6,5],"end":[5,6]}
            ]},
            {"type":"heng-pie","segments":[
                {"subtype":"heng","start":[2,3],"end":[5,3]},
                {"subtype":"pie","start":[5,3],"end":[4,5]}
            ]},
            {"type":"pie","start":[3,6],"end":[5,5]},
            {"type":"na","start":[5,5],"end":[7,7]}
        ],
        "Structure":{
            "comment":"中宫紧收，欹正相生",
            "character_size":1.0,
            "connections":{"end_start":[[6,2]],"middle_end":[[4,5]],"middle_start":[[3,3]]},
            "hint":{"motion":"flowing","pressure":"crescendo","gesture":"press-lift-turn","emphasis":"central"}
        }
    },
    "與": {
        "strokes":[
            {"type":"pie","start":[1,2],"end":[3,4]},
            {"type":"heng","start":[1,1],"end":[7,1]},
            {"type":"shu","start":[4,1],"end":[4,5]},
            {"type":"na","start":[5,1],"end":[7,3]}
        ],
        "Structure":{
            "comment":"手寫時結構開展，左右平衡",
            "character_size":1.0,
            "connections":{},
            "hint":{"motion":"stretching","pressure":"medium","gesture":"press-lift","emphasis":"horizontal"}
        }
    },
    "諸": {
        "strokes":[
            {"type":"dian","start":[2,2],"end":[2,2]},
            {"type":"heng","start":[2,3],"end":[6,3]},
            {"type":"shu","start":[3,1],"end":[3,5]},
            {"type":"pie","start":[4,5],"end":[5,4]},
            {"type":"heng","start":[5,2],"end":[7,2]},
            {"type":"shu","start":[6,1],"end":[6,4]}
        ],
        "Structure":{
            "comment":"豎橫分明，偏旁協調",
            "character_size":1.0,
            "connections":{},
            "hint":{"motion":"steady","pressure":"medium","gesture":"press-lift-turn","emphasis":"left"}
        }
    },
    "賢": {
        "strokes":[
            {"type":"heng","start":[2,6],"end":[6,6]},
            {"type":"shu","start":[4,3],"end":[4,6]},
            {"type":"pie","start":[3,5],"end":[5,4]},
            {"type":"na","start":[5,4],"end":[6,6]},
            {"type":"heng","start":[2,2],"end":[5,2]}
        ],
        "Structure":{
            "comment":"中宮收緊，點畫清晰",
            "character_size":1.0,
            "connections":{},
            "hint":{"motion":"flowing","pressure":"crescendo","gesture":"lift-turn","emphasis":"central"}
        }
    },
    "齊": {
        "strokes":[
            {"type":"heng","start":[2,5],"end":[6,5]},
            {"type":"shu","start":[4,2],"end":[4,5]},
            {"type":"pie","start":[3,5],"end":[5,4]},
            {"type":"na","start":[5,4],"end":[6,7]},
            {"type":"heng","start":[2,3],"end":[6,3]}
        ],
        "Structure":{
            "comment":"筆勢齊整，橫豎分明",
            "character_size":1.0,
            "connections":{},
            "hint":{"motion":"balanced","pressure":"medium","gesture":"press-lift","emphasis":"horizontal"}
        }
    },
 
    "品": {
        "strokes": [
             
            {"type":"shu","start":[2,4],"end":[3,4]},
           {
                "type": "heng-shu",
                "segments": [
                    { "subtype": "heng", "start": [2, 4], "end": [2, 6] },
                    { "subtype": "shu",  "start": [2, 6], "end": [4, 6] }
                ]
            },
            {"type":"heng","start":[4,4],"end":[4,6]},


           {"type":"shu","start":[5,2],"end":[7,2]},
           {
                "type": "heng-shu",
                "segments": [
                    { "subtype": "heng", "start": [5, 2], "end": [5, 4] },
                    { "subtype": "shu",  "start": [5, 4], "end": [7, 4] }
                ]
            },
            {"type":"heng","start":[7,2],"end":[7,4]},



            {"type":"shu","start":[5,5],"end":[7,5]},
          {
                "type": "heng-shu",
                "segments": [
                    { "subtype": "heng", "start": [5, 5], "end": [5, 7] },
                    { "subtype": "shu",  "start": [5, 7], "end": [7, 7] }
                ]
            },
            {"type":"heng","start":[7,5],"end":[7,7]},
        ],
        "Structure":{
            "comment":"三口疊置，上下均衡",
            "character_size":1.0,
            "connections":{},
            "hint":{"motion":"stacked","pressure":"even","gesture":"press","emphasis":"vertical"}
        }
    },
    "目": {
        "strokes": [
            {"type":"shu","start":[2,4],"end":[6,4]},
            {
                "type": "heng-shu",
                "segments": [
                    { "subtype": "heng", "start": [2, 4], "end": [2, 6] },
                    { "subtype": "shu",  "start": [2, 6], "end": [6, 6] }
                ]
            },
            
            {"type":"heng","start":[4,4],"end":[4,6]},
            {"type":"heng","start":[5,4],"end":[5,6]},
             {"type":"heng","start":[6,4],"end":[6,6]}
        ],
        "Structure":{
            "comment":"中宮收緊，橫線清晰",
            "character_size":1.0,
            "connections":{},
            "hint":{"motion":"linear","pressure":"medium","gesture":"press-lift","emphasis":"horizontal"}
        }
    },
    "不": {
        "strokes": [
            {"type":"heng","start":[2,3],"end":[2,7]},
            {"type":"pie","start":[2,5],"end":[4,3]},
            {"type":"shu","start":[2,5],"end":[7,5]},
            {"type":"na","start":[3,5],"end":[5,7]}
        ],
        "Structure":{
            "comment":"撇捺分明，簡潔有力",
            "character_size":1.0,
            "connections":{},
            "hint":{"motion":"sharp","pressure":"strong","gesture":"press-lift","emphasis":"central"}
        }
    },
    "將": {
        "strokes": [
            {"type":"shu","start":[1,1],"end":[3,1]},
            {"type":"heng","start":[3,1],"end":[3,3]},
            {"type":"heng","start":[5,1],"end":[5,3]},
            {"type":"pie","start":[5,1],"end":[6,1]},
            {"type":"shu","start":[1,3],"end":[7,3]},
            {"type":"pie","start":[1,7],"end":[2,5]},
            {"type":"heng","start":[1,6],"end":[1,8]},
            {"type":"pie","start":[1,8],"end":[3,5]},
            {"type":"na","start":[3,5],"end":[3,5]},
            {"type":"na","start":[4,5],"end":[4,5]},
            {"type":"heng","start":[6,5],"end":[6,8]},
            {"type":"shu","start":[5,6],"end":[8,6]},
            {"type":"dian","start":[6,5],"end":[6,5]}
        ],
        "Structure":{
            "comment":"左右結構平衡，撇捺有力",
            "character_size":1.0,
            "connections":{},
            "hint":{"motion":"balanced","pressure":"medium","gesture":"press-lift-turn","emphasis":"central"}
        }
    },
    "世": {
        "strokes": [
            {"type":"heng","start":[2,3],"end":[6,3]},
            {"type":"shu","start":[4,2],"end":[4,6]},
            {"type":"heng","start":[2,4],"end":[6,4]},
            {"type":"shu","start":[5,2],"end":[5,5]}
        ],
        "Structure":{
            "comment":"橫豎分明，結構穩定",
            "character_size":1.0,
            "connections":{},
            "hint":{"motion":"steady","pressure":"medium","gesture":"press","emphasis":"central"}
        }
    },
    "故": {
        "strokes": [
            {"type":"pie","start":[2,2],"end":[3,4]},
            {"type":"heng","start":[3,2],"end":[6,2]},
            {"type":"shu","start":[5,2],"end":[5,5]},
            {"type":"na","start":[4,5],"end":[6,7]}
        ],
        "Structure":{
            "comment":"偏旁清晰，結構緊湊",
            "character_size":1.0,
            "connections":{},
            "hint":{"motion":"compact","pressure":"medium","gesture":"press-lift-turn","emphasis":"central"}
        }
    },
    "係": {
        "strokes": [
            {"type":"shu","start":[2,2],"end":[2,6]},
            {"type":"pie","start":[2,6],"end":[4,5]},
            {"type":"heng","start":[3,3],"end":[6,3]},
            {"type":"shu","start":[5,2],"end":[5,5]}
        ],
        "Structure":{
            "comment":"人旁與系字結構協調",
            "character_size":1.0,
            "connections":{},
            "hint":{"motion":"steady","pressure":"medium","gesture":"press-lift","emphasis":"left"}
        }
    },
    "情": {
        "strokes": [
            {"type":"shu","start":[2,2],"end":[2,6]},
            {"type":"pie","start":[2,6],"end":[4,5]},
            {"type":"heng","start":[3,3],"end":[6,3]},
            {"type":"shu","start":[5,2],"end":[5,5]},
            {"type":"pie","start":[4,5],"end":[6,4]}
        ],
        "Structure":{
            "comment":"心旁柔和，橫豎分明",
            "character_size":1.0,
            "connections":{},
            "hint":{"motion":"flowing","pressure":"crescendo","gesture":"press-lift-turn","emphasis":"left"}
        }
    },
    "懷": {
        "strokes": [
            {"type":"shu","start":[2,2],"end":[2,6]},
            {"type":"pie","start":[2,6],"end":[4,5]},
            {"type":"heng","start":[3,3],"end":[6,3]},
            {"type":"shu","start":[5,2],"end":[5,5]},
            {"type":"heng","start":[4,4],"end":[6,4]},
            {"type":"na","start":[6,4],"end":[7,6]}
        ],
        "Structure":{
            "comment":"心旁收緊，右側舒展",
            "character_size":1.0,
            "connections":{},
            "hint":{"motion":"flowing","pressure":"crescendo","gesture":"press-lift-turn","emphasis":"right"}
        }
    }
}