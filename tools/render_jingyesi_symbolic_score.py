# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Render the CWSR Li Bai 《静夜思》 symbolic score (v0.5+) as a PDF.

The renderer consumes the Layer-2 JSON score directly. It does not infer
stroke order, stroke geometry, or historical brush actions.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

DEFAULT_SCORE = Path(
    "layer2_notation/notation_instance/instances/"
    "libai_jingyesi_kaishu_symbolic_score_v0.5.json"
)
DEFAULT_OUTPUT = Path(
    "layer2_notation/notation_instance/output/scores/"
    "libai_jingyesi_kaishu_symbolic_score_v0.5.pdf"
)
CJK_FONT = "STSong-Light"


def build_render_model(score: dict[str, Any]) -> dict[str, Any]:
    """Validate the score's visible text/layout contract and build render data."""
    work = score.get("work")
    systems = score.get("systems")
    layout = score.get("layout")
    if not isinstance(work, dict) or not isinstance(systems, list):
        raise ValueError("Score must contain work metadata and a systems list.")
    if not isinstance(layout, dict):
        raise ValueError("Score must contain layout metadata.")

    expected_text = "".join(
        char for char in str(work.get("text", ""))
        if not char.isspace() and char not in "，。！？；：、,.!?;:"
    )
    columns = []
    observed_text = []
    phases = {
        item.get("system_id"): item
        for item in score.get("whole_work_performance", {}).get("phases", [])
        if isinstance(item, dict)
    }

    for expected_index, system in enumerate(systems, start=1):
        if not isinstance(system, dict):
            raise ValueError(f"System {expected_index} must be an object.")
        system_id = system.get("system_id")
        characters = system.get("characters")
        if not isinstance(characters, list) or not characters:
            raise ValueError(f"{system_id or expected_index} has no character events.")

        glyphs = []
        events = []
        for event in characters:
            if not isinstance(event, dict):
                raise ValueError(f"{system_id} contains a non-object character event.")
            glyph = event.get("glyph")
            if not isinstance(glyph, str) or len(glyph) != 1:
                raise ValueError(f"{system_id} contains an invalid character glyph.")
            glyphs.append(glyph)
            events.append({
                "glyph": glyph,
                "index": event.get("global_character_index", event.get("character_index")),
                "duration_beats": event.get("duration_beats"),
                "rhythmic_value": event.get("rhythmic_value"),
                "accent": bool(event.get("accent", False)),
                "dynamic": event.get("dynamic"),
                "stroke_status": event.get("stroke_sequence_status", "unknown"),
                "symbolic_character": event.get("symbolic_character", {}),
            })

        system_text = str(system.get("text", ""))
        if "".join(glyphs) != system_text:
            raise ValueError(
                f"{system_id} character events do not match its declared system text."
            )
        observed_text.extend(glyphs)
        columns.append({
            "system_id": system_id or f"system_{expected_index}",
            "system_index": system.get("system_index", expected_index),
            "text": system_text,
            "events": events,
            "phase": phases.get(system_id, {}),
        })

    if "".join(observed_text) != expected_text:
        raise ValueError("Ordered system text does not match the poem's main text.")
    if len(columns) != int(layout.get("columns", len(columns))):
        raise ValueError("System count does not match the declared page column count.")

    return {
        "title": work.get("title", "静夜思"),
        "title_pinyin": work.get("title_pinyin", ""),
        "title_en": work.get("title_en", ""),
        "author": work.get("author", ""),
        "script_name": score.get("script", {}).get("name_zh", "楷书"),
        "score_id": score.get("score_id", ""),
        "score_version": score.get("score_version", ""),
        "notation_version": score.get("notation", {}).get("system_version", ""),
        "status": score.get("status", "DRAFT"),
        "columns": columns,
        "layout": layout,
        "validation": score.get("validation", {}),
        "editorial_notice": score.get("score_conventions", {}).get(
            "editorial_timing_notice",
            "Timing and expression cues are editorial interpretations.",
        ),
    }


