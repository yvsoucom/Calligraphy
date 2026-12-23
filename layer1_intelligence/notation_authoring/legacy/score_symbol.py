# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

"""Compile a supplied CWSR source score into machine-readable and human-readable forms.

The authoring module consumes a provenance-bearing score draft. It does not
infer historical stroke paths, lineation, brush pressure, or timing from text.
Unknown information remains explicitly marked as untranscribed.
"""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_SOURCE = None
DEFAULT_SYMBOLS = REPO_ROOT / "layer2_notation" / "notation_system" / "taxonomy" / "legacy" / "cwsr-symbol-registry-v0.4.0.json"
DEFAULT_OUTPUT_DIR = REPO_ROOT / "layer2_notation" / "notation_instance" / "instances" / "new_instance"
DEFAULT_STEM = "kuai_xue_shi_qing_24char_cwsr"
CJK_FONT = "STSong-Light"


def load_json(path: Path) -> dict[str, Any]:
    """Load a UTF-8 JSON object."""
    with path.open("r", encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return value


def validate_source_score(score: dict[str, Any], registry: dict[str, Any]) -> None:
    """Validate the 24-character example and stable symbol references."""
    content = score.get("content", {})
    characters = content.get("characters_in_order", [])
    if content.get("character_count") != len(characters):
        raise ValueError("character_count does not match characters_in_order.")
    if len(characters) != 24:
        raise ValueError(f"Expected 24 main-text characters; found {len(characters)}.")

    expected = [
        ("羲", "之", "頓", "首"), ("快", "雪", "時", "晴"),
        ("佳", "想", "安", "善"), ("未", "果", "為", "結"),
        ("力", "不", "次"), ("王", "羲", "之", "頓", "首"),
    ]
    actual = [tuple(g.get("text", "")) for g in score.get("editorial_groups", [])]
    if actual != expected:
        raise ValueError("Editorial phrase groups do not match the source score.")

    symbol_ids = [item["id"] for item in registry.get("symbols", [])]
    if len(symbol_ids) != len(set(symbol_ids)):
        raise ValueError("The canonical symbol registry contains duplicate IDs.")
    known = set(symbol_ids)
    for item in score.get("symbol_legend", []):
        if item.get("id") not in known:
            raise ValueError(f"Unknown symbol ID: {item.get('id')}")


def build_machine_score(source_score: dict[str, Any], symbol_registry: dict[str, Any], output_stem: str = DEFAULT_STEM) -> dict[str, Any]:
    """Create a version-pinned CWSR JSON instance without inventing annotations."""
    score = copy.deepcopy(source_score)
    score["score_id"] = "kuai-xue-shi-qing-24char-cwsr"
    score["score_version"] = "0.2.0"
    score["notation_version"] = "0.2.0"
    score["taxonomy_version"] = "0.3.0"
    score["symbol_registry_version"] = symbol_registry["registry_version"]
    score["score_kind"] = "machine_readable_cwsr_score"
    score["symbol_legend"] = [
        {"id": s["id"], "glyph": s["glyph"], "category": s["category"],
         "meaning_zh": s["meaning_zh"], "meaning_en": s["meaning_en"], "scope": s["scope"]}
        for s in symbol_registry["symbols"]
    ]
    score["authoring_output"] = {
        "authored_in": "layer1_intelligence/notation_authoring/score_symbol.py",
        "instance_type": "CWSR multi-level symbolic score",
        "canonical_machine_format": "JSON",
        "human_readable_format": "PDF",
        "output_contract": {
            "json": f"layer2_notation/notation_instance/scores/{output_stem}.json",
            "pdf": f"layer2_notation/notation_instance/scores/{output_stem}.pdf",
        },
        "coverage": {
            "main_text_character_count": 24,
            "inscription_character_count": 4,
            "inscription_in_main_text": False,
            "levels": ["stroke", "character", "line", "page", "whole_work"],
            "dimensions": ["structure", "rhythm", "performance"],
        },
        "status": "DRAFT_SYMBOLIC_SCORE",
        "limitations": [
            "The 24 characters are the main letter text; the four-character recipient inscription 山陰張侯 is stored separately.",
            "The surviving witness is a later copy traditionally attributed to Wang Xizhi; this score does not claim to reconstruct Wang's original hand.",
            "The source is described as four lines, but exact character-to-line mapping remains untranscribed.",
            "Editorial phrase groups are not historical line breaks.",
            "Character stroke sequences, structure, and brush actions remain untranscribed pending source-image annotation.",
            "Phrase-level rhythm symbols are interpretive proposals, not historical timing.",
        ],
    }
    line_page = score["score_notation"].get("line_and_page", {})
    line_page.update({
        "lineation_status": "four_line_count_confirmed_mapping_pending",
        "page_layout_status": "not_authored",
        "zhangfa_status": "not_transcribed_from_source_image",
        "annotation_rule": "Do not derive line breaks, character spacing, column layout, or page composition from editorial phrase groups.",
    })
    score["score_notation"]["line_and_page"] = line_page
    score["score_notation"]["rhythm"] = {
        "status": "phrase_level_interpretive_proposal_only",
        "levels": ["stroke", "character", "line", "page", "whole_work"],
        "numeric_timing": "not_specified",
        "historical_timing_claim": False,
    }
    score["score_notation"]["performance"] = {
        "status": "not_transcribed",
        "dimensions": ["gesture", "pressure_intention", "speed_intention", "brush_orientation", "ink_condition", "expressive_quality"],
        "historical_performance_claim": False,
    }
    score["provenance"]["validation_status"] = (
        "draft_machine_score; text segmentation and symbol references checked; "
        "visual layout, character-level notation, and performance remain open"
    )
    score["provenance"]["last_updated"] = "2026-12-11"
    return score


def para(value: Any, style: ParagraphStyle) -> Paragraph:
    return Paragraph(escape(str(value)).replace("\n", "<br/>"), style)


def render_human_pdf(score: dict[str, Any], output_path: Path) -> None:
    """Render a readable multi-page PDF with Chinese text and score symbols."""
    pdfmetrics.registerFont(UnicodeCIDFont(CJK_FONT))
    base = getSampleStyleSheet()
    title = ParagraphStyle("CWSRTitle", parent=base["Title"], fontName=CJK_FONT, fontSize=18, leading=24, alignment=TA_CENTER, spaceAfter=5 * mm)
    heading = ParagraphStyle("CWSRHeading", parent=base["Heading2"], fontName=CJK_FONT, fontSize=13, leading=18, spaceBefore=4 * mm, spaceAfter=2 * mm)
    body = ParagraphStyle("CWSRBody", parent=base["BodyText"], fontName=CJK_FONT, fontSize=9, leading=14, alignment=TA_LEFT)
    small = ParagraphStyle("CWSRSmall", parent=body, fontSize=8, leading=11)
    char_style = ParagraphStyle("CWSRChar", parent=body, fontSize=16, leading=21, alignment=TA_CENTER)
    symbol_style = ParagraphStyle("CWSRSymbol", parent=body, fontSize=12, leading=16, alignment=TA_CENTER)

    page_width, _ = A4
    doc = SimpleDocTemplate(
        str(output_path), pagesize=A4, rightMargin=15 * mm, leftMargin=15 * mm,
        topMargin=16 * mm, bottomMargin=17 * mm,
        title=f"{score.get('title_zh', '')} — CWSR Score",
        author=score.get("author", "Lican Huang"),
    )
    story = [
        para(score.get("title_zh", "CWSR Score"), title),
        para(score.get("title_en", ""), body),
        Spacer(1, 3 * mm),
    ]
    historical = score.get("historical_scope", {})
    intro = (
        f"Script: {score.get('script_name_zh', '')} ({score.get('script', '')})"
        f"　|　Main-text characters: {score['content']['character_count']}"
        f"　|　CWSR: {score.get('notation_version', '')}"
        f"　|　Taxonomy: {score.get('taxonomy_version', '')}"
    )
    story.append(para(intro, body))
    caveat = (
        "Attribution: " + historical.get("attribution", "not specified") + ". "
        + historical.get("surviving_witness", "")
        + ". This is a notation study of the surviving witness, not a reconstruction "
        "of Wang Xizhi's original brush performance."
    )
    story.extend([para(caveat, small), para("Main-text sequence — 24 characters", heading)])

    phrase_map = {x["group_id"]: x for x in score["score_notation"].get("phrase_level_interpretive_rhythm", [])}
    rows = [[para("Group", small), para("Text", small), para("Symbols", small), para("Interpretation", small)]]
    for group in score.get("editorial_groups", []):
        phrase = phrase_map.get(group["id"], {})
        rows.append([
            para(group["id"], small), para(group["text"], body),
            para(phrase.get("symbols", "—"), symbol_style),
            para(phrase.get("interpretation", "Not authored."), small),
        ])
    table = Table(rows, colWidths=[16 * mm, 24 * mm, 36 * mm, 91 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E9E5DC")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#A9A49A")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.extend([table, Spacer(1, 3 * mm), para("Character inventory", heading)])

    chars = [[para(x, small) for x in ["No.", "字", "Group", "Stroke", "Structure", "Rhythm", "Performance"]]]
    for item in score["score_notation"]["characters"]:
        chars.append([
            para(item["index"], small), para(item["character"], char_style),
            para(item.get("group_id", ""), small),
            para(item.get("stroke_sequence_status", "open"), small),
            para(item.get("structure_status", "open"), small),
            para(item.get("rhythm_status", "open"), small),
            para(item.get("performance_status", "open"), small),
        ])
    char_table = Table(chars, colWidths=[10 * mm, 13 * mm, 16 * mm, 30 * mm, 30 * mm, 34 * mm, 34 * mm], repeatRows=1)
    char_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E9E5DC")),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#B8B3A9")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (2, -1), "CENTER"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.extend([char_table, PageBreak(), para("Structure, rhythm, and performance", heading)])

    lp = score["score_notation"].get("line_and_page", {})
    status_rows = [
        ["Level", "Structure / annotation status"],
        ["Stroke / 笔画", "Stroke sequence not transcribed from the source image."],
        ["Character / 字法", "Character structure and stroke relations remain open for exemplar annotation."],
        ["Line / 行气", lp.get("lineation_status", "Not authored.")],
        ["Page / 章法", lp.get("zhangfa_status", "Not authored.")],
        ["Whole work / 全篇", "Text sequence is fixed; work-wide composition and performance remain open."],
    ]
    status_table = Table([[para(c, small) for c in row] for row in status_rows], colWidths=[43 * mm, 124 * mm], repeatRows=1)
    status_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E9E5DC")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#A9A49A")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.extend([status_table, para("Canonical symbol legend", heading)])

    legend = [[para(x, small) for x in ["Glyph", "Stable ID", "Meaning", "Scope"]]]
    for symbol in score.get("symbol_legend", []):
        legend.append([
            para(symbol.get("glyph", ""), symbol_style),
            para(symbol.get("id", ""), small),
            para(f"{symbol.get('meaning_zh', '')} / {symbol.get('meaning_en', '')}", small),
            para(", ".join(symbol.get("scope", [])), small),
        ])
    legend_table = Table(legend, colWidths=[18 * mm, 42 * mm, 68 * mm, 39 * mm], repeatRows=1)
    legend_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E9E5DC")),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#B8B3A9")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(legend_table)
    story.append(Spacer(1, 4 * mm))
    story.append(para(
        "Notation caution: symbols are semantic labels, not calibrated brush commands. "
        "Phrase-level rhythm is interpretive. The source's four-line count is recorded, "
        "but character-to-line mapping and page-level 章法 have not been transcribed. "
        "The recipient inscription 山陰張侯 is separate from the 24-character main text. "
        "Verify visual annotations against the cited collection image.",
        small,
    ))

    def add_page_number(canvas, document):
        canvas.saveState()
        canvas.setFont(CJK_FONT, 8)
        canvas.drawRightString(page_width - 15 * mm, 9 * mm, f"CWSR · {score.get('score_id', '')} · {document.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)


def author_symbol_score(source_path: Path, symbol_path: Path = DEFAULT_SYMBOLS,
                 output_dir: Path = DEFAULT_OUTPUT_DIR, output_stem: str = DEFAULT_STEM) -> tuple[Path, Path]:
    """Write canonical JSON and human-readable PDF into Layer 2."""
    if source_path is None or not source_path.is_file():
        raise FileNotFoundError("Provide an existing --input CWSR source score.")
    source = load_json(source_path)
    registry = load_json(symbol_path)
    validate_source_score(source, registry)
    score = build_machine_score(source, registry, output_stem)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{output_stem}.json"
    pdf_path = output_dir / f"{output_stem}.pdf"
    with json_path.open("w", encoding="utf-8") as stream:
        json.dump(score, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    render_human_pdf(score, pdf_path)
    return json_path, pdf_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the 24-character Wang Xizhi CWSR symbol score.")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--symbols", type=Path, default=DEFAULT_SYMBOLS)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--output-stem", default=DEFAULT_STEM)
    args = parser.parse_args()
    json_path, pdf_path = author_symbol_score(args.input, args.symbols, args.output_dir, args.output_stem)
    print(f"Machine-readable score: {json_path}")
    print(f"Human-readable PDF score: {pdf_path}")


if __name__ == "__main__":
    main()
