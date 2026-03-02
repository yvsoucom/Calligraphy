 
# -----------------------------
# Example strokes per character
# -----------------------------
example_strokes_characters = {

    "永": {
        "strokes": [
            { "type": "dian", "start": [3, 5], "end": [3, 5] },
            {
                "type": "heng-zhe-gou",
                "segments": [
                    { "subtype": "heng", "start": [4, 4], "end": [4, 5] },
                    { "subtype": "zhe",  "start": [4, 5], "end": [7, 5] },
                    { "subtype": "gou",  "start": [7, 5], "end": [6, 4] }
                ]
            },
            {
                "type": "heng-pie",
                "segments": [
                    { "subtype": "heng", "start": [5, 3], "end": [5, 4] },
                    { "subtype": "pie",  "start": [5, 5], "end": [7, 4] }
                ]
            },
            { "type": "pie", "start": [4, 6], "end": [5, 5] },
            { "type": "na",  "start": [5, 5], "end": [7, 7] }
        ],
        "Structure": {
            "comment": "中宫紧收，欹正相生",
            "character_size": 1.0,
            "connections": {
                "end_start": [[4, 5]],
                "middle_end":[[2,4]],
                "middle_start":[[2,5]]

            }
        }
    },

    "和": {
        "strokes": [
            { "type": "pie",  "start": [2,4], "end": [3, 2] },
            { "type": "heng", "start": [4, 2], "end": [4, 4] },
            { "type": "shu",  "start": [3, 3], "end": [7, 3] },
            { "type": "pie",  "start": [4, 3], "end": [5, 2] },
            { "type": "longdian", "start": [4, 3], "end": [4, 3] },
            { "type": "shu",  "start": [3, 5], "end": [5, 5] },
            {
                "type": "heng-shu",
                "segments": [
                    { "subtype": "heng", "start": [3, 5], "end": [3, 7] },
                    { "subtype": "shu",  "start": [3, 7], "end": [5, 7] }
                ]
            },
            { "type": "heng", "start": [5, 5], "end": [5, 7] }
        ],
        "Structure": {
            "comment": "左右分布，左紧右展",
            "character_size": 1.0,
            "connections": {
                "start_start": [[1, 3],[4,5],[6,7]],
                "end_start": [[7, 8],[6,8]],
                "end_end": [[7, 8]]
            }
        }
    },

    "九": {
        "strokes": [
            { "type": "pie", "start": [3, 5], "end": [7, 4] },
            {
                "type": "heng-zhe-heng-gou",
                "segments": [
                    { "subtype": "heng", "start": [4, 4], "end": [4, 6] },
                    { "subtype": "zhe",  "start": [4, 6], "end": [7, 6] },
                    { "subtype": "heng",  "start": [7, 6], "end": [7, 7] },
                    { "subtype": "gou",  "start": [7, 7], "end": [7, 6] },
                ]
            }
        ],
        "Structure": {
            "comment": "撇短捺势，重心偏左",
            "character_size": 1.0,            
        }
    },

    "年": {
        "strokes": [
            { "type": "pie",  "start": [2, 3], "end": [4, 2] },
            { "type": "heng", "start": [3, 3], "end": [3, 7] },
            { "type": "heng", "start": [4, 3], "end": [4, 6] },
            { "type": "shu",  "start": [4, 3], "end": [5, 3] },
            { "type": "heng", "start": [5, 2], "end": [5, 8] },
            { "type": "shu",  "start": [3, 5], "end": [8, 5] }
        ],
        "Structure": {
            "comment": "横画平稳，中轴贯通",
            "character_size": 1.0,
            "connections": {
                "end_start": [[3, 4], [5, 6]]
            }
        }
    }
} 
