# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Compile any CWSR JSON score into a hierarchical, stroke-row PDF score (Layer 1 notation authoring).

The compiler preserves the hierarchy:
whole work -> page -> line -> character -> stroke,
with explicit character/line gaps and begin/end events. Missing score data is
shown as unspecified; it is never silently invented.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Iterable

CJK_FONT = "STSong-Light"
SYMBOL_FONT = "CWSR-FreeSerif"
LATIN_FALLBACK_FONT = "CWSR-DejaVuSans"
SYMBOL_FONT_PATH = Path("/usr/share/fonts/truetype/freefont/FreeSerif.ttf")
LATIN_FALLBACK_FONT_PATH = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
SYMBOL_REGISTRY = Path(__file__).resolve().parents[4] / "layer2_notation/notation_system/taxonomy/symbols.json"
DEFAULT_SCORE = Path(
    "layer2_notation/notation_instance/instances/"
    "libai_jingyesi_kaishu_symbolic_score_v0.5.json"
)


def _mapping(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _first(mapping: dict[str, Any], *keys: str, default: Any = None) -> Any:
    for key in keys:
        if key in mapping and mapping[key] is not None:
            return mapping[key]
    return default


def _clean(value: Any) -> str:
    if value is None:
        return "unspecified"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    text = str(value).strip()
    return text if text else "unspecified"


def _compact(mapping: Any, keys: Iterable[str]) -> str:
    obj = _mapping(mapping)
    parts = [f"{key}={_clean(obj[key])}" for key in keys if key in obj and obj[key] is not None]
    return "; ".join(parts) if parts else "unspecified"


def _normalise_lines(score: dict[str, Any]) -> list[dict[str, Any]]:
    """Accept the current systems form and a generic pages/lines form."""
    pages = score.get("pages")
    if isinstance(pages, list) and pages:
        result = []
        for page_index, page_value in enumerate(pages, start=1):
            page = _mapping(page_value)
            lines = page.get("lines", [])
            if not isinstance(lines, list):
                raise ValueError(f"Page {page_index} lines must be a list.")
            for line_index, line_value in enumerate(lines, start=1):
                line = _mapping(line_value)
                result.append({
                    "page_index": page.get("page_index", page_index),
                    "page": page,
                    "line_index": line.get("line_index", line_index),
                    "line": line,
                })
        return result

    systems = score.get("systems")
    if isinstance(systems, list) and systems:
        return [
            {
                "page_index": 1,
                "page": _mapping(score.get("page") or _mapping(score.get("art_whole")).get("page")),
                "line_index": _first(_mapping(line), "line_index", "system_index", default=index),
                "line": _mapping(line),
            }
            for index, line in enumerate(systems, start=1)
        ]

    lines = score.get("lines")
    if isinstance(lines, list) and lines:
        return [
            {
                "page_index": 1,
                "page": _mapping(score.get("page")),
                "line_index": _first(_mapping(line), "line_index", default=index),
                "line": _mapping(line),
            }
            for index, line in enumerate(lines, start=1)
        ]
    raise ValueError("CWSR score must contain a non-empty pages[].lines[], lines[], or systems[] list.")


def _stroke_events(character: dict[str, Any]) -> list[dict[str, Any]]:
    plan = _mapping(character.get("stroke_plan"))
    events = plan.get("stroke_events")
    if not isinstance(events, list) or not events:
        events = character.get("stroke_events")
    if isinstance(events, list) and events:
        return [_mapping(item) for item in events]

    # Preserve a declared count as visibly unverified placeholders. This is a
    # score transcription gap, not an assertion that the count is verified.
    count = plan.get("stroke_count_expected")
    if isinstance(count, int) and count > 0:
        return [
            {
                "stroke_id": f'{character.get("event_id", character.get("glyph", "char"))}_s{n}',
                "sequence_index": n,
                "verification_status": "untranscribed_placeholder",
            }
            for n in range(1, count + 1)
        ]
    return []


def _event(kind: str, level: str, label: str, *, unit: str = "", rhythm: Any = None,
           performance: Any = None, structure: Any = None, evidence: Any = None,
           note: Any = None, status: Any = None, symbols: Any = None) -> dict[str, str]:
    return {
        "kind": kind,
        "level": level,
        "label": label,
        "unit": unit,
        "rhythm": _clean(rhythm),
        "performance": _clean(performance),
        "structure": _clean(structure),
        "evidence": _clean(evidence),
        "status": _clean(status),
        "note": _clean(note),
        "symbols": _clean(symbols),
    }



def _symbol_registry() -> dict[str, dict[str, Any]]:
    """Load the canonical glyph registry; stable IDs remain authoritative."""
    if not SYMBOL_REGISTRY.exists():
        return {}
    payload = json.loads(SYMBOL_REGISTRY.read_text(encoding="utf-8"))
    return {item["id"]: item for item in payload.get("symbols", [])}


LEGACY_SYMBOL_IDS = {
    "RHYTHM.ACCENT": "accent",
    "RHYTHM.CONTINUE": "continuity",
    "RHYTHM.PAUSE": "short_pause",
    "RHYTHM.SUSTAIN": "sustain",
    "COMPOSITION.FLOW": "visual_flow",
    "COMPOSITION.SECTION": "section_boundary",
}


def _decorate_symbolic_events(events: list[dict[str, str]]) -> None:
    """Attach canonical symbol IDs and glyphs to the compiled event stream."""
    registry = _symbol_registry()
    delimiters = {
        "WHOLE_WORK_BEGIN": ["group_open"],
        "WHOLE_WORK_END": ["group_close"],
        "PAGE_BEGIN": ["page_open"],
        "PAGE_END": ["page_close"],
        "LINE_BEGIN": ["line_open"],
        "LINE_END": ["line_close"],
        "CHARACTER_BEGIN": ["character_open"],
        "CHARACTER_END": ["character_close"],
        "STROKE": ["stroke_event"],
        "LINE_CADENCE": ["cadence"],
    }
    for event in events:
        ids = list(delimiters.get(event["kind"], []))
        try:
            authored_ids = json.loads(event.get("symbols", "[]"))
            if isinstance(authored_ids, list):
                ids.extend(symbol_id for symbol_id in authored_ids if isinstance(symbol_id, str))
        except (TypeError, json.JSONDecodeError):
            pass
        source_text = " ".join(
            event.get(key, "") for key in ("rhythm", "performance", "structure")
        )
        for token, symbol_id in LEGACY_SYMBOL_IDS.items():
            if token in source_text and symbol_id not in ids:
                ids.append(symbol_id)

        epistemic = " ".join(
            event.get(key, "") for key in ("evidence", "status", "rhythm", "performance")
        ).lower()
        if event["kind"] == "STROKE" and any(
            marker in epistemic for marker in ("untranscribed", "unverified", "placeholder")
        ):
            ids.append("unverified")
        elif any(marker in epistemic for marker in ('"status":"unspecified"', "unspecified")):
            ids.append("unspecified")
        elif any(marker in epistemic for marker in ('"status":"unknown"', "unknown")):
            ids.append("unknown")

        if event["kind"] in ("CHARACTER_GAP", "LINE_GAP"):
            if "eighth_rest" in source_text or "pause" in source_text:
                if "short_pause" not in ids and "cadence" not in ids:
                    ids.append("short_pause")
            elif "unspecified" not in ids:
                ids.append("unspecified")

        ids = list(dict.fromkeys(ids))
        # Dimension-specific unknown states are displayed in their own score lanes.
        dimension_states: dict[str, str] = {}
        for field, target in (("rhythm", "rhythm"), ("performance", "performance"), ("structure", "structure")):
            raw = event.get(field, "")
            try:
                parsed = json.loads(raw)
            except (TypeError, json.JSONDecodeError):
                parsed = {}
            if isinstance(parsed, dict) and parsed.get("status") in ("unspecified", "unknown"):
                dimension_states[target] = parsed["status"]
            elif raw in ("unspecified", "unknown"):
                dimension_states[target] = raw

        lanes: dict[str, list[str]] = {
            "structure": [], "rhythm": [], "performance": [], "epistemic": []
        }
        for symbol_id in ids:
            item = registry.get(symbol_id)
            if not item:
                continue
            category = item.get("category", "")
            if category == "epistemic":
                lane = "epistemic"
            elif category.startswith("structure") or category == "character_structure":
                lane = "structure"
            elif "rhythm" in category:
                lane = "rhythm"
            elif "performance" in category or category == "expression":
                lane = "performance"
            else:
                lane = "structure"
            lanes[lane].append(item["glyph"])
        for lane, state_id in dimension_states.items():
            state_item = registry.get(state_id)
            if state_item:
                lanes[lane].append(state_item["glyph"])

        # Render numeric musical parameters alongside glyphs, as on a music score.
        try:
            rhythm_data = json.loads(event.get("rhythm", "{}"))
        except (TypeError, json.JSONDecodeError):
            rhythm_data = {}
        if isinstance(rhythm_data, dict):
            profile = rhythm_data.get("profile", {})
            if not isinstance(profile, dict):
                profile = {}
            meter = rhythm_data.get("meter", profile.get("meter"))
            tempo = rhythm_data.get("tempo_bpm_quarter", profile.get("tempo_bpm_quarter", profile.get("tempo_bpm")))
            beats = rhythm_data.get("duration_beats", profile.get("duration_beats"))
            beat_index = rhythm_data.get("beat_index")
            if meter:
                lanes["rhythm"].append(str(meter))
            if tempo:
                tempo_glyph = registry.get("tempo_mark", {}).get("glyph", "♩=")
                lanes["rhythm"].append(f"{tempo_glyph}{tempo}")
            if beats is not None:
                count_glyph = registry.get("beat_count", {}).get("glyph", "×")
                lanes["rhythm"].append(f"{count_glyph}{beats}")
            if beat_index is not None:
                lanes["rhythm"].append(f"@{beat_index}")

        try:
            performance_data = json.loads(event.get("performance", "{}"))
        except (TypeError, json.JSONDecodeError):
            performance_data = {}
        if isinstance(performance_data, dict):
            profile = performance_data.get("profile", {})
            if not isinstance(profile, dict):
                profile = {}
            dynamic = performance_data.get("dynamic", profile.get("dynamic"))
            if dynamic in ("p", "mp", "mf", "f"):
                lanes["performance"].append(dynamic)

        event["symbol_ids"] = ids
        event["structure_notation"] = " ".join(lanes["structure"]) or "—"
        event["rhythm_notation"] = " ".join(lanes["rhythm"]) or "—"
        event["performance_notation"] = " ".join(lanes["performance"]) or "—"
        event["epistemic_notation"] = " ".join(lanes["epistemic"]) or "—"
        event["notation"] = " ".join(
            registry[symbol_id]["glyph"] for symbol_id in ids if symbol_id in registry
        ) or "—"


def build_event_stream(score: dict[str, Any]) -> list[dict[str, str]]:
    """Expand a CWSR score into a nested, ordered event stream."""
    if not isinstance(score, dict):
        raise ValueError("Score root must be a JSON object.")

    work = _mapping(score.get("work"))
    art = _mapping(score.get("art_whole"))
    whole_performance = _mapping(score.get("whole_work_performance"))
    page_default = _mapping(art.get("page") or score.get("page"))
    whole_rhythm = _mapping(art.get("continuous_rhythm"))
    whole_action = _mapping(art.get("performance"))
    lines = _normalise_lines(score)

    events: list[dict[str, str]] = []
    events.append(_event(
        "WHOLE_WORK_BEGIN", "whole_work", "全篇开始 / WHOLE WORK BEGIN",
        unit=_first(work, "title", default=score.get("score_id", "untitled")),
        rhythm=whole_rhythm,
        performance=whole_action or whole_performance,
        structure=_mapping(art.get("artistic_arc")) or _mapping(score.get("structure")),
        evidence=_first(_mapping(art.get("artistic_arc")), "status", default=score.get("status")),
        note=_first(art, "whole_work_quality", default=""),
        status=score.get("status"),
        symbols=_first(art, "notation_symbols", default=[]),
    ))

    page_numbers = list(dict.fromkeys(item["page_index"] for item in lines))
    for page_position, page_number in enumerate(page_numbers):
        page_lines = [item for item in lines if item["page_index"] == page_number]
        page_meta = _mapping(page_lines[0]["page"]) or page_default
        events.append(_event(
            "PAGE_BEGIN", "page", f"章法开始 / PAGE {page_number} BEGIN",
            unit=_first(page_meta, "format", default=_first(_mapping(score.get("layout")), "format")),
            rhythm=_first(page_meta, "rhythm", "page_rhythm", default=_first(art, "page_rhythm")),
            performance=_first(page_meta, "performance", "page_performance", default=_first(art, "page_performance")),
            structure=_first(page_meta, "composition", "structure", default=score.get("layout")),
            evidence=_first(page_meta, "evidence_status", "status", default=score.get("status")),
            note=_first(page_meta, "white_space", "symbolic_description", default=_first(_mapping(score.get("layout")), "symbolic_description")),
            symbols=_first(page_meta, "notation_symbols", default=[]),
        ))

        for line_position, item in enumerate(page_lines):
            line = item["line"]
            line_number = item["line_index"]
            line_text = _first(line, "text", "content", default="")
            line_rhythm = _first(line, "rhythm", "symbolic_line")
            line_performance = _first(line, "performance", "performance_plan")
            events.append(_event(
                "LINE_BEGIN", "line", f"行气开始 / LINE {line_number} BEGIN",
                unit=line_text,
                rhythm=_first(line, "rhythm", "tempo_profile", "phrase_duration_beats"),
                performance=line_performance,
                structure=_first(line, "structure", "symbolic_line"),
                evidence=_first(line, "evidence_status", "source_status"),
                note=_first(line, "intention", "cadence"),
                status=line.get("status"),
                symbols=_first(line, "notation_symbols", default=[]),
            ))

            characters = line.get("characters", [])
            if not isinstance(characters, list):
                raise ValueError(f"Line {line_number} characters must be a list.")
            glyphs: list[str] = []
            for char_position, char_value in enumerate(characters):
                character = _mapping(char_value)
                glyph = _first(character, "glyph", "character", "text")
                if not isinstance(glyph, str) or len(glyph) != 1:
                    raise ValueError(
                        f"Line {line_number}, character {char_position + 1} must have one glyph."
                    )
                glyphs.append(glyph)
                char_index = _first(character, "global_character_index", "character_index", default=char_position + 1)
                char_rhythm = _first(character, "rhythm", "rhythmic_value")
                char_performance = _first(character, "performance", "performance_plan")
                events.append(_event(
                    "CHARACTER_BEGIN", "character", f"字开始 / CHARACTER {char_index} BEGIN",
                    unit=glyph,
                    rhythm={
                        "profile": char_rhythm,
                        "beat_index": _first(character, "beat_index"),
                        "duration_beats": _first(character, "duration_beats"),
                        "rhythmic_value": _first(character, "rhythmic_value"),
                    },
                    performance={
                        "profile": char_performance,
                        "dynamic": _first(character, "dynamic"),
                    },
                    structure=_first(character, "symbolic_character", "structure", "composition"),
                    evidence=_first(character, "evidence_status", "verification_status", default=_mapping(character.get("symbolic_character")).get("evidence_token")),
                    note=_first(character, "analysis_comment", default=_mapping(character.get("structure")).get("analysis_comment")),
                    status=_first(character, "structure_annotation_status", "status"),
                    symbols=_first(character, "notation_symbols", default=[]),
                ))

                strokes = _stroke_events(character)
                for stroke_position, stroke in enumerate(strokes, start=1):
                    symbolic = _mapping(stroke.get("symbolic_stroke"))
                    stroke_number = _first(stroke, "sequence_index", "stroke_index", default=stroke_position)
                    stroke_label = _first(stroke, "stroke_family", "stroke_type", "family", default="stroke type untranscribed")
                    stroke_variant = _first(stroke, "stroke_variant", "variant")
                    stroke_tokens = _compact(symbolic, (
                        "family_token", "variant_token", "method_tokens",
                        "pressure_token", "ink_token", "evidence_token",
                    ))
                    stroke_performance = _compact(stroke, (
                        "entry", "direction", "pressure_intention", "pace",
                        "turns", "ending", "ink_state", "method",
                    ))
                    events.append(_event(
                        "STROKE", "stroke", f"笔画 / STROKE {stroke_number}",
                        unit=f'{stroke_label}; variant={_clean(stroke_variant)}',
                        rhythm=_first(stroke, "rhythm", default=_compact(stroke, ("duration_beats", "rhythmic_value", "pace", "tempo"))),
                        performance=_first(stroke, "performance", default=stroke_performance),
                        structure=stroke_tokens,
                        evidence=_first(stroke, "verification_status", "evidence_status", default=symbolic.get("evidence_token")),
                        note=_first(stroke, "note", "description"),
                        status=_first(stroke, "verification_status", "status"),
                        symbols=_first(stroke, "notation_symbols", default=[]),
                    ))

                events.append(_event(
                    "CHARACTER_END", "character", f"字结束 / CHARACTER {char_index} END",
                    unit=glyph,
                    rhythm=_first(character, "ending_rhythm", default=_mapping(character.get("rhythm")).get("pause_after")),
                    performance=_first(character, "ending_performance", default=_mapping(character.get("performance")).get("ending")),
                    structure=_first(character, "closing_structure"),
                    evidence=_first(character, "evidence_status", "verification_status"),
                    note=_first(character, "ending_note"),
                ))

                if char_position < len(characters) - 1:
                    gap = _mapping(_first(character, "gap_after", "inter_character_gap", default={}))
                    char_rhythm_obj = _mapping(character.get("rhythm"))
                    gap_rhythm = _first(gap, "rhythm", "duration", "pause", default=_first(char_rhythm_obj, "pause_type", "pause_after"))
                    gap_performance = _first(gap, "performance", "gesture", default=_first(character, "gap_performance"))
                    gap_structure = _first(gap, "spacing", "visual_relation", default=_first(character, "spacing_after"))
                    events.append(_event(
                        "CHARACTER_GAP", "line", f"字间留白 / GAP AFTER {glyph}",
                        unit=f'{glyph} -> { _first(_mapping(characters[char_position + 1]), "glyph", "character", default="?") }',
                        rhythm=gap_rhythm,
                        performance=gap_performance,
                        structure=gap_structure,
                        evidence=_first(gap, "evidence", "evidence_status"),
                        note=_first(gap, "note", "description", default="Inter-character interval; unspecified values remain open."),
                        status=_first(gap, "status"),
                        symbols=_first(gap, "notation_symbols", default=[]),
                    ))

            declared_text = _first(line, "text", "content")
            if declared_text:
                expected = "".join(ch for ch in str(declared_text) if not ch.isspace() and ch not in "，。！？；：、,.!?;:")
                if "".join(glyphs) != expected:
                    raise ValueError(
                        f"Line {line_number} character sequence does not match its declared text."
                    )

            cadence = _mapping(line.get("cadence_event"))
            if cadence:
                events.append(_event(
                    "LINE_CADENCE", "line", "行末节奏 / LINE CADENCE",
                    unit=_first(cadence, "notation", "event_id"),
                    rhythm=_compact(cadence, ("start_beat", "duration_beats", "notation")),
                    performance=_first(cadence, "instruction"),
                    evidence=_first(cadence, "evidence", "evidence_status"),
                    note=_first(cadence, "instruction"),
                    symbols=["cadence"],
                ))
            events.append(_event(
                "LINE_END", "line", f"行气结束 / LINE {line_number} END",
                unit=line_text,
                rhythm=_first(line, "ending_rhythm", "cadence"),
                performance=_first(line, "ending_performance"),
                structure=_first(line, "ending_structure"),
                evidence=_first(line, "evidence_status", "source_status"),
                note=_first(line, "ending_note", "cadence"),
            ))

            if line_position < len(page_lines) - 1:
                next_line = page_lines[line_position + 1]["line"]
                page_gap = _mapping(_first(line, "gap_after", "inter_line_gap", default={}))
                events.append(_event(
                    "LINE_GAP", "page", f"行间布白 / GAP AFTER LINE {line_number}",
                    unit=f'line {line_number} -> line {page_lines[line_position + 1]["line_index"]}',
                    rhythm=_first(page_gap, "rhythm", "duration", "pause"),
                    performance=_first(page_gap, "performance", "gesture"),
                    structure=_first(page_gap, "spacing", "visual_relation", default=_first(line, "spacing_after")),
                    evidence=_first(page_gap, "evidence", "evidence_status"),
                    note=_first(page_gap, "note", "description", default="Inter-line interval; unspecified values remain open."),
                    status=_first(page_gap, "status"),
                    symbols=_first(page_gap, "notation_symbols", default=[]),
                ))

        events.append(_event(
            "PAGE_END", "page", f"章法结束 / PAGE {page_number} END",
            rhythm=_first(page_meta, "ending_rhythm"),
            performance=_first(page_meta, "ending_performance"),
            structure=_first(page_meta, "ending_structure"),
            evidence=_first(page_meta, "evidence_status", "status"),
            note=_first(page_meta, "ending_note"),
        ))

    events.append(_event(
        "WHOLE_WORK_END", "whole_work", "全篇结束 / WHOLE WORK END",
        rhythm=_first(whole_performance, "ending_rhythm", default=_first(whole_rhythm, "final_release")),
        performance=_first(whole_performance, "ending_performance", default=_first(whole_action, "ending")),
        structure=_first(art, "whole_work_quality", "artistic_arc"),
        evidence=_first(art, "artistic_arc"),
        note=_first(whole_performance, "end_condition", default=_first(whole_rhythm, "final_release")),
    ))
    _decorate_symbolic_events(events)
    return events


def _register_render_fonts(pdfmetrics: Any, UnicodeCIDFont: Any, TTFont: Any) -> None:
    """Register CJK and Unicode-symbol fonts when available in the runtime."""
    try:
        pdfmetrics.getFont(CJK_FONT)
    except KeyError:
        pdfmetrics.registerFont(UnicodeCIDFont(CJK_FONT))

    for font_name, font_path in (
        (SYMBOL_FONT, SYMBOL_FONT_PATH),
        (LATIN_FALLBACK_FONT, LATIN_FALLBACK_FONT_PATH),
    ):
        if not font_path.exists():
            continue
        try:
            pdfmetrics.getFont(font_name)
        except KeyError:
            pdfmetrics.registerFont(TTFont(font_name, str(font_path)))


def _is_cjk_character(character: str) -> bool:
    codepoint = ord(character)
    return (0x2E80 <= codepoint <= 0x9FFF or 0xF900 <= codepoint <= 0xFAFF
            or 0x20000 <= codepoint <= 0x3134F or 0x3000 <= codepoint <= 0x303F)


def _font_for_character(character: str, pdfmetrics: Any) -> str:
    """Choose a font with coverage for this character instead of emitting tofu."""
    if _is_cjk_character(character):
        return CJK_FONT
    for font_name in (SYMBOL_FONT, LATIN_FALLBACK_FONT):
        try:
            font = pdfmetrics.getFont(font_name)
            if ord(character) in font.face.charToGlyph:
                return font_name
        except (KeyError, AttributeError):
            continue
    return "Helvetica"


def _draw_mixed_text(pdf: Any, x: float, y: float, value: str, size: float, pdfmetrics: Any) -> None:
    """Draw mixed CJK, Latin and notation glyphs with coverage-aware fonts."""
    runs: list[tuple[str, str]] = []
    for character in str(value):
        font_name = _font_for_character(character, pdfmetrics)
        if runs and runs[-1][0] == font_name:
            runs[-1] = (font_name, runs[-1][1] + character)
        else:
            runs.append((font_name, character))
    cursor = x
    for font_name, run in runs:
        pdf.setFont(font_name, size)
        pdf.drawString(cursor, y, run)
        cursor += pdfmetrics.stringWidth(run, font_name, size)


def render_pdf(score_path: Path, output_path: Path) -> Path:
    """Render a multi-page hierarchical score; one row per stroke event."""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.pdfgen import canvas
    except ImportError as exc:
        raise RuntimeError("PDF generation requires ReportLab: pip install reportlab") from exc

    score = json.loads(score_path.read_text(encoding="utf-8"))
    events = build_event_stream(score)
    work = _mapping(score.get("work"))
    title = _first(work, "title", default=score.get("score_id", "CWSR score"))
    script = _first(_mapping(score.get("script")), "name_zh", "id", default="unspecified")
    score_version = _first(score, "score_version", "schema_version", default="unspecified")
    notation_version = _first(_mapping(score.get("notation")), "system_version", default="unspecified")

    pdfmetrics.registerFont(UnicodeCIDFont(CJK_FONT))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    page_size = landscape(A4)
    page_width, page_height = page_size
    pdf = canvas.Canvas(str(output_path), pagesize=page_size)
    pdf.setTitle(f"{title} — CWSR hierarchical score {score_version}")
    pdf.setAuthor("Lican Huang")
    pdf.setSubject("Generic CWSR hierarchical calligraphy performance score")

    margin = 28
    header_height = 66
    columns = [
        ("#", 28),
        ("Scope", 50),
        ("Structure", 100),
        ("Rhythm", 100),
        ("Performance", 100),
        ("Unit / event", 220),
        ("Evidence", page_width - 2 * margin - 598),
    ]
    x_positions = [margin]
    for _, width in columns:
        x_positions.append(x_positions[-1] + width)
    bottom = 34

    def draw_header(page_number: int) -> float:
        _draw_mixed_text(pdf, margin, page_height - 27, f"{title}  |  CWSR", 13, pdfmetrics)
        _draw_mixed_text(pdf, margin, page_height - 42,
                         f"Script: {script} | Score: {score_version} | Notation: {notation_version} | Page {page_number}",
                         7, pdfmetrics)
        _draw_mixed_text(pdf, margin, page_height - 53,
                         "⟦WORK⟧  【PAGE】  〈LINE〉  ⟨CHARACTER⟩  •STROKE   — UNSPECIFIED   ? UNKNOWN   ※ UNVERIFIED",
                         7, pdfmetrics)
        pdf.setStrokeColor(colors.grey)
        pdf.line(margin, page_height - 60, page_width - margin, page_height - 60)
        top = page_height - header_height - 8
        pdf.setFillColor(colors.whitesmoke)
        pdf.rect(margin, top - 16, page_width - 2 * margin, 16, fill=1, stroke=0)
        pdf.setFillColor(colors.black)
        pdf.setFont("Helvetica", 7)
        for index, (label, _) in enumerate(columns):
            pdf.drawString(x_positions[index] + 2, top - 11, label)
        return top - 18

    def wrap_cell(value: str, width: float) -> list[str]:
        max_chars = max(8, int((width - 5) / 3.7))
        text = str(value).replace("\\n", " ").strip()
        if not text:
            return [""]
        return [text[index:index + max_chars] for index in range(0, len(text), max_chars)]

    def prepare_row(event: dict[str, str], sequence: int) -> tuple[list[list[str]], float]:
        values = [
            str(sequence),
            event["level"],
            event.get("structure_notation", "—"),
            event.get("rhythm_notation", "—"),
            event.get("performance_notation", "—"),
            event["unit"] if event["unit"] != "unspecified" else event["kind"],
            " | ".join(
                part for part in (event["evidence"], event["status"])
                if part not in ("", "unspecified")
            ),
        ]
        wrapped = [wrap_cell(value, columns[index][1]) for index, value in enumerate(values)]
        height = max(18, max(len(lines) for lines in wrapped) * 8 + 7)
        return wrapped, height

    def draw_row(event: dict[str, str], wrapped: list[list[str]], height: float, y_pos: float) -> None:
        kind = event["kind"]
        if kind.endswith("_BEGIN") or kind.endswith("_END"):
            pdf.setFillColor(colors.Color(0.90, 0.93, 0.97))
        elif kind.endswith("_GAP") or kind == "LINE_CADENCE":
            pdf.setFillColor(colors.Color(0.96, 0.95, 0.88))
        elif kind == "STROKE":
            pdf.setFillColor(colors.white)
        else:
            pdf.setFillColor(colors.whitesmoke)
        pdf.rect(margin, y_pos - height + 2, page_width - 2 * margin, height, fill=1, stroke=0)
        pdf.setFillColor(colors.black)
        pdf.setFont(CJK_FONT, 6.2)
        for index, cell_lines in enumerate(wrapped):
            for line_index, line_text in enumerate(cell_lines):
                pdf.drawString(x_positions[index] + 2, y_pos - 9 - line_index * 8, line_text)
        pdf.setStrokeColor(colors.lightgrey)
        pdf.line(margin, y_pos - height + 2, page_width - margin, y_pos - height + 2)

    page_number = 1
    y = draw_header(page_number)
    for sequence, event in enumerate(events, start=1):
        wrapped, row_height = prepare_row(event, sequence)
        if y - row_height < bottom:
            pdf.showPage()
            page_number += 1
            y = draw_header(page_number)
        draw_row(event, wrapped, row_height, y)
        y -= row_height

    # Compact legend page: prose explains stable glyphs; the score body is symbolic.
    pdf.showPage()
    page_number += 1
    y = draw_header(page_number)
    _draw_mixed_text(pdf, margin, y - 4, "CWSR SYMBOL KEY", 11, pdfmetrics)
    y -= 28
    legend_ids = [
        "group_open", "group_close", "page_open", "page_close",
        "line_open", "line_close", "character_open", "character_close",
        "stroke_event", "accent", "beat", "short_pause", "long_pause",
        "continuity", "lift", "press", "accelerate", "decelerate",
        "sustain", "cadence", "visual_flow", "section_boundary", "components",
        "left_right", "top_bottom", "single_component", "semi_surrounding",
        "tempo_mark", "dynamic_p", "dynamic_mp", "dynamic_mf", "dynamic_f", "beat_count",
        "unspecified", "unknown", "unverified",
    ]
    registry = _symbol_registry()
    for symbol_id in legend_ids:
        item = registry.get(symbol_id)
        if not item:
            continue
        glyph = item["glyph"]
        meaning = item.get("meaning_zh", "") + " / " + item.get("meaning_en", "")
        _draw_mixed_text(pdf, margin + 8, y, glyph, 10, pdfmetrics)
        _draw_mixed_text(pdf, margin + 48, y, f"{symbol_id}: {meaning}", 7, pdfmetrics)
        y -= 15
        if y < bottom + 20:
            pdf.showPage()
            page_number += 1
            y = draw_header(page_number)
    pdf.save()
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", type=Path, required=True, help="Any CWSR score JSON file.")
    parser.add_argument("--output", type=Path, required=True, help="Destination PDF path.")
    args = parser.parse_args()
    result = render_pdf(args.score, args.output)
    print(result)


if __name__ == "__main__":
    main()
