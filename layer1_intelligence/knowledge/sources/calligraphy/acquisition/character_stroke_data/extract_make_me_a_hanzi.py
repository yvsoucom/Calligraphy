# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Extract standard stroke geometry/order for 快雪時晴帖 characters.

Input files are the upstream Make Me a Hanzi JSONL files:
  graphics.txt  (Arphic Public License)
  dictionary.txt (LGPL-3.0-or-later; observe Unihan notices)

This script preserves upstream stroke order and geometry. It does not claim
that the upstream data provides semantic stroke names or Wang Xizhi's order.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

MAIN_TEXT = "羲之頓首快雪時晴佳想安善未果為結力不次王羲之頓首"
CHARACTERS = list(dict.fromkeys(MAIN_TEXT))

def read_jsonl(path: Path):
    with path.open("r", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON") from exc

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--graphics", type=Path, required=True)
    parser.add_argument("--dictionary", type=Path)
    parser.add_argument("--output", type=Path, default=Path(
        "layer1_intelligence/knowledge/sources/calligraphy/acquisition/character_stroke_data/kuai_xue_shi_qing_standard.json"))
    args = parser.parse_args()

    wanted = set(CHARACTERS)
    graphics = {}
    for record in read_jsonl(args.graphics):
        char = record.get("character")
        if char in wanted:
            graphics[char] = record

    dictionary = {}
    if args.dictionary:
        for record in read_jsonl(args.dictionary):
            char = record.get("character")
            if char in wanted:
                dictionary[char] = record

    output = {
        "schema_version": "1.0.0",
        "work": "快雪時晴帖",
        "source_text": MAIN_TEXT,
        "source_project": "Make Me a Hanzi",
        "source_repository": "https://github.com/skishore/makemeahanzi",
        "graphics_license": "Arphic Public License; retain upstream notice",
        "dictionary_license": "LGPL-3.0-or-later with applicable Unihan notices",
        "data_semantics": {
            "stroke_order": "Upstream graphics array order; standard font-derived baseline, not Wang Xizhi witness order.",
            "stroke_type": "Not supplied as semantic labels by graphics.txt; classify separately and mark inferred.",
            "components": "Included only when matching dictionary records are found."
        },
        "characters": {}
    }
    for char in CHARACTERS:
        g = graphics.get(char)
        d = dictionary.get(char)
        output["characters"][char] = {
            "availability": "FOUND" if g else "NOT_FOUND",
            "stroke_count": len(g.get("strokes", [])) if g else None,
            "strokes_in_source_order": [
                {"index": i + 1, "outline_path": path,
                 "median": (g.get("medians") or [])[i] if i < len(g.get("medians") or []) else None,
                 "semantic_type": None,
                 "semantic_type_status": "UNCLASSIFIED"}
                for i, path in enumerate(g.get("strokes", []) if g else [])
            ],
            "decomposition": d.get("decomposition") if d else None,
            "etymology": d.get("etymology") if d else None,
            "source_record_status": "EXTRACTED" if g else "MISSING_FROM_SOURCE"
        }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    found = sum(v["availability"] == "FOUND" for v in output["characters"].values())
    print(f"Extracted {found}/{len(CHARACTERS)} unique characters to {args.output}")

if __name__ == "__main__":
    main()
