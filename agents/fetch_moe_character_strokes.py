"""Fetch official Taiwan MOE stroke-order geometry for one or more characters."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from real_calligraphy.character import (
    classify_moe_stroke_geometry,
    fetch_moe_character_strokes,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("characters", nargs="+", help="Unicode CJK characters")
    parser.add_argument("--output-dir", default="artifacts/moe_stroke_geometry")
    parser.add_argument(
        "--raw-only",
        action="store_true",
        help="do not add provisional geometry-based stroke labels",
    )
    args = parser.parse_args()
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    successes = 0
    for character in args.characters:
        record = fetch_moe_character_strokes(character)
        if record is None:
            print(f"[not found] {character} U+{ord(character):04X}")
            continue
        if not args.raw_only:
            record = classify_moe_stroke_geometry(record)
        target = output_dir / f"{ord(character):04X}.json"
        target.write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        successes += 1
        print(
            f"[ok] {character} U+{ord(character):04X}: "
            f"{record['stroke_count']} ordered strokes; "
            f"types={record['stroke_type_status']} -> {target}"
        )
    print(f"Fetched {successes}/{len(args.characters)} characters")


if __name__ == "__main__":
    main()