def render_pdf(score_path: Path, output_path: Path) -> Path:
    """Render one PDF page from the authoritative Layer-2 JSON score."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        from reportlab.pdfgen import canvas
    except ImportError as exc:
        raise RuntimeError("PDF generation requires ReportLab: pip install reportlab") from exc

    score = json.loads(score_path.read_text(encoding="utf-8"))
    model = build_render_model(score)

    pdfmetrics.registerFont(UnicodeCIDFont(CJK_FONT))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    page_width, page_height = A4
    pdf = canvas.Canvas(str(output_path), pagesize=A4)
    pdf.setTitle(f'{model["title"]} — CWSR {model["score_version"]}')
    pdf.setAuthor("Lican Huang")
    pdf.setSubject("Human-readable CWSR symbolic calligraphy score")

    margin = 38
    pdf.setFont(CJK_FONT, 20)
    pdf.drawCentredString(page_width / 2, page_height - 48, model["title"])
    pdf.setFont(CJK_FONT, 9)
    subtitle = " ".join(
        part for part in (
            model["title_pinyin"], model["title_en"],
            f'{model["author"]}', f'{model["script_name"]}',
        ) if part
    )
    pdf.drawCentredString(page_width / 2, page_height - 65, subtitle)
    pdf.setFont("Helvetica", 8)
    pdf.drawCentredString(
        page_width / 2, page_height - 82,
        f'CWSR {model["notation_version"]} | score {model["score_version"]} | '
        f'{model["status"]}',
    )
    pdf.setStrokeGray(0.72)
    pdf.line(margin, page_height - 94, page_width - margin, page_height - 94)

    columns = model["columns"]
    usable_width = page_width - 2 * margin
    column_width = usable_width / max(len(columns), 1)
    top_y = page_height - 142
    bottom_y = 175
    available_height = top_y - bottom_y
    char_gap = available_height / 5.8

    # Traditional vertical page order: first verse at the right, last at the left.
    for column_index, column in enumerate(columns):
        x = page_width - margin - column_width * (column_index + 0.5)
        phase = column["phase"]
        pdf.setFont("Helvetica", 8)
        phase_label = (
            f'Verse {column_index + 1}  '
            f'{phase.get("tempo_bpm", "—")} bpm  '
            f'{phase.get("dynamic", "")}'
        )
        pdf.drawCentredString(x, top_y + 17, phase_label)
        if phase.get("intention"):
            pdf.setFont(CJK_FONT, 8)
            pdf.drawCentredString(x, top_y + 4, str(phase["intention"]))

        for row_index, event in enumerate(column["events"]):
            y = top_y - 38 - row_index * char_gap
            pdf.setFont(CJK_FONT, 31)
            pdf.drawCentredString(x, y, event["glyph"])
            pdf.setFont("Helvetica", 7)
            marker = "*" if event["accent"] else ""
            duration = event["duration_beats"]
            duration_label = "" if duration is None else f"{duration} beat"
            pdf.drawCentredString(x, y - 15, f'{event["index"] or ""} {marker} {duration_label}')
            tokens = event["symbolic_character"]
            pdf.setFont("Helvetica", 5.5)
            for token_row, token_key in enumerate(
                ("structure_token", "rhythm_token", "evidence_token"), start=1
            ):
                token = tokens.get(token_key)
                if token:
                    pdf.drawCentredString(x, y - 23 - token_row * 7, str(token))

    pdf.setStrokeGray(0.78)
    pdf.line(margin, 151, page_width - margin, 151)
    pdf.setFont(CJK_FONT, 9)
    pdf.drawString(margin, 134, "结构 · 节奏 · 表现  |  五级：笔画、字法、行气、章法、全篇章法")
    pdf.setFont("Helvetica", 7)
    pdf.drawString(
        margin, 118,
        "Layer-2 symbolic score: no coordinates, grids, or brush trajectories are encoded.",
    )
    pdf.drawString(
        margin, 106,
        "Stroke order and stroke-level assignments remain pending source-based verification.",
    )
    notice = model["editorial_notice"]
    pdf.drawString(margin, 94, str(notice)[:135])
    pdf.drawString(
        margin, 78,
        "Human-readable rendering generated from the JSON score; JSON remains authoritative.",
    )
    pdf.showPage()
    pdf.save()
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", type=Path, default=DEFAULT_SCORE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    path = render_pdf(args.score, args.output)
    print(path)


if __name__ == "__main__":
    main()
