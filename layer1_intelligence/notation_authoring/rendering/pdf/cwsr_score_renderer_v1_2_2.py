# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
"""CWSR v1.2.2 human-readable PDF compiler.

The canonical v1.2.2 JSON instance is authoritative. This renderer compiles
three synchronized views and resolves semantic IDs only through the
manifest-pinned WORK/RHYTHM/PERFORMANCE taxonomies.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

RENDERER_VERSION = "1.2.2"
REPO_ROOT = Path(__file__).resolve().parents[4]


def _obj(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _plain(value: Any) -> str:
    if value is None or value == "":
        return "unspecified"
    if isinstance(value, dict):
        return "; ".join(f"{k}={_plain(v)}" for k, v in value.items())
    if isinstance(value, list):
        return "; ".join(_plain(v) for v in value) if value else "none"
    return str(value)


def _annotations(scope: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    found: list[tuple[str, dict[str, Any]]] = []
    for key, domain in (("work_concept_annotations", "WORK"),
                        ("composition", "WORK"), ("flow", "WORK"), ("structure", "WORK")):
        values = scope.get(key, [])
        if isinstance(values, list):
            found.extend((domain, item) for item in values if isinstance(item, dict))
    for key, domain in (("rhythm", "RHYTHM"), ("performance", "PERFORMANCE")):
        values = _obj(scope.get(key)).get("annotations" if domain == "RHYTHM" else "events", [])
        if isinstance(values, list):
            found.extend((domain, item) for item in values if isinstance(item, dict))
    return found


def _concept_index() -> dict[str, tuple[str, dict[str, Any]]]:
    from layer2_notation.notation_system.validation.taxonomy_loader import load_all_domain_taxonomies
    result: dict[str, tuple[str, dict[str, Any]]] = {}
    for domain, taxonomy in load_all_domain_taxonomies().items():
        for concept in taxonomy.get("concepts", []):
            result[concept["id"]] = (domain, concept)
    return result


def _label(concept: dict[str, Any], concept_id: str) -> str:
    name = _obj(concept.get("name"))
    return str(name.get("zh") or name.get("en") or concept_id)


def _annotation_text(annotation: dict[str, Any], index: dict[str, tuple[str, dict[str, Any]]]) -> str:
    cid = annotation.get("concept_id")
    item = index.get(cid, (None, {}))[1] if isinstance(cid, str) else {}
    label = _label(item, str(cid)) if item else str(cid or "concept unspecified")
    value = annotation.get("value")
    detail = f": {_plain(value)}" if value is not None else ""
    notes = annotation.get("notes")
    return f"{label}{detail}" + (f" ({notes})" if notes else "")


def _scope_lines(scope: dict[str, Any], index: dict[str, tuple[str, dict[str, Any]]]) -> list[str]:
    return [_annotation_text(a, index) for _, a in _annotations(scope)]


def _all_scopes(score: dict[str, Any]):
    work = _obj(score.get("work"))
    yield "work", work
    for page in work.get("pages", []):
        if not isinstance(page, dict):
            continue
        yield "page", page
        for line in page.get("lines", []):
            if not isinstance(line, dict):
                continue
            yield "line", line
            for char in line.get("characters", []):
                if isinstance(char, dict):
                    yield "character", char
                    plan = _obj(char.get("stroke_plan"))
                    for stroke in plan.get("strokes", []):
                        if isinstance(stroke, dict):
                            yield "stroke", stroke


def _used_concepts(score: dict[str, Any], index: dict[str, tuple[str, dict[str, Any]]]):
    used: dict[str, tuple[str, dict[str, Any]]] = {}
    for _, scope in _all_scopes(score):
        for _, annotation in _annotations(scope):
            cid = annotation.get("concept_id")
            if cid in index:
                used[cid] = index[cid]
        for stroke in _obj(scope.get("stroke_plan")).get("strokes", []):
            cid = _obj(stroke).get("stroke_type_concept_id")
            if cid in index:
                used[cid] = index[cid]
    return used


def _render_value(annotation: dict[str, Any], index: dict[str, tuple[str, dict[str, Any]]]) -> str:
    cid = annotation.get("concept_id")
    concept = index.get(cid, (None, {}))[1]
    glyph = _obj(concept.get("symbol")).get("glyph", "")
    glyph = glyph if isinstance(glyph, str) else ""
    return (glyph + " " if glyph else "") + _annotation_text(annotation, index)



def _stroke_table_rows(score_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Flatten the hierarchical score into exactly one display row per stroke."""
    index = _concept_index()
    root = _obj(score_data.get("work"))

    def domain_entries(scopes, domain):
        entries = []
        for scope_name, scope in scopes:
            for item_domain, annotation in _annotations(scope):
                if item_domain == domain:
                    entries.append(f"{scope_name}: {_render_value(annotation, index)}")
        return entries

    result = []
    for page_no, page in enumerate(root.get("pages", []), 1):
        page = _obj(page)
        for line_no, line in enumerate(page.get("lines", []), 1):
            line = _obj(line)
            for char_pos, character in enumerate(line.get("characters", []), 1):
                character = _obj(character)
                plan = _obj(character.get("stroke_plan"))
                for stroke in plan.get("strokes", []):
                    stroke = _obj(stroke)
                    scopes = [
                        ("SCORE", score_data), ("WORK", root), ("PAGE", page),
                        ("LINE", line), ("CHARACTER", character), ("STROKE", stroke),
                    ]
                    structure = domain_entries(scopes, "WORK")
                    stroke_type = stroke.get("stroke_type_concept_id")
                    if isinstance(stroke_type, str):
                        concept = index.get(stroke_type, (None, {}))[1]
                        structure.append(
                            "STROKE TYPE: " + (_label(concept, stroke_type) if concept else stroke_type)
                        )
                    rhythm = domain_entries(scopes, "RHYTHM")
                    performance = domain_entries(scopes, "PERFORMANCE")
                    character_info = _obj(character.get("information"))
                    stroke_info = _obj(stroke.get("information"))
                    source_labels = {
                        "npm_yan_family_temple_stele_p1996_transcription": "NPM P1996",
                        "met_yan_family_temple_stele_64029": "Met 64029",
                        "cns11643_full_character_library": "CNS11643",
                        "moe_gf0023_2020": "GF 0023-2020",
                    }

                    def short_sources(values):
                        return ", ".join(
                            source_labels.get(value, str(value))
                            for value in values if isinstance(value, str)
                        )

                    evidence_parts = []
                    text_sources = short_sources(character_info.get("source_refs", []))
                    stroke_sources = short_sources(
                        stroke_info.get("source_refs", stroke.get("source_refs", []))
                    )
                    if text_sources:
                        evidence_parts.append("Text: " + text_sources)
                    if stroke_sources:
                        evidence_parts.append("Stroke: " + stroke_sources)
                    if plan.get("detail_level"):
                        evidence_parts.append("Detail: " + str(plan["detail_level"]))
                    authoring = _obj(plan.get("authoring"))
                    origin = authoring.get("origin")
                    if origin in ("human_authored", "human_edited"):
                        details = {key: authoring.get(key) for key in
                                   ("origin", "author", "calligrapher", "revision", "rationale")
                                   if authoring.get(key) is not None}
                        evidence_parts.append("Plan: " + _plain(details))
                    elif origin:
                        evidence_parts.append("Plan: " + str(origin).replace("_", "-"))
                    result.append({
                        "position": (
                            f"P{page.get('page_index', page_no)} / "
                            f"L{line.get('line_index', line_no)} / "
                            f"C{character.get('character_index', char_pos)}"
                        ),
                        "glyph": character.get("glyph", "?"),
                        "stroke": str(stroke.get("stroke_index", "?")),
                        "structure": structure or ["unspecified"],
                        "rhythm": rhythm or ["unspecified"],
                        "performance": performance or ["unspecified"],
                        "evidence": evidence_parts or ["No additional evidence notes."],
                    })
    return result


