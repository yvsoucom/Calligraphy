# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
"""CWSR v1.2.1 human-readable PDF compiler.

The canonical v1.2.1 JSON instance is authoritative. This renderer compiles
three synchronized views and resolves semantic IDs only through the
manifest-pinned WORK/RHYTHM/PERFORMANCE taxonomies.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

RENDERER_VERSION = "1.2.1"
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

    # ONE recursive score view: WORK -> PAGE -> LINE -> CHARACTER ROW.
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
    char_w, gap_w = 48.0, 30.0
    max_chars_per_band = max(1, int((usable + gap_w) // (char_w + gap_w)))

    def draw_character_sequence(chars: list[Any], line: dict[str, Any],
                                y: float) -> float:
        """Render one logical character row, with ordered continuation bands."""
        relations = _obj(line.get("rhythm")).get("relations", [])
        if not chars:
            return draw_wrapped_row("CHARACTERS", "No character occurrences.", y, indent=24)
        for offset in range(0, len(chars), max_chars_per_band):
            band = chars[offset:offset + max_chars_per_band]
            if y < bottom + 70:
                y = new_page("HIERARCHICAL SCORE — CONTINUED")
            x = margin + 24
            pdf.setFillColor(colors.whitesmoke)
            pdf.rect(x, y - 13, usable - 24, 13, fill=1, stroke=0)
            pdf.setFillColor(colors.black)
            draw(x + 3, y - 9, "CHARACTERS — one occurrence per column, source order →", 5.5, "Helvetica")
            y -= 17
            for local_pos, raw_char in enumerate(band):
                char = _obj(raw_char)
                global_pos = offset + local_pos
                pdf.setStrokeColor(colors.grey)
                pdf.rect(x, y - 45, char_w, 45, fill=0, stroke=1)
                draw(x + 3, y - 13, char.get("glyph", "?"), 15)
                draw(x + 3, y - 25,
                     f"#{char.get('character_index', global_pos + 1)}", 5, "Helvetica")
                annotations = _annotations(char)
                if annotations:
                    domain, annotation = annotations[0]
                    draw(x + 3, y - 37, _render_value(annotation, index)[:13], 4.2)
                x += char_w
                if global_pos < len(chars) - 1:
                    current, following = _obj(chars[global_pos]), _obj(chars[global_pos + 1])
                    match = next((_obj(rel) for rel in relations
                        if _obj(rel).get("from_id") == current.get("character_id")
                        and _obj(rel).get("to_id") == following.get("character_id")), None)
                    if match is not None:
                        draw(x + 1, y - 11, "↔", 7)
                        draw(x + 1, y - 22,
                             f"{_plain(match.get('value'))}{match.get('unit', '')}"[:10], 4.1, "Helvetica")
                        draw(x + 1, y - 32,
                             str(match.get("temporal_role", "unspecified"))[:9], 3.8, "Helvetica")
                    else:
                        draw(x + 2, y - 20, "·", 7)
                    x += gap_w
            y -= 52
            # Keep per-character annotations immediately beneath their
            # corresponding logical sequence, before the next line begins.
            for local_pos, raw_char in enumerate(band):
                char = _obj(raw_char)
                details = [(domain, _render_value(item, index))
                           for domain, item in _annotations(char)]
                if details:
                    text = f"{char.get('glyph', '?')} #{char.get('character_index', offset + local_pos + 1)}"
                    text += " | " + " ; ".join(f"{domain}: {value}" for domain, value in details)
                    y = draw_wrapped_row("CHARACTER DETAIL", text, y, indent=24, font_size=5.2)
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
