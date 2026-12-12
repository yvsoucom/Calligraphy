# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Validate the first beginner-Kaishu knowledge and Jingyesi score package."""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
KNOWLEDGE_PATH = ROOT / "layer1_intelligence/notation_system_develop/knowledge/kaishu_beginner_knowledge_v1.json"
SCORE_PATH = ROOT / "layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_v0.1.json"


def validate_package(knowledge=None, score=None):
    """Return validation errors; an empty list means structural checks passed."""
    if knowledge is None:
        knowledge = json.loads(KNOWLEDGE_PATH.read_text(encoding="utf-8"))
    if score is None:
        score = json.loads(SCORE_PATH.read_text(encoding="utf-8"))

    errors = []
    chars = list(score["text"]["display_text_without_punctuation"])
    units = score["hierarchy"]["character"]["units"]
    lines = score["hierarchy"]["line"]["lines"]

    if len(chars) != score["text"]["character_count"]:
        errors.append("Poem character_count does not match the text.")
    if len(units) != len(chars):
        errors.append("There must be one character record per poem character.")
    if "".join(unit["character"] for unit in units) != "".join(chars):
        errors.append("Character records do not preserve the poem's exact sequence.")
    if "".join(line["text"] for line in lines) != "".join(chars):
        errors.append("Verse lines do not preserve the poem's exact sequence.")

    expected_index = 1
    for line in lines:
        line_chars = list(line["text"])
        if len(line_chars) != len(line["character_indices"]):
            errors.append(f"Line {line.get('line_index')} has inconsistent character indices.")
        expected = list(range(expected_index, expected_index + len(line_chars)))
        if line["character_indices"] != expected:
            errors.append(f"Line {line.get('line_index')} has non-contiguous character indices.")
        expected_index += len(line_chars)

    source_ids = [source["id"] for source in knowledge["sources"]]
    if len(source_ids) != len(set(source_ids)):
        errors.append("Knowledge source identifiers must be unique.")
    if any(not source.get("url") for source in knowledge["sources"]):
        errors.append("Every external knowledge source must have a URL.")
    if len(knowledge["stroke_knowledge"]["yong_eight_methods"]) != 8:
        errors.append("The Yong eight-method teaching set must contain eight entries.")
    if not knowledge["stroke_order_knowledge"]["general_rules"]:
        errors.append("General stroke-order guidance is missing.")

    # This first score is intentionally a draft. Do not let unverified stroke
    # sequences silently become accepted or historically asserted data.
    if any(unit.get("stroke_order_status") != "untranscribed" for unit in units):
        errors.append("Unverified character stroke order must remain marked untranscribed.")
    if score["status"] == "RELEASED":
        errors.append("This draft package cannot be marked RELEASED before expert review.")

    return errors


def main():
    errors = validate_package()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)
    print("Kaishu beginner knowledge and Jingyesi score: structural validation passed.")


if __name__ == "__main__":
    main()
