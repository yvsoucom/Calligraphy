# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
"""CWSR v1.0.0 human-score PDF renderer.

The renderer reads the forward-only score schema and manifest-loaded domain
taxonomies. Glyphs are resolved only from a referenced concept's optional
embedded symbol object. No standalone symbol registry or legacy-ID mapping is
used by this renderer.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from layer1_intelligence.notation_authoring.legacy.cwsr_instance_authoring import (
    load_json,
    validate_score_instance,
)
from layer2_notation.notation_system.validation.taxonomy_loader import (
    load_all_domain_taxonomies,
)

SYMBOL_FONT_PATH = Path("/usr/share/fonts/truetype/freefont/FreeSerif.ttf")
RENDERER_VERSION = "1.0.0"


def _clean(value: Any) -> str:
    if value is None:
        return "unspecified"
    if isinstance(value, dict):
        if "status" in value:
            status = value.get("status")
            detail = value.get("value")
            evidence = value.get("evidence")
            parts = [str(status)]
            if detail is not None:
                parts.append(str(detail))
            if evidence:
                parts.append(f"evidence={evidence}")
            return "; ".join(parts)
        return "; ".join(f"{key}={_clean(item)}" for key, item in value.items())
    if isinstance(value, list):
        return ", ".join(_clean(item) for item in value) if value else "none"
    return str(value)


def build_concept_index() -> dict[str, dict[str, Any]]:
    return {
        concept["id"]: concept
        for domain in load_all_domain_taxonomies().values()
        for concept in domain["concepts"]
    }


def resolve_concepts(concept_ids: Any, concept_index: dict[str, dict[str, Any]] | None = None):
    """Resolve domain-qualified concept IDs; preserve concepts without symbols."""
    if not isinstance(concept_ids, list):
        return []
    index = concept_index if concept_index is not None else build_concept_index()
    resolved = []
    for concept_id in concept_ids:
        if concept_id not in index:
            raise ValueError(f"Unknown CWSR concept ID: {concept_id}")
        resolved.append(index[concept_id])
    return resolved


def concept_glyphs(
    concept_ids: Any,
    concept_index: dict[str, dict[str, Any]] | None = None,
) -> list[tuple[str, str]]:
    """Return (concept ID, optional glyph) pairs without inventing glyphs."""
    return [
        (concept["id"], concept.get("symbol", {}).get("glyph", ""))
        for concept in resolve_concepts(concept_ids, concept_index)
    ]


def _register_fonts(pdfmetrics: Any, UnicodeCIDFont: Any, TTFont: Any) -> tuple[str, str]:
    symbol_name = "CWSR-FreeSerif"
    if "STSong-Light" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
    # Register a Unicode symbol font only when the runtime actually provides it.
    if SYMBOL_FONT_PATH.is_file() and symbol_name not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont(symbol_name, str(SYMBOL_FONT_PATH)))
    return "STSong-Light", symbol_name if symbol_name in pdfmetrics.getRegisteredFontNames() else "Helvetica"


def render_score(score: dict[str, Any], output_path: Path) -> Path:
    try:
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.pdfgen import canvas
    except ImportError as exc:
        raise RuntimeError("PDF generation requires ReportLab: pip install reportlab") from exc

    report = validate_score_instance(score)
    concepts = build_concept_index()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    page_size = landscape(A4)
    width, height = page_size
    pdf = canvas.Canvas(str(output_path), pagesize=page_size)
    cjk_font, symbol_font = _register_fonts(pdfmetrics, UnicodeCIDFont, TTFont)
    pdf.setTitle(f"{score['work']['title']} — CWSR {score['score_version']}")
    pdf.setAuthor("Lican Huang")
    pdf.setSubject(
        f"CWSR human-readable notation score; renderer {RENDERER_VERSION}; "
        f"instance {score['score_id']} v{score['score_version']}"
    )

    margin = 34
    y_top = height - 34
    y_bottom = 34

    def draw_text(x: float, y: float, value: Any, size: float = 8, font: str | None = None):
        selected = font or cjk_font
        pdf.setFont(selected, size)
        pdf.drawString(x, y, str(value)[:220])

    def draw_header(section: str):
        draw_text(margin, y_top, score["work"]["title"], 16)
        draw_text(
            margin, y_top - 16,
            f"CWSR {score['score_version']} | {score.get('script', {}).get('name_zh', score.get('script', {}).get('id', 'script unspecified'))} | {section}",
            8, "Helvetica",
        )
        draw_text(
            margin, y_top - 29,
            f"Score ID: {score['score_id']} | Status: {score.get('status', 'unspecified')} | Renderer: {RENDERER_VERSION}",
            6, "Helvetica",
        )
        pdf.setLineWidth(0.5)
        pdf.line(margin, y_top - 36, width - margin, y_top - 36)
        return y_top - 54

    def next_page(section: str):
        pdf.showPage()
        return draw_header(section)

    def show_concepts(x: float, y: float, ids: Any, max_width: float = 500) -> float:
        entries = concept_glyphs(ids, concepts)
        if not entries:
            draw_text(x, y, "Concepts: none authored", 6, "Helvetica")
            return y - 10
        cursor_x, cursor_y = x, y
        for concept_id, glyph in entries:
            concept = concepts[concept_id]
            name = concept.get("name", {})
            label = name.get("zh") or name.get("en") or concept_id
            symbol = glyph if glyph and symbol_font != "Helvetica" else f"[{concept_id}]"
            width_symbol = pdfmetrics.stringWidth(symbol, symbol_font, 10) if symbol_font != "Helvetica" else 0
            if cursor_x + width_symbol + 100 > x + max_width:
                cursor_x = x
                cursor_y -= 13
            draw_text(cursor_x, cursor_y, symbol, 10, symbol_font)
            draw_text(cursor_x + 24, cursor_y + 1, label, 6)
            cursor_x += 24 + min(130, max(45, pdfmetrics.stringWidth(str(label), cjk_font, 6) + 18))
        return cursor_y - 13

    # Overview and line-by-line score.
    y = draw_header("WORK / PAGE / LINE OVERVIEW")
    draw_text(margin, y, f"Work text: {score['work'].get('text', 'not supplied')}", 9)
    y -= 18
    draw_text(margin, y, "The following score is a symbolic notation instance. It does not contain Layer-3 geometry or brush trajectories.", 7, "Helvetica")
    y -= 24

    hierarchy = score["performance_hierarchy"]["canonical_levels"]
    draw_text(margin, y, "Hierarchy: " + " → ".join(hierarchy), 7, "Helvetica")
    y -= 14

    whole_performance = score.get("whole_work_performance", {})
    if whole_performance:
        draw_text(margin, y, f"WHOLE-WORK PERFORMANCE: {_clean(whole_performance)}", 6, "Helvetica")
        y -= 10
    art_whole = score.get("art_whole", {})
    page_meta = art_whole.get("page", {}) if isinstance(art_whole, dict) else {}
    if page_meta:
        draw_text(margin, y, f"PAGE RHYTHM: {_clean(page_meta.get('rhythm'))}", 6, "Helvetica")
        y -= 10
        draw_text(margin, y, f"PAGE PERFORMANCE: {_clean(page_meta.get('performance'))}", 6, "Helvetica")
        y -= 10
        y = show_concepts(margin, y, page_meta.get("notation_symbols", []), width - 2 * margin)
    if isinstance(art_whole, dict):
        y = show_concepts(margin, y, art_whole.get("notation_symbols", []), width - 2 * margin)
    y -= 10

    for line_index, line in enumerate(score["systems"], start=1):
        if y < y_bottom + 105:
            y = next_page("LINE SCORE")
        draw_text(margin, y, f"LINE {line.get('system_id', line_index)}  {line.get('text', '')}", 10)
        y -= 12
        draw_text(margin + 8, y, f"RHYTHM: {_clean(line.get('rhythm'))}", 6, "Helvetica")
        y -= 10
        draw_text(margin + 8, y, f"PERFORMANCE: {_clean(line.get('performance'))}", 6, "Helvetica")
        y -= 10
        y = show_concepts(margin + 8, y, line.get("notation_symbols", []), width - 2 * margin - 16)
        y -= 4

        for char_index, character in enumerate(line.get("characters", []), start=1):
            if y < y_bottom + 60:
                y = next_page("CHARACTER AND STROKE DETAIL")
            glyph = character["glyph"]
            draw_text(margin + 14, y, f"{char_index}. {glyph}", 13)
            draw_text(margin + 58, y + 2, f"RHYTHM: {_clean(character.get('rhythm'))}", 6, "Helvetica")
            y -= 10
            draw_text(margin + 58, y, f"PERFORMANCE: {_clean(character.get('performance'))}", 6, "Helvetica")
            y -= 10
            y = show_concepts(margin + 58, y, character.get("notation_symbols", []), width - 2 * margin - 70)

            strokes = character.get("stroke_plan", {}).get("stroke_events", [])
            if strokes:
                stroke_text = "STROKES: " + " | ".join(
                    f"{stroke.get('sequence_index')}: {stroke.get('stroke_family', 'type unspecified')} "
                    f"[{stroke.get('verification_status', 'unspecified')}; "
                    f"subtype={stroke.get('stroke_subtype_status', 'unspecified')}]"
                    for stroke in strokes
                )
            else:
                stroke_text = "STROKES: no stroke events transcribed"
            draw_text(margin + 58, y, stroke_text, 5.5, "Helvetica")
            y -= 13

            gap = character.get("gap_after")
            if gap:
                draw_text(margin + 58, y, f"GAP AFTER: rhythm={_clean(gap.get('rhythm'))}; performance={_clean(gap.get('performance'))}; spacing={_clean(gap.get('spacing'))}", 5, "Helvetica")
                y -= 11
        y -= 8

    # A concept-owned legend: every used concept is described, including those
    # whose taxonomy record intentionally has no symbol glyph.
    used_ids = list(dict.fromkeys(concept_id for concept_id, _ in _concept_references(score)))
    if used_ids:
        y = next_page("CONCEPT LEGEND")
        draw_text(margin, y, "Concept key — glyphs are shown only when present in the owning taxonomy concept.", 7, "Helvetica")
        y -= 20
        for concept_id in used_ids:
            concept = concepts[concept_id]
            name = concept.get("name", {})
            definition = concept.get("definition", {})
            raw_glyph = concept.get("symbol", {}).get("glyph", "")
            glyph = raw_glyph if raw_glyph and symbol_font != "Helvetica" else f"[{concept_id}]"
            label = name.get("zh") or name.get("en") or concept_id
            meaning = definition.get("zh") or definition.get("en") or "Definition not supplied"
            if y < y_bottom + 20:
                y = next_page("CONCEPT LEGEND (CONTINUED)")
            draw_text(margin, y, glyph, 10, symbol_font)
            draw_text(margin + 32, y + 1, f"{label} | {concept_id}", 6)
            draw_text(margin + 32, y - 8, meaning, 5.5)
            y -= 22

    # Render the migration review gate as editorial metadata, not as notation symbols.
    review = score.get("migration_review", {})
    if review:
        y = next_page("MIGRATION REVIEW / OPEN ITEMS")
        draw_text(margin, y, f"Review gate: {review.get('review_gate', 'review required')}", 7)
        y -= 18
        for item in review.get("unresolved_legacy_annotations", []):
            if y < y_bottom + 20:
                y = next_page("MIGRATION REVIEW / OPEN ITEMS (CONTINUED)")
            draw_text(margin, y, f"Unresolved legacy annotation: {item.get('legacy_id', 'unnamed')} — {item.get('reason', 'reason not supplied')}", 6)
            y -= 18

    pdf.save()
    return output_path


def _concept_references(value: Any):
    if isinstance(value, dict):
        for key, child in value.items():
            if key == "notation_symbols" and isinstance(child, list):
                for concept_id in child:
                    yield concept_id, key
            else:
                yield from _concept_references(child)
    elif isinstance(value, list):
        for child in value:
            yield from _concept_references(child)


def render_pdf(score_path: Path, output_path: Path) -> Path:
    score = load_json(score_path)
    validate_score_instance(score)
    return render_score(score, output_path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(render_pdf(args.score, args.output))


if __name__ == "__main__":
    main()
