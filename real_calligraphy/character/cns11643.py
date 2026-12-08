"""Import Taiwan CNS11643 government stroke-order tables.

The CNS sequence table encodes five broad stroke classes (1-5), not the full
compound-stroke taxonomy and not brush trajectories. This importer preserves
that limitation in every record.
"""
from __future__ import annotations

import argparse
import json
import re
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any

CNS_SOURCE_URL = "https://data.gov.tw/dataset/5961"
CNS_PROPERTIES_URL = "https://data.cns11643.gov.tw/opendata/Properties.zip"
CNS_MAPPING_URL = "https://data.cns11643.gov.tw/opendata/MapingTables.zip"

CNS_STROKE_CLASSES = {
    "1": ("横", "horizontal"),
    "2": ("竖", "vertical"),
    "3": ("撇", "left_falling"),
    "4": ("点", "dot"),
    "5": ("折", "turning_or_fold"),
}


def _read_zip_text(archive: zipfile.ZipFile, member: str) -> str:
    raw = archive.read(member)
    for encoding in ("utf-8-sig", "utf-8", "cp950", "big5"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise UnicodeError(f"Unable to decode {member!r} from CNS11643 archive")


def _find_member(archive: zipfile.ZipFile, basename: str) -> str:
    matches = [
        name for name in archive.namelist()
        if Path(name).name.casefold() == basename.casefold()
    ]
    if len(matches) != 1:
        raise ValueError(
            f"Expected exactly one {basename!r} in archive; found {len(matches)}"
        )
    return matches[0]


def _parse_two_column_hex_table(text: str, *, value_is_codepoint: bool) -> dict[str, str]:
    result: dict[str, str] = {}
    for line_number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        fields = re.split(r"\s+", line)
        if len(fields) < 2:
            continue
        key, value = fields[0], fields[1]
        if value_is_codepoint:
            if not re.fullmatch(r"[0-9A-Fa-f]{4,6}", value):
                continue
            try:
                scalar = int(value, 16)
                character = chr(scalar)
            except (ValueError, OverflowError):
                continue
            if 0xD800 <= scalar <= 0xDFFF:
                continue
            result[key] = character
        else:
            if re.fullmatch(r"[1-5]+", value):
                result[key] = value
    return result


def import_cns11643_archives(
    properties_zip: str | Path,
    mapping_zip: str | Path,
) -> dict[str, Any]:
    """Build source-linked standard-script records for mapped Unicode characters."""
    with zipfile.ZipFile(properties_zip) as properties, zipfile.ZipFile(mapping_zip) as mappings:
        sequence_member = _find_member(properties, "CNS_strokes_sequence.txt")
        sequence_by_cns = _parse_two_column_hex_table(
            _read_zip_text(properties, sequence_member), value_is_codepoint=False
        )
        mapping_members = [
            name for name in mappings.namelist()
            if Path(name).name.casefold().startswith("cns2unicode_unicode")
        ]
        if not mapping_members:
            raise ValueError("No CNS2UNICODE_Unicode mapping tables found")
        unicode_by_cns: dict[str, str] = {}
        for member in sorted(mapping_members):
            unicode_by_cns.update(
                _parse_two_column_hex_table(
                    _read_zip_text(mappings, member), value_is_codepoint=True
                )
            )

    grouped: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    for cns_code, sequence in sequence_by_cns.items():
        character = unicode_by_cns.get(cns_code)
        if character is not None:
            grouped[character][sequence].add(cns_code)

    records: dict[str, Any] = {}
    for character in sorted(grouped, key=ord):
        sequence_groups = grouped[character]
        variants = []
        for sequence, cns_codes in sorted(sequence_groups.items()):
            variants.append({
                "cns_codes": sorted(cns_codes),
                "digit_sequence": sequence,
            })
        # A Unicode character with conflicting CNS variant sequences is kept
        # visible but is not silently assigned one canonical sequence.
        unambiguous = len(variants) == 1
        record: dict[str, Any] = {
            "unicode": f"U+{ord(character):04X}",
            "character": character,
            "script": "kaishu",
            "tradition": "CNS11643 Taiwan standard character data",
            "source_dataset": "CNS11643 Chinese Standard Exchange Code Full Character Library",
            "source_url": CNS_SOURCE_URL,
            "sequence_source_url": CNS_PROPERTIES_URL,
            "mapping_source_url": CNS_MAPPING_URL,
            "sequence_variants": variants,
            "sequence_ambiguity": not unambiguous,
            "stroke_type_resolution": "coarse_five_class",
            "brush_trajectory_available": False,
            "historical_calligraphy_style_coverage": ["kaishu_standard"],
            "evidence_status": (
                "government_open_data_sequence_unambiguous"
                if unambiguous else "government_open_data_multiple_variant_sequences"
            ),
        }
        if unambiguous:
            digits = variants[0]["digit_sequence"]
            record["stroke_count"] = len(digits)
            record["stroke_sequence"] = [
                {
                    "stroke_type": CNS_STROKE_CLASSES[digit][0],
                    "role": f"stroke_{index + 1}",
                    "semantic_label": CNS_STROKE_CLASSES[digit][1],
                    "cns_stroke_code": digit,
                }
                for index, digit in enumerate(digits)
            ]
        records[character] = record

    return {
        "dataset_version": "cns11643-import-1.0",
        "source_dataset": "CNS11643 Chinese Standard Exchange Code Full Character Library",
        "source_url": CNS_SOURCE_URL,
        "license": "Taiwan Government Open Data License 1.0 (select this data license, not the separate font license)",
        "sequence_encoding": {
            "1": "横",
            "2": "竖",
            "3": "撇",
            "4": "点",
            "5": "折",
        },
        "scope": "Taiwan standard character stroke-order data; not five-style calligraphy coverage",
        "stroke_type_resolution": "coarse_five_class",
        "brush_trajectories_inferred": False,
        "records": records,
        "statistics": {
            "characters_with_sequence_data": len(records),
            "unambiguous_characters": sum(not r["sequence_ambiguity"] for r in records.values()),
            "characters_with_variant_sequence_conflicts": sum(r["sequence_ambiguity"] for r in records.values()),
        },
    }


def load_cns11643_dataset(path: str | Path) -> dict[str, Any]:
    """Load the JSON dataset generated by the CNS11643 importer."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def make_cns11643_knowledge_provider(dataset: dict[str, Any]):
    """Return a provider callback accepted by analyze_character_evidence.

    CNS11643 records are used only for Kaishu/standard-script sequence baselines.
    The five broad stroke classes are deliberately not expanded into compound
    brush forms or reused as sequences for other scripts.
    """
    records = dataset.get("records", {})

    def provider(character: str, style: str) -> dict[str, Any] | None:
        if style != "kaishu":
            return None
        record = records.get(character)
        if not record or record.get("sequence_ambiguity"):
            return None
        sequence = record.get("stroke_sequence", [])
        if not sequence:
            return None
        return {
            "unicode": record["unicode"],
            "stroke_count": record["stroke_count"],
            "stroke_sequence": [
                (item["stroke_type"], item["role"], item["semantic_label"])
                for item in sequence
            ],
            "sources": [
                {
                    "title": "CNS11643 Full Character Library — stroke sequence data",
                    "url": CNS_PROPERTIES_URL,
                    "dataset_url": CNS_SOURCE_URL,
                    "supports": ["Taiwan standard-script five-class stroke sequence"],
                },
                {
                    "title": "CNS11643 Full Character Library — CNS/Unicode mapping tables",
                    "url": CNS_MAPPING_URL,
                    "supports": ["CNS code to Unicode character mapping"],
                },
            ],
            "evidence_status": record["evidence_status"],
            "stroke_type_resolution": "coarse_five_class",
            "tradition": record["tradition"],
        }

    return provider


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--properties-zip", required=True)
    parser.add_argument("--mapping-zip", required=True)
    parser.add_argument("--output", default="artifacts/cns11643_character_knowledge.json")
    args = parser.parse_args()
    dataset = import_cns11643_archives(args.properties_zip, args.mapping_zip)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(dataset, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(dataset["statistics"], ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
