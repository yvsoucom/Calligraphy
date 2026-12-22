# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
"""CWSR v1.2.1 human-readable PDF compiler.

The canonical v1.2.1 JSON instance is authoritative. This renderer compiles
one integrated recursive view with character-aligned multi-row tables and
resolves semantic IDs only through the manifest-pinned taxonomies.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

RENDERER_VERSION = "1.2.1"
# Layout contract: one recursive view; one character per column; multiple aligned rows.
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
                        ("composition", "WORK"), ("flow", "WORK")):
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
        for annotation in scope.get("structure", []):
            cid = _obj(annotation).get("concept_id")
            if cid in index:
                used[cid] = index[cid]
    return used


def _render_value(annotation: dict[str, Any], index: dict[str, tuple[str, dict[str, Any]]]) -> str:
    cid = annotation.get("concept_id")
    concept = index.get(cid, (None, {}))[1]
    glyph = _obj(concept.get("symbol")).get("glyph", "")
    glyph = glyph if isinstance(glyph, str) else ""
    return (glyph + " " if glyph else "") + _annotation_text(annotation, index)


def render_score(score: dict[str, Any], output_path: Path) -> Path:
    if score.get("schema_id") != "cwsr.calligraphy_score" or score.get("schema_version") != "1.2.1":
        raise ValueError("This renderer accepts only CWSR schema_version 1.2.1.")
    from layer2_notation.notation_system.validation.score_semantic_validator import validate_score
    errors = validate_score(score, allow_proposed=True)
    if errors:
        raise ValueError("CWSR v1.2.1 semantic validation failed:\n- " + "\n- ".join(errors))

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
    pdf.setSubject(f"CWSR v1.2.1 human score; renderer {RENDERER_VERSION}; score {score.get('score_id')}")
    margin, bottom = 34, 38

    def draw(x: float, y: float, value: Any, size: float = 7, font: str = "STSong-Light"):
        pdf.setFont(font, size)
        pdf.drawString(x, y, _plain(value)[:190])

    def header(view: str, page_label: str = "") -> float:
        draw(margin, height - 27, title, 14)
        draw(margin, height - 42,
             f"CWSR v1.2.1 | {script} | Score {score.get('score_id')} | {view} {page_label}", 7, "Helvetica")
        pdf.setStrokeColor(colors.grey)
        pdf.line(margin, height - 51, width - margin, height - 51)
        return height - 70

    def new_page(view: str, label: str = "") -> float:
        pdf.showPage()
        return header(view, label)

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

    # ONE recursive score view: WORK -> PAGE -> LINE -> CHARACTER-ALIGNED TABLE.
    # Physical PDF page breaks continue the same hierarchy; they do not create
    # separate synchronized views or independent score presentations.
    pages = work.get("pages", [])

    def draw_wrapped_row(label: str, detail: str, y: float, indent: float = 0,
                         font_size: float = 6) -> float:
        x = margin + indent
        max_width = width - 2 * margin - indent
        text = f"{label}: {detail}"
        max_chars = max(24, int(max_width / (font_size * 0.58)))
        chunks = [text[i:i + max_chars] for i in range(0, len(text), max_chars)] or [""]
        row_h = max(15, len(chunks) * (font_size + 3) + 5)
        if y - row_h < bottom:
            y = new_page("HIERARCHICAL SCORE — CONTINUED")
        pdf.setFillColor(colors.whitesmoke)
        pdf.rect(margin + indent, y - row_h + 2, max_width, row_h, fill=1, stroke=0)
        pdf.setFillColor(colors.black)
        for j, chunk in enumerate(chunks):
            draw(margin + indent + 4, y - 9 - j * (font_size + 3), chunk, font_size)
        return y - row_h - 2

    def scope_rows(scope: dict[str, Any]) -> list[tuple[str, str]]:
        rows: list[tuple[str, str]] = []
        for domain, annotation in _annotations(scope):
            rows.append((domain, _render_value(annotation, index)))
        rhythm = _obj(scope.get("rhythm"))
        for relation in rhythm.get("relations", []):
            relation = _obj(relation)
            rows.append(("RHYTHM",
                f"{relation.get('from_id', '?')} → {relation.get('to_id', '?')} | "
                f"elapsed/rest {_plain(relation.get('value'))} "
                f"{relation.get('unit', '')} | {relation.get('temporal_role', 'unspecified')}"))
        for relation in scope.get("work_relations", []):
            relation = _obj(relation)
            rows.append(("WORK RELATION",
                f"{relation.get('from_id', '?')} → {relation.get('to_id', '?')} | "
                f"{_plain(relation.get('value'))}"))
        return rows

    # The work heading and its annotations occur once at the top of the same
    # recursive flow, followed immediately by each page and its descendants.
    y = header("ONE RECURSIVE WORK → PAGE → LINE → CHARACTER SCORE")
    y = draw_wrapped_row("WORK", title, y, font_size=9)
    y = draw_wrapped_row("SCRIPT / STYLE", script, y)
    y = draw_wrapped_row("WORK ID", str(work.get("work_id") or "unspecified"), y)
    work_info = _obj(work.get("information"))
    y = draw_wrapped_row("WORK EVIDENCE",
                         _plain(work_info.get("epistemic_status", "unspecified")), y)
    for label, detail in scope_rows(work):
        y = draw_wrapped_row(label, detail, y, indent=8)
    y = draw_wrapped_row("PAGE COUNT", str(len(pages)), y)
    if work.get("text") is not None:
        y = draw_wrapped_row("SOURCE TEXT", str(work.get("text")), y)

    usable = width - 2 * margin
    table_indent = 18
    label_width = 82.0
    max_chars_per_band = 6

    def _time_summary(item: dict[str, Any]) -> str:
        time = _obj(item.get("time"))
        parts = []
        for key in ("start", "duration", "end"):
            if time.get(key) is not None:
                parts.append(f"{key}={time[key]}")
        if time.get("unit"):
            parts.append(str(time["unit"]))
        return ", ".join(parts)

    def _character_rows(char: dict[str, Any], position: int) -> dict[str, list[str]]:
        """Collect only authored/sourced score data for one character column."""
        glyph = str(char.get("glyph", "?"))
        char_no = char.get("character_index", position)
        identity = f"{glyph}  #{char_no}  [{char.get('character_id', 'id unspecified')}]"

        rhythm_items: list[str] = []
        rhythm = _obj(char.get("rhythm"))
        for annotation in rhythm.get("annotations", []):
            annotation = _obj(annotation)
            value = _render_value(annotation, index)
            temporal = annotation.get("temporal_role")
            unit = annotation.get("unit")
            timing = _time_summary(annotation)
            suffix = " | ".join(str(v) for v in (
                temporal,
                f"{annotation.get('value')} {unit or ''}" if annotation.get("value") is not None else None,
                timing or None,
                annotation.get("notes"),
            ) if v)
            rhythm_items.append(value + (f" | {suffix}" if suffix else ""))
        if rhythm.get("notes"):
            rhythm_items.append(str(rhythm["notes"]))
        if not rhythm_items:
            rhythm_items.append("— (not specified)")

        performance_items: list[str] = []
        performance = _obj(char.get("performance"))
        for event in performance.get("events", []):
            event = _obj(event)
            event_text = _render_value(event, index)
            details = [
                f"event={event.get('event_id')}" if event.get("event_id") else None,
                f"actor={event.get('actor_id')}" if event.get("actor_id") else None,
                f"time={_time_summary(event)}" if _time_summary(event) else None,
                f"status={event.get('epistemic_status')}" if event.get("epistemic_status") else None,
                f"expression={_plain(event.get('expression'))}" if event.get("expression") else None,
            ]
            suffix = " | ".join(v for v in details if v)
            performance_items.append(event_text + (f" | {suffix}" if suffix else ""))
        if performance.get("notes"):
            performance_items.append(str(performance["notes"]))
        if not performance_items:
            performance_items.append("— (not specified)")

        structure_items = [
            _render_value(_obj(annotation), index)
            for annotation in char.get("structure", [])
            if isinstance(annotation, dict)
        ]
        info = _obj(char.get("information"))
        if info.get("attributes"):
            structure_items.append("Attributes: " + _plain(info["attributes"]))
        if info.get("notes"):
            structure_items.append("Notes: " + str(info["notes"]))
        if info.get("epistemic_status"):
            structure_items.append("Evidence status: " + str(info["epistemic_status"]))
        plan = _obj(char.get("stroke_plan"))
        strokes = plan.get("strokes", [])
        if strokes:
            structure_items.append(
                "Stroke plan (" + str(plan.get("plan_status", "status unspecified")) + "): " +
                "; ".join(
                    f"{_obj(stroke).get('stroke_index', '?')}. {_obj(stroke).get('stroke_type_concept_id', 'type unspecified')}"
                    for stroke in strokes
                )
            )
        if not structure_items:
            structure_items.append("— (not specified)")
        return {
            "CHARACTER": [identity],
            "RHYTHM": rhythm_items,
            "PERFORMANCE": performance_items,
            "STRUCTURE": structure_items,
        }

    def draw_character_sequence(chars: list[Any], line: dict[str, Any],
                                y: float) -> float:
        """Render one character per column and multiple semantic rows."""
        relations = _obj(line.get("rhythm")).get("relations", [])
        if not chars:
            return draw_wrapped_row("CHARACTER TABLE", "No character occurrences.", y, indent=table_indent)

        for offset in range(0, len(chars), max_chars_per_band):
            band = [_obj(item) for item in chars[offset:offset + max_chars_per_band]]
            columns = [_character_rows(char, offset + i + 1) for i, char in enumerate(band)]
            data_rows: list[tuple[str, list[str]]] = []
            data_rows.append(("CHARACTER", [items["CHARACTER"][0] for items in columns]))
            for domain in ("RHYTHM", "PERFORMANCE", "STRUCTURE"):
                count = max(len(items[domain]) for items in columns)
                for item_no in range(count):
                    label = domain if item_no == 0 else f"{domain} {item_no + 1}"
                    data_rows.append((
                        label,
                        [items[domain][item_no] if item_no < len(items[domain]) else "—"
                         for items in columns],
                    ))

            col_count = len(band)
            table_x = margin + table_indent
            column_width = (usable - table_indent - label_width) / col_count
            if y < bottom + 42:
                y = new_page("HIERARCHICAL SCORE — CONTINUED")
            draw(table_x, y, "CHARACTER-ALIGNED SCORE TABLE — one character occurrence per column", 5.5, "Helvetica")
            y -= 9

            for row_index, (row_label, cells) in enumerate(data_rows):
                font_size = 6.0 if row_index == 0 else 5.0
                max_cell_chars = max(8, int((column_width - 8) / (font_size * 0.58)))
                wrapped = []
                for cell in cells:
                    value = str(cell)
                    wrapped.append([value[i:i + max_cell_chars]
                                    for i in range(0, len(value), max_cell_chars)] or [""])
                row_height = max(18.0, max(len(lines) for lines in wrapped) * (font_size + 2.2) + 7)
                if y - row_height < bottom:
                    y = new_page("HIERARCHICAL SCORE — CHARACTER TABLE CONTINUED")
                    draw(table_x, y, "CHARACTER TABLE CONTINUED — character columns repeated", 5.2, "Helvetica")
                    y -= 9
                    header_h = 24.0
                    pdf.setStrokeColor(colors.grey)
                    pdf.setFillColor(colors.whitesmoke)
                    pdf.rect(table_x, y - header_h, label_width, header_h, fill=1, stroke=1)
                    pdf.setFillColor(colors.black)
                    draw(table_x + 3, y - 10, "CHARACTER", 5.2, "Helvetica")
                    for header_i, header_char in enumerate(band):
                        cell_x = table_x + label_width + header_i * column_width
                        pdf.setStrokeColor(colors.grey)
                        pdf.rect(cell_x, y - header_h, column_width, header_h, fill=0, stroke=1)
                        draw(cell_x + 3, y - 9, header_char.get("glyph", "?"), 8)
                        draw(cell_x + 3, y - 19,
                             f"#{header_char.get('character_index', offset + header_i + 1)}",
                             4.5, "Helvetica")
                    y -= header_h
                x = table_x
                pdf.setStrokeColor(colors.grey)
                pdf.setFillColor(colors.whitesmoke)
                pdf.rect(x, y - row_height, label_width, row_height, fill=1, stroke=1)
                pdf.setFillColor(colors.black)
                draw(x + 3, y - 10, row_label, 5.2, "Helvetica")
                x += label_width
                for cell_lines in wrapped:
                    pdf.setStrokeColor(colors.grey)
                    pdf.rect(x, y - row_height, column_width, row_height, fill=0, stroke=1)
                    for line_index, cell_line in enumerate(cell_lines):
                        draw(x + 3, y - 9 - line_index * (font_size + 2.2),
                             cell_line, font_size)
                    x += column_width
                y -= row_height

        # Relations are explicit links between character occurrences, not
        # additional character columns and never inferred from whitespace.
        for relation in relations:
            relation = _obj(relation)
            detail = (
                f"{relation.get('from_id', '?')} → {relation.get('to_id', '?')} | "
                f"{_plain(relation.get('value'))} {relation.get('unit', '')} | "
                f"{relation.get('temporal_role', 'unspecified')}"
            )
            y = draw_wrapped_row("INTER-CHARACTER RHYTHM", detail, y,
                                 indent=table_indent, font_size=5.2)
        return y

    # Recursive depth-first presentation: PAGE header/metadata, then each
    # LINE row and its CHARACTER row, then the next LINE, then next PAGE.
    for page_no, raw_page in enumerate(pages, 1):
        page = _obj(raw_page)
        page_index = page.get("page_index", page_no)
        if y < bottom + 65:
            y = new_page("HIERARCHICAL SCORE — CONTINUED")
        y = draw_wrapped_row("PAGE", f"{page_index} | {page.get('page_id', 'id unspecified')}",
                             y, indent=8, font_size=8)
        attrs = _obj(_obj(page.get("information")).get("attributes"))
        y = draw_wrapped_row("PAGE LAYOUT",
            f"character direction={attrs.get('character_direction', attrs.get('writing_direction', 'unspecified'))}; "
            f"line order={attrs.get('line_order', 'unspecified')}", y, indent=16)
        page_rows = scope_rows(page)
        if not page_rows:
            y = draw_wrapped_row("PAGE ANNOTATIONS", "No page-level annotations authored.",
                                 y, indent=16)
        for label, detail in page_rows:
            y = draw_wrapped_row(label, detail, y, indent=16)
        lines = page.get("lines", [])
        for line_no, raw_line in enumerate(lines, 1):
            line = _obj(raw_line)
            if y < bottom + 65:
                y = new_page("HIERARCHICAL SCORE — CONTINUED")
            glyphs = "".join(str(_obj(c).get("glyph", "")) for c in line.get("characters", []))
            line_index = line.get("line_index", line_no)
            y = draw_wrapped_row("LINE",
                f"{line_index} | {glyphs}", y, indent=16, font_size=7)
            for label, detail in scope_rows(line):
                y = draw_wrapped_row(label, detail, y, indent=24, font_size=5.5)
            y = draw_character_sequence(line.get("characters", []), line, y)
            # Inter-line timing is a connector between this line and the next,
            # printed here before recursion proceeds to the next line.
            if line_no < len(lines):
                next_line = _obj(lines[line_no])
                for relation in _obj(page.get("rhythm")).get("relations", []):
                    relation = _obj(relation)
                    if (relation.get("from_id") == line.get("line_id")
                            and relation.get("to_id") == next_line.get("line_id")):
                        y = draw_wrapped_row("↕ INTER-LINE RHYTHM / ELAPSE",
                            f"{_plain(relation.get('value'))} {relation.get('unit', '')} | "
                            f"{relation.get('temporal_role', 'unspecified')}",
                            y, indent=24, font_size=5.5)

    pdf.showPage()

    # Registry-backed taxonomy/provenance key; symbols are always paired
    # with readable meanings. A symbol is shown only for an authored concept.
    # Integrated legend: taxonomy concepts own their optional display glyphs.
    y = header("CWSR TAXONOMY KEY / PROVENANCE")
    draw(margin, y, "Semantic concept IDs and definitions are authoritative; glyphs are optional visual forms.", 7)
    y -= 16
    draw(margin, y, f"Schema: {score.get('schema_version')} | Score version: {score.get('score_version')} | Renderer: {RENDERER_VERSION}", 6, "Helvetica")
    y -= 12
    for record in score.get("provenance", []):
        record = _obj(record)
        draw(margin, y, f"Provenance {record.get('provenance_id', 'unspecified')} | {record.get('epistemic_status', 'unknown')} | {record.get('source', 'source unspecified')} | {record.get('description', '')}", 5.5)
        y -= 10
        if y < bottom + 25:
            y = new_page("CWSR TAXONOMY KEY / PROVENANCE")
    for cid, (domain, concept) in used.items():
        if y < bottom + 30:
            y = new_page("CWSR TAXONOMY KEY")
        glyph = _obj(concept.get("symbol")).get("glyph", "[no glyph]")
        draw(margin, y, f"{glyph}  {cid}", 8)
        name = _label(concept, cid)
        definition = _obj(concept.get("definition"))
        definition_text = definition.get("zh") or definition.get("en") or concept.get("description", "")
        draw(margin + 190, y, f"{domain} | {name} | {_plain(definition_text)}", 6)
        y -= 13
    pdf.save()
    return output_path