def render_score(score: dict[str, Any], output_path: Path) -> Path:
    if score.get("schema_id") != "cwsr.calligraphy_score" or score.get("schema_version") != "1.2.2":
        raise ValueError("This renderer accepts only CWSR schema_version 1.2.1.")
    from layer2_notation.notation_system.validation.score_semantic_validator import validate_score
    from layer2_notation.notation_system.validation.cwsr_schema_loader import build_score_validator
    schema_errors = list(build_score_validator("1.2.2").iter_errors(score))
    if schema_errors:
        details = [f"{list(error.absolute_path)}: {error.message}" for error in schema_errors]
        raise ValueError("CWSR v1.2.2 JSON Schema validation failed:\\n- " + "\\n- ".join(details))
    errors = validate_score(score, allow_proposed=True)
    if errors:
        raise ValueError("CWSR v1.2.2 semantic validation failed:\n- " + "\n- ".join(errors))

    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        from reportlab.pdfgen import canvas
    except ImportError as exc:
        raise RuntimeError("PDF generation requires ReportLab: pip install reportlab") from exc

    index = _concept_index()
    used = _used_concepts(score, index)
    work = _obj(score.get("work"))
    metadata = _obj(score.get("metadata"))
    title = str(metadata.get("title") or work.get("title") or score.get("score_id"))
    script = str(metadata.get("script_profile") or "unspecified")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if "STSong-Light" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))

    page_size = landscape(A4)
    width, height = page_size
    pdf = canvas.Canvas(str(output_path), pagesize=page_size)
    pdf.setTitle(f"{title} — CWSR {score.get('score_version')}")
    pdf.setAuthor(str(metadata.get("creator") or "Lican Huang"))
    pdf.setSubject(f"CWSR v1.2.2 human score; renderer {RENDERER_VERSION}; score {score.get('score_id')}")
    margin, bottom = 34, 38

    def draw(x: float, y: float, value: Any, size: float = 7, font: str = "STSong-Light"):
        pdf.setFont(font, size)
        pdf.drawString(x, y, _plain(value)[:190])

    def header(view: str, page_label: str = "") -> float:
        draw(margin, height - 27, title, 14)
        draw(margin, height - 42,
             f"CWSR v1.2.2 | {script} | Score {score.get('score_id')} | {view} {page_label}", 7, "Helvetica")
        pdf.setStrokeColor(colors.grey)
        pdf.line(margin, height - 51, width - margin, height - 51)
        return height - 70

    def new_page(view: str, label: str = "") -> float:
        pdf.showPage()
        return header(view, label)

    def wrap_text(value: Any, max_width: float, size: float, font: str) -> list[str]:
        """Wrap mixed Latin/CJK text by measured PDF width without truncation."""
        text_value = _plain(value)
        lines: list[str] = []
        for paragraph in text_value.splitlines() or [text_value]:
            words = paragraph.split(" ")
            current = ""
            for word in words:
                candidate = word if not current else current + " " + word
                if pdfmetrics.stringWidth(candidate, font, size) <= max_width:
                    current = candidate
                    continue
                if current:
                    lines.append(current)
                    current = ""
                # Long identifiers and unspaced CJK text need character-level wrapping.
                piece = ""
                for char in word:
                    candidate_piece = piece + char
                    if piece and pdfmetrics.stringWidth(candidate_piece, font, size) > max_width:
                        lines.append(piece)
                        piece = char
                    else:
                        piece = candidate_piece
                current = piece
            if current or not words:
                lines.append(current)
        return lines or [""]

    def draw_wrapped(
        x: float, y: float, value: Any, max_width: float, size: float = 6,
        font: str = "STSong-Light", view: str = "CWSR TAXONOMY KEY / PROVENANCE"
    ) -> float:
        for line_text in wrap_text(value, max_width, size, font):
            if y < bottom + 9:
                y = new_page(view)
            pdf.setFont(font, size)
            pdf.drawString(x, y, line_text)
            y -= size + 3
        return y

    def draw_annotations(scope: dict[str, Any], x: float, y: float, prefix: str = "") -> float:
        entries = [_render_value(a, index) for _, a in _annotations(scope)]
        if not entries:
            draw(x, y, prefix + "No annotations authored.", 6)
            return y - 11
        for entry in entries:
            if y < bottom + 12:
                y = new_page("CONTINUED")
            draw(x, y, prefix + entry, 6)
            y -= 11
        return y

    # A — spatial/page overview. Direction is read only from declared information.
    pages = work.get("pages", [])
    for page_no, page in enumerate(pages, 1):
        page = _obj(page)
        y = header("A — PAGE OVERVIEW", f"Page {page.get('page_index', page_no)}")
        info = _obj(page.get("information"))
        attrs = _obj(info.get("attributes"))
        draw(margin, y, f"Composition / Zhangfa annotations:", 9); y -= 14
        y = draw_annotations(page, margin + 8, y)
        for relation in _obj(page.get("rhythm")).get("relations", []):
            value = relation.get("value", "unspecified")
            unit = relation.get("unit", "")
            role = relation.get("temporal_role", "unknown")
            draw(margin + 8, y, f"TEMPORAL LINE PAUSE / TRANSITION: {relation.get('from_id')} -> {relation.get('to_id')} | {value} {unit} | {role}", 6)
            y -= 10
        for relation in page.get("work_relations", []):
            value = relation.get("value", {}) if isinstance(relation, dict) else {}
            detail = value.get("classification", "unspecified") if isinstance(value, dict) else "unspecified"
            draw(margin + 8, y, f"SPATIAL LINE RELATION: {relation.get('from_id')} -> {relation.get('to_id')} | {detail}", 6)
            y -= 10
        draw(margin + 8, y, f"Character direction: {attrs.get('character_direction', attrs.get('writing_direction', 'unspecified'))}; "
                            f"line order: {attrs.get('line_order', 'unspecified')}", 7, "Helvetica")
        y -= 18
        lines = page.get("lines", [])
        vertical = str(attrs.get("character_direction", attrs.get("writing_direction", ""))).lower()
        rtl = "right-to-left" in str(attrs.get("line_order", "")).lower()
        is_vertical = "vertical" in vertical or "top-to-bottom" in vertical
        if is_vertical:
            col_gap = min(58, (width - 2 * margin - 40) / max(1, len(lines)))
            for line_pos, line in enumerate(lines):
                line = _obj(line)
                x = width - margin - 35 - line_pos * col_gap if rtl else margin + 20 + line_pos * col_gap
                draw(x, y, f"L{line.get('line_index', line_pos + 1)}", 7, "Helvetica")
                chars = line.get("characters", [])
                step = min(30, max(14, (y - bottom - 28) / max(1, len(chars))))
                for pos, char in enumerate(chars):
                    char = _obj(char)
                    size_data = _obj(char.get("size"))
                    scale = size_data.get("relative_scale", 1.0)
                    try:
                        glyph_size = max(6.0, min(24.0, 13.0 * float(scale)))
                    except (TypeError, ValueError):
                        glyph_size = 13.0
                    draw(x, y - 18 - pos * step, char.get("glyph", "?"), glyph_size)
                draw(x, y - min(18 + len(chars) * 30, y - bottom),
                     f"line {line.get('line_index', line_pos + 1)}", 5, "Helvetica")
        else:
            line_y = y
            for line_pos, line in enumerate(lines):
                line = _obj(line)
                if line_y < bottom + 18:
                    line_y = new_page("A — PAGE OVERVIEW", f"Page {page.get('page_index', page_no)} continued")
                glyphs = "".join(str(_obj(char).get("glyph", "")) for char in line.get("characters", []))
                draw(margin + 20, line_y, f"L{line.get('line_index', line_pos + 1)}: {glyphs}", 11)
                line_y -= 24
        pdf.showPage()

    # B — sequential line score. Each character occurrence stays in source order.
    y = header("B — MULTI-CHARACTER LINE SCORE")
    for page_no, page in enumerate(pages, 1):
        page = _obj(page)
        for line_no, line in enumerate(page.get("lines", []), 1):
            line = _obj(line)
            if y < bottom + 90:
                y = new_page("B — MULTI-CHARACTER LINE SCORE")
            draw(margin, y, f"Page {page.get('page_index', page_no)} / Line {line.get('line_index', line_no)}", 9)
            y -= 13
            y = draw_annotations(line, margin + 8, y, "Line: ")
            for relation in line.get("work_relations", []):
                value = relation.get("value", {}) if isinstance(relation, dict) else {}
                detail = value.get("classification", "unspecified") if isinstance(value, dict) else "unspecified"
                draw(margin + 8, y, f"SPATIAL CHARACTER RELATION: {relation.get('from_id')} -> {relation.get('to_id')} | {detail}", 6)
                y -= 9
            rhythm_relations = _obj(line.get("rhythm")).get("relations", [])
            for relation in rhythm_relations:
                value = relation.get("value", "unspecified")
                unit = relation.get("unit", "")
                role = relation.get("temporal_role", "unknown")
                draw(margin + 8, y, f"TEMPORAL PAUSE / TRANSITION: {relation.get('from_id')} -> {relation.get('to_id')} | {value} {unit} | {role}", 6)
                y -= 9
            chars = line.get("characters", [])
            x = margin + 8
            for pos, char in enumerate(chars, 1):
                char = _obj(char)
                if x > width - margin - 75:
                    y -= 58; x = margin + 8
                if y < bottom + 58:
                    y = new_page("B — MULTI-CHARACTER LINE SCORE")
                    x = margin + 8
                pdf.setStrokeColor(colors.lightgrey)
                pdf.roundRect(x, y - 42, 62, 48, 3, stroke=1, fill=0)
                size_data = _obj(char.get("size"))
                scale = size_data.get("relative_scale", 1.0)
                try:
                    glyph_size = max(6.0, min(24.0, 14.0 * float(scale)))
                except (TypeError, ValueError):
                    glyph_size = 14.0
                draw(x + 5, y - 10, char.get("glyph", "?"), glyph_size)
                draw(x + 5, y - 22, f"#{char.get('character_index', pos)}", 5, "Helvetica")
                ann = _annotations(char)
                if ann:
                    domain, first = ann[0]
                    draw(x + 5, y - 33, _render_value(first, index)[:16], 4.5)
                x += 70
            y -= 54
            if line.get("flow"):
                y = draw_annotations({"flow": line["flow"]}, margin + 8, y, "Flow: ")
            y -= 8
    pdf.showPage()

    # C — one row per stroke; parent scopes are visible in the three domain columns.
    y = header("C — STROKE-BY-STROKE HUMAN SCORE")
    content_width = width - 2 * margin
    columns = [
        ("Hierarchy / occurrence", 92),
        ("Glyph / stroke order", 62),
        ("Structure / WORK", 178),
        ("RHYTHM", 108),
        ("PERFORMANCE", 116),
        ("Evidence / authorship", content_width - 556),
    ]
    xs = [margin]
    for _, col_width in columns:
        xs.append(xs[-1] + col_width)

    def table_header():
        nonlocal y
        pdf.setFillColor(colors.whitesmoke)
        pdf.rect(margin, y - 18, content_width, 18, fill=1, stroke=0)
        pdf.setFillColor(colors.black)
        for i, (label, _) in enumerate(columns):
            draw(xs[i] + 2, y - 12, label, 5.5, "Helvetica")
        pdf.setStrokeColor(colors.grey)
        pdf.line(margin, y - 18, width - margin, y - 18)
        y -= 22

    table_header()
    stroke_rows = _stroke_table_rows(score)
    for row_no, row in enumerate(stroke_rows, 1):
        values = [
            row["position"], f"{row['glyph']} | {row['stroke']}",
            " | ".join(row["structure"]), " | ".join(row["rhythm"]),
            " | ".join(row["performance"]), " | ".join(row["evidence"]),
        ]
        wrapped = []
        for i, value in enumerate(values):
            wrapped.append(wrap_text(value, columns[i][1] - 5, 5.1, "STSong-Light"))
        row_height = max(25, max(len(cell) for cell in wrapped) * 8 + 9)
        if y - row_height < bottom:
            y = new_page("C — STROKE-BY-STROKE HUMAN SCORE")
            table_header()
        pdf.setFillColor(colors.white if row_no % 2 else colors.whitesmoke)
        pdf.rect(margin, y - row_height + 2, content_width, row_height, fill=1, stroke=0)
        pdf.setFillColor(colors.black)
        pdf.setStrokeColor(colors.lightgrey)
        pdf.rect(margin, y - row_height + 2, content_width, row_height, fill=0, stroke=1)
        for x in xs[1:-1]:
            pdf.line(x, y - row_height + 2, x, y + 2)
        for i, cell in enumerate(wrapped):
            for j, segment in enumerate(cell):
                draw(xs[i] + 2, y - 9 - j * 8, segment, 5.1)
        y -= row_height
    pdf.showPage()

    # Integrated legend: taxonomy concepts own their optional display glyphs.
    y = header("CWSR TAXONOMY KEY / PROVENANCE")
    draw(margin, y, "Semantic concept IDs and definitions are authoritative; glyphs are optional visual forms.", 7)
    y -= 16
    draw(margin, y, f"Schema: {score.get('schema_version')} | Score version: {score.get('score_version')} | Renderer: {RENDERER_VERSION}", 6, "Helvetica")
    y -= 12
    work_info = _obj(work.get("information"))
    work_attrs = _obj(work_info.get("attributes"))
    source_transcription = work_attrs.get("original_transcription_with_punctuation")
    omitted_punctuation = work_attrs.get("transcription_editorial_punctuation_omitted")
    if source_transcription:
        y = draw_wrapped(
            margin, y, f"Source transcription (punctuated): {source_transcription}",
            width - 2 * margin, 6, "STSong-Light"
        )
        y -= 2
        y = draw_wrapped(
            margin, y,
            f"Editorial punctuation omitted from stroke-bearing text: {_plain(omitted_punctuation)}",
            width - 2 * margin, 6, "STSong-Light"
        )
        y -= 3
    for record in score.get("provenance", []):
        record = _obj(record)
        provenance_text = (
            f"Provenance {record.get('provenance_id', 'unspecified')} | "
            f"{record.get('epistemic_status', 'unknown')} | "
            f"{record.get('source', 'source unspecified')} | "
            f"{record.get('description', '')}"
        )
        y = draw_wrapped(
            margin, y, provenance_text, width - 2 * margin, 5.5,
            "STSong-Light"
        )
        y -= 3
    for cid, (domain, concept) in used.items():
        if y < bottom + 30:
            y = new_page("CWSR TAXONOMY KEY")
        glyph = _obj(concept.get("symbol")).get("glyph", "[no glyph]")
        draw(margin, y, f"{glyph}  {cid}", 8)
        name = _label(concept, cid)
        definition = _obj(concept.get("definition"))
        definition_text = definition.get("zh") or definition.get("en") or concept.get("description", "")
        y = draw_wrapped(
            margin + 190, y, f"{domain} | {name} | {_plain(definition_text)}",
            width - margin - (margin + 190), 6, "STSong-Light",
            "CWSR TAXONOMY KEY"
        )
        y -= 3
    pdf.save()
    return output_path
