# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

"""Create a provenance-aware authoring package from the Shu Dao raw score.

The raw JSON is preserved as source material, not silently promoted to verified
historical notation. The companion PDF is recorded as a visual reference and
must be reviewed by a human; this script does not infer image details from it.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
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
RAW_DIR = REPO_ROOT / "layer2_notation" / "notation_instance" / "shu_dao_score" / "raw_shu_dao_score1"
DEFAULT_SOURCE_JSON = RAW_DIR / "shu_dao_score.json"
DEFAULT_SOURCE_PDF = RAW_DIR / "shu_dao_score.pdf"
DEFAULT_OUTPUT_DIR = REPO_ROOT / "layer2_notation" / "notation_instance" / "shu_dao_score" / "authored_shu_dao_score1"
DEFAULT_STEM = "shu_dao_score_authored"
CJK_FONT = "STSong-Light"


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return value


def inspect_raw_score(raw: dict[str, Any]) -> dict[str, Any]:
    """Check basic shape and summarize content without certifying its claims."""
    lines = raw.get("lines")
    if not isinstance(lines, list) or not lines:
        raise ValueError("Raw score must contain a non-empty 'lines' array.")
    characters: list[dict[str, Any]] = []
    for line_index, line in enumerate(lines, start=1):
        if not isinstance(line, dict) or not isinstance(line.get("sequence"), list):
            raise ValueError(f"Line {line_index} must contain a sequence array.")
        for item in line["sequence"]:
            if item.get("type") == "character":
                characters.append({
                    "character": item.get("character", ""),
                    "line_number": line.get("line_number", line_index),
                    "stroke_count_recorded": len(item.get("strokes", [])),
                    "structure_recorded": "Structure" in item,
                    "composition_recorded": "composition" in item,
                    "hint_recorded": "hint" in item,
                })
    if not characters:
        raise ValueError("No character records were found in the raw score.")
    return {
        "line_count": len(lines),
        "character_count": len(characters),
        "characters": characters,
    }


def build_authoring_package(raw: dict[str, Any], json_path: Path, pdf_path: Path) -> dict[str, Any]:
    summary = inspect_raw_score(raw)
    raw_bytes = json_path.read_bytes()
    pdf_bytes = pdf_path.read_bytes()
    package = {
        "package_id": "shu-dao-score-authored-reference-package",
        "package_version": "0.1.0",
        "artifact_type": "provenance_aware_calligraphy_score_authoring_package",
        "status": "DRAFT_REQUIRES_VISUAL_AND_DOMAIN_REVIEW",
        "notation_system": {
            "name": "CWSR",
            "version": "0.3.0",
            "taxonomy_version": "0.3.0",
            "symbol_registry_version": "0.2.0",
            "binding_status": "provisional_reference; confirm compatibility before registration",
        },
        "source_references": [
            {
                "role": "machine_readable_raw_score",
                "path": str(json_path.relative_to(REPO_ROOT)),
                "sha256": hashlib.sha256(raw_bytes).hexdigest(),
                "format": "JSON",
                "handling": "Preserved verbatim under source_snapshot; contents are unreviewed source annotations.",
            },
            {
                "role": "visual_reference",
                "path": str(pdf_path.relative_to(REPO_ROOT)),
                "sha256": hashlib.sha256(pdf_bytes).hexdigest(),
                "format": "PDF",
                "handling": "Reference for human visual inspection; not parsed or independently verified by this script.",
            },
        ],
        "source_summary": summary,
        "review_policy": {
            "raw_annotations_status": "UNREVIEWED",
            "stroke_order_and_segmentation": "must be checked against the source PDF/image",
            "character_structure_and_connections": "must be checked against the source PDF/image",
            "line_layout_and_zhangfa": "must be checked against the source PDF/image",
            "rhythm_and_performance": "treat as proposed interpretations unless independently evidenced",
            "historical_attribution_and_material_claims": "require independent provenance; do not infer from this JSON",
            "unknowns": "retain explicit unknown or review-needed values; do not fabricate missing data",
        },
        "source_snapshot": copy.deepcopy(raw),
        "authoring_notes": [
            "This package is a working authoring derivative, not a registered notation instance.",
            "The source JSON is retained as-is so later reviewers can distinguish source claims from reviewed annotations.",
            "The paired PDF is a visual reference; compare every stroke and layout claim against it before acceptance.",
            "Do not treat stylistic labels or artist attribution in the raw file as independently authenticated facts.",
        ],
    }
    return package


def render_review_pdf(package: dict[str, Any], output_path: Path) -> None:
    pdfmetrics.registerFont(UnicodeCIDFont(CJK_FONT))
    styles = getSampleStyleSheet()
    title = ParagraphStyle("ReviewTitle", parent=styles["Title"], fontName=CJK_FONT, fontSize=18, leading=24, alignment=TA_CENTER)
    body = ParagraphStyle("ReviewBody", parent=styles["BodyText"], fontName=CJK_FONT, fontSize=9, leading=14)
    small = ParagraphStyle("ReviewSmall", parent=body, fontSize=8, leading=11)
    char = ParagraphStyle("ReviewChar", parent=body, fontSize=15, leading=20, alignment=TA_CENTER)

    doc = SimpleDocTemplate(str(output_path), pagesize=A4, rightMargin=16*mm, leftMargin=16*mm, topMargin=16*mm, bottomMargin=16*mm)
    story = [
        Paragraph("書道分數 — Authoring Review Copy", title),
        Spacer(1, 4*mm),
        Paragraph("Status: DRAFT — source annotations require visual and domain review.", body),
        Paragraph("This document summarizes the raw JSON and records the paired PDF as a visual reference. It does not certify historical accuracy.", small),
        Spacer(1, 4*mm),
    ]
    summary = package["source_summary"]
    story.append(Paragraph(
        f"Lines recorded: {summary['line_count']}　|　Characters recorded: {summary['character_count']}",
        body,
    ))
    rows = [[Paragraph(x, small) for x in ["Line", "Character", "Recorded strokes", "Structure", "Composition", "Hint"]]]
    for item in summary["characters"]:
        rows.append([
            Paragraph(str(item["line_number"]), small),
            Paragraph(escape(item["character"]), char),
            Paragraph(str(item["stroke_count_recorded"]), small),
            Paragraph("recorded" if item["structure_recorded"] else "missing", small),
            Paragraph("recorded" if item["composition_recorded"] else "missing", small),
            Paragraph("recorded" if item["hint_recorded"] else "missing", small),
        ])
    table = Table(rows, colWidths=[17*mm, 25*mm, 30*mm, 28*mm, 31*mm, 31*mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#E9E5DC")),
        ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#AAA49A")),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("LEFTPADDING", (0,0), (-1,-1), 4),
        ("RIGHTPADDING", (0,0), (-1,-1), 4),
        ("TOPPADDING", (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
    ]))
    story.extend([Spacer(1, 3*mm), table, Spacer(1, 5*mm), Paragraph("Review checklist", body)])
    for note in package["authoring_notes"]:
        story.append(Paragraph("• " + escape(note), small))
    for ref in package["source_references"]:
        story.append(Paragraph(f"{ref['role']}: {escape(ref['path'])} (SHA-256: {ref['sha256']})", small))
    doc.build(story)


def author_score(source_json: Path = DEFAULT_SOURCE_JSON, source_pdf: Path = DEFAULT_SOURCE_PDF,
                 output_dir: Path = DEFAULT_OUTPUT_DIR, output_stem: str = DEFAULT_STEM) -> tuple[Path, Path]:
    if not source_json.is_file():
        raise FileNotFoundError(f"Raw JSON reference not found: {source_json}")
    if not source_pdf.is_file():
        raise FileNotFoundError(f"PDF visual reference not found: {source_pdf}")
    raw = load_json(source_json)
    package = build_authoring_package(raw, source_json, source_pdf)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_output = output_dir / f"{output_stem}.json"
    pdf_output = output_dir / f"{output_stem}.pdf"
    with json_output.open("w", encoding="utf-8") as stream:
        json.dump(package, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    render_review_pdf(package, pdf_output)
    return json_output, pdf_output


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a reviewable authoring package from Shu Dao raw score references.")
    parser.add_argument("--source-json", type=Path, default=DEFAULT_SOURCE_JSON)
    parser.add_argument("--source-pdf", type=Path, default=DEFAULT_SOURCE_PDF)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--output-stem", default=DEFAULT_STEM)
    args = parser.parse_args()
    json_path, pdf_path = author_score(args.source_json, args.source_pdf, args.output_dir, args.output_stem)
    print(f"Authoring JSON: {json_path}")
    print(f"Review PDF: {pdf_path}")


if __name__ == "__main__":
    main()
