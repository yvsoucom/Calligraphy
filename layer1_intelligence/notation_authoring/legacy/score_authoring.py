# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

"""Author a Wang Xizhi Kuai Xue Shi Qing score in the legacy Shu Dao JSON format.

The raw Shu Dao JSON is used as a schema and authoring-rule reference only.
Its sample characters and example-specific paper/brush/performance values are
not copied as facts. The authored work is 快雪時晴帖.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REFERENCE_JSON = (
    REPO_ROOT / "layer2_notation" / "notation_instance" / "shu_dao_score"
    / "raw_shu_dao_score1" / "shu_dao_score.json"
)
DEFAULT_OUTPUT_DIR = REPO_ROOT / "layer2_notation" / "notation_instance" / "shu_dao_score" / "legacy_authored_scores"
DEFAULT_OUTPUT_STEM = "kuai_xue_shi_qing_24char_shu_dao_score"
CJK_FONT = "STSong-Light"

MAIN_TEXT = "羲之頓首快雪時晴佳想安善未果為結力不次王羲之頓首"
EDITORIAL_GROUPS = [
    {"id": "G1", "text": "羲之頓首", "start_index": 1, "end_index": 4},
    {"id": "G2", "text": "快雪時晴", "start_index": 5, "end_index": 8},
    {"id": "G3", "text": "佳想安善", "start_index": 9, "end_index": 12},
    {"id": "G4", "text": "未果為結", "start_index": 13, "end_index": 16},
    {"id": "G5", "text": "力不次", "start_index": 17, "end_index": 19},
    {"id": "G6", "text": "王羲之頓首", "start_index": 20, "end_index": 24},
]
RECIPIENT_INSCRIPTION = "山陰張侯"


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as stream:
        data = json.load(stream)
    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return data


def validate_reference_schema(reference: dict[str, Any]) -> None:
    """Ensure the supplied Shu Dao JSON still exposes the expected baseline schema."""
    required = {"descriptive", "paragraph", "Art/Whole", "lines"}
    missing = required.difference(reference)
    if missing:
        raise ValueError(f"Shu Dao reference is missing baseline fields: {sorted(missing)}")
    if not isinstance(reference["lines"], list) or not reference["lines"]:
        raise ValueError("Shu Dao reference must contain at least one line record.")
    sample_line = reference["lines"][0]
    if not isinstance(sample_line, dict) or not {"line_number", "Zhangfa", "sequence"}.issubset(sample_line):
        raise ValueError("Shu Dao line record does not match the expected baseline shape.")
    sample_chars = [x for x in sample_line["sequence"] if x.get("type") == "character"]
    if not sample_chars:
        sample_chars = [
            x for line in reference["lines"] for x in line.get("sequence", [])
            if x.get("type") == "character"
        ]
    if not sample_chars:
        raise ValueError("Shu Dao reference contains no character template to inspect.")
    sample = sample_chars[0]
    if not {"type", "character", "Structure", "composition", "hint", "strokes"}.issubset(sample):
        raise ValueError("Shu Dao character record does not match the expected baseline shape.")
    if not isinstance(reference.get("Art/Whole"), dict):
        raise ValueError("'Art/Whole' must be an object in the Shu Dao baseline.")


def _unknown_art_whole() -> dict[str, Any]:
    # Preserve the baseline field hierarchy, but do not copy sample-specific facts.
    unknown = "not_transcribed"
    return {
        "paper": {"type": unknown, "texture": unknown, "absorbency": unknown},
        "layout": {"direction": unknown, "line_direction": unknown},
        "brush": {"type": unknown, "size": unknown},
        "ink": {"type": unknown},
        "rhythm": {"time_basis": unknown, "self_rhythm_time": unknown},
        "performance": {
            "gesture_style": unknown,
            "motion_origin": unknown,
            "force_profile": unknown,
        },
        "pre_performance_expression": {
            "vocalization": {"type": unknown, "intensity": unknown},
            "body_engagement": unknown,
            "breath_state": unknown,
        },
        "performance_effect": {
            "energy_flow": unknown,
            "expressiveness": unknown,
            "momentum": unknown,
        },
        "annotation_status": "not_transcribed_from_source_witness",
    }


def build_score(reference: dict[str, Any], reference_path: Path) -> dict[str, Any]:
    validate_reference_schema(reference)
    characters = list(MAIN_TEXT)
    if len(characters) != 24:
        raise ValueError(f"Expected 24 main-text characters, got {len(characters)}.")

    sequence: list[dict[str, Any]] = []
    char_group = {}
    for group in EDITORIAL_GROUPS:
        for index in range(group["start_index"], group["end_index"] + 1):
            char_group[index] = group["id"]

    for index, character in enumerate(characters, start=1):
        sequence.append({
            "type": "character",
            "character": character,
            "character_index": index,
            "editorial_group": char_group[index],
            "Structure": {
                "comment": "not transcribed from the source witness",
                "annotation_status": "not_transcribed",
                "connections": {},
            },
            "composition": {"type": "not_transcribed"},
            "hint": [],
            "strokes": [],
            "annotation_status": {
                "stroke_sequence": "not_transcribed",
                "stroke_geometry": "not_transcribed",
                "character_structure": "not_transcribed",
                "rhythm": "not_transcribed",
                "performance": "not_transcribed",
            },
        })
        if index < len(characters):
            sequence.append({
                "type": "interval",
                "rhythm": "not_transcribed",
                "gesture": "not_transcribed",
                "meaning": "inter-character interval; visual/rhythmic value not transcribed",
                "annotation_status": "not_transcribed",
            })

    # One storage container only. It is explicitly NOT a claim that the work has one line.
    line_record = {
        "line_number": 1,
        "Zhangfa": {
            "line_direction": "not_transcribed",
            "rhythm_beats": "not_transcribed",
            "gesture": "not_transcribed",
            "annotation_status": "container_only_lineation_unresolved",
        },
        "sequence": sequence,
    }

    return {
        "descriptive": {
            "Beginning": {
                "title": "快雪時晴帖",
                "category": "Xingshu",
                "style": "Traditionally attributed to Wang Xizhi",
            },
            "work_identity": {
                "title_en": "Timely Clearing After Snowfall",
                "author_attribution": "traditionally attributed to Wang Xizhi",
                "witness_note": "The surviving witness is a later copy; this score does not reconstruct Wang Xizhi's original hand.",
                "source_institution": "National Palace Museum, Taipei",
                "source_url": "https://digitalarchive.npm.gov.tw/Collection/Detail/19?dep=P",
            },
        },
        "paragraph": [MAIN_TEXT],
        "Art/Whole": _unknown_art_whole(),
        "lines": [line_record],
        "score_metadata": {
            "score_id": "kuai-xue-shi-qing-24char-shu-dao-format",
            "score_version": "0.1.0",
            "notation_format": "legacy Shu Dao score JSON structure",
            "reference_schema": str(reference_path.relative_to(REPO_ROOT)),
            "reference_role": "schema and authoring-rule reference only",
            "main_text_character_count": 24,
            "separate_recipient_inscription": {
                "text": RECIPIENT_INSCRIPTION,
                "character_count": 4,
                "part_of_main_text": False,
            },
            "editorial_groups": EDITORIAL_GROUPS,
            "source_line_count": 4,
            "source_lineation_status": "four_line_count_reported; exact character-to-line mapping not transcribed",
            "storage_note": "The single lines[] entry is a sequence container required by the baseline JSON shape, not a historical line assignment.",
            "authoring_status": "DRAFT_UNTRANSCRIBED_DETAILS",
            "rules": [
                "Use the Shu Dao raw JSON as the structural reference for descriptive, paragraph, Art/Whole, lines, Zhangfa, sequence, character, interval, Structure, composition, hint, and strokes fields.",
                "Do not copy the Shu Dao example's characters, paper, brush, ink, rhythm, or performance values as facts about 快雪時晴帖.",
                "Editorial phrase groups are not historical line breaks.",
                "Do not invent stroke order, stroke geometry, character structure, page layout, rhythm, pressure, speed, ink behavior, or performance.",
                "Populate stroke and performance fields only after evidence-backed transcription from the source witness.",
            ],
        },
    }


def render_score_pdf(score: dict[str, Any], output_path: Path) -> None:
    """Render the Shu Dao baseline field model without displaying unknowns as facts."""
    pdfmetrics.registerFont(UnicodeCIDFont(CJK_FONT))
    styles = getSampleStyleSheet()
    title = ParagraphStyle("ScoreTitle", parent=styles["Title"], fontName=CJK_FONT, fontSize=18, leading=24, alignment=TA_CENTER)
    heading = ParagraphStyle("ScoreHeading", parent=styles["Heading2"], fontName=CJK_FONT, fontSize=12, leading=17)
    body = ParagraphStyle("ScoreBody", parent=styles["BodyText"], fontName=CJK_FONT, fontSize=9, leading=13)
    small = ParagraphStyle("ScoreSmall", parent=body, fontSize=8, leading=11)
    char_style = ParagraphStyle("ScoreChar", parent=body, fontSize=15, leading=19, alignment=TA_CENTER)

    doc = SimpleDocTemplate(str(output_path), pagesize=A4, rightMargin=15*mm, leftMargin=15*mm, topMargin=15*mm, bottomMargin=15*mm)
    story = [
        Paragraph("快雪時晴帖 — Shu Dao Format Score", title),
        Paragraph("Wang Xizhi (traditional attribution) - Xingshu - 24 main-text characters", body),
        Spacer(1, 3*mm),
        Paragraph("This score follows the field structure of the Shu Dao raw-score JSON. It is a draft notation record, not a reconstruction of the original brush performance.", small),
        Spacer(1, 3*mm),
        Paragraph("Main text", heading),
        Paragraph(escape(score["paragraph"][0]), ParagraphStyle("MainText", parent=body, fontName=CJK_FONT, fontSize=14, leading=21)),
        Paragraph("Editorial phrase groups (not historical line breaks)", heading),
    ]
    group_rows = [[Paragraph(x, small) for x in ["Group", "Text", "Character range"]]]
    for group in score["score_metadata"]["editorial_groups"]:
        group_rows.append([
            Paragraph(group["id"], small),
            Paragraph(escape(group["text"]), char_style),
            Paragraph(f'{group["start_index"]}–{group["end_index"]}', small),
        ])
    group_table = Table(group_rows, colWidths=[25*mm, 75*mm, 45*mm], repeatRows=1)
    group_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#E9E5DC")),
        ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#AAA49A")),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LEFTPADDING", (0,0), (-1,-1), 4), ("RIGHTPADDING", (0,0), (-1,-1), 4),
        ("TOPPADDING", (0,0), (-1,-1), 4), ("BOTTOMPADDING", (0,0), (-1,-1), 4),
    ]))
    story.extend([group_table, Spacer(1, 4*mm), Paragraph("Character-level score sequence", heading)])

    char_rows = [[Paragraph(x, small) for x in ["No.", "Character", "Group", "Strokes", "Structure", "Rhythm", "Performance"]]]
    for item in score["lines"][0]["sequence"]:
        if item["type"] != "character":
            continue
        char_rows.append([
            Paragraph(str(item["character_index"]), small),
            Paragraph(escape(item["character"]), char_style),
            Paragraph(item["editorial_group"], small),
            Paragraph("Not transcribed", small),
            Paragraph("Not transcribed", small),
            Paragraph("Not transcribed", small),
            Paragraph("Not transcribed", small),
        ])
    char_table = Table(char_rows, colWidths=[10*mm, 16*mm, 16*mm, 30*mm, 30*mm, 30*mm, 30*mm], repeatRows=1)
    char_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#E9E5DC")),
        ("GRID", (0,0), (-1,-1), 0.3, colors.HexColor("#AAA49A")),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("ALIGN", (0,0), (2,-1), "CENTER"),
        ("LEFTPADDING", (0,0), (-1,-1), 3), ("RIGHTPADDING", (0,0), (-1,-1), 3),
        ("TOPPADDING", (0,0), (-1,-1), 3), ("BOTTOMPADDING", (0,0), (-1,-1), 3),
    ]))
    story.extend([char_table, Spacer(1, 4*mm), Paragraph("Whole-work / Art-Whole fields", heading)])
    art = score["Art/Whole"]
    art_rows = [[Paragraph("Field", small), Paragraph("Recorded value", small)]]
    for section, fields in art.items():
        if isinstance(fields, dict):
            for key, value in fields.items():
                if isinstance(value, dict):
                    for subkey, subvalue in value.items():
                        art_rows.append([Paragraph(f"{section}.{key}.{subkey}", small), Paragraph(escape(str(subvalue)), small)])
                else:
                    art_rows.append([Paragraph(f"{section}.{key}", small), Paragraph(escape(str(value)), small)])
        else:
            art_rows.append([Paragraph(section, small), Paragraph(escape(str(fields)), small)])
    art_table = Table(art_rows, colWidths=[75*mm, 85*mm], repeatRows=1)
    art_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#E9E5DC")),
        ("GRID", (0,0), (-1,-1), 0.3, colors.HexColor("#AAA49A")),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 4), ("RIGHTPADDING", (0,0), (-1,-1), 4),
        ("TOPPADDING", (0,0), (-1,-1), 3), ("BOTTOMPADDING", (0,0), (-1,-1), 3),
    ]))
    story.extend([
        art_table, Spacer(1, 4*mm),
        Paragraph("Lineation: the source is reported as four lines, but character-to-line mapping has not been transcribed. The one sequence container in this JSON is not a historical line assignment.", small),
        Paragraph("Recipient inscription 山陰張侯 is recorded separately and is not included in the 24-character main text.", small),
    ])
    doc.build(story)


def author_score(reference_json: Path = DEFAULT_REFERENCE_JSON, output_dir: Path = DEFAULT_OUTPUT_DIR,
                 output_stem: str = DEFAULT_OUTPUT_STEM) -> tuple[Path, Path]:
    if not reference_json.is_file():
        raise FileNotFoundError(f"Shu Dao JSON schema reference not found: {reference_json}")
    reference = load_json(reference_json)
    score = build_score(reference, reference_json)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_output = output_dir / f"{output_stem}.json"
    pdf_output = output_dir / f"{output_stem}.pdf"
    with json_output.open("w", encoding="utf-8") as stream:
        json.dump(score, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    render_score_pdf(score, pdf_output)
    return json_output, pdf_output


def main() -> None:
    parser = argparse.ArgumentParser(description="Author 快雪時晴帖 in the Shu Dao baseline score format.")
    parser.add_argument("--reference-json", type=Path, default=DEFAULT_REFERENCE_JSON)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--output-stem", default=DEFAULT_OUTPUT_STEM)
    args = parser.parse_args()
    json_path, pdf_path = author_score(args.reference_json, args.output_dir, args.output_stem)
    print(f"Machine-readable score: {json_path}")
    print(f"Human-readable PDF: {pdf_path}")


if __name__ == "__main__":
    main()
