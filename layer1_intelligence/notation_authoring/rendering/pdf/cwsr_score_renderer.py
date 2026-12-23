# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Schema-version dispatcher for CWSR human-readable PDF rendering.

CWSR v1.2.1 is rendered by the dedicated single-view recursive compiler:
WORK -> PAGE -> LINE -> character-aligned multi-row table. Each character
occurrence occupies one column; CHARACTER, RHYTHM, PERFORMANCE and STRUCTURE
rows align beneath it. Older schema paths are retained for historical inputs.
Missing score data is shown as unspecified, never silently invented.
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
SYMBOL_REGISTRY = Path(__file__).resolve().parents[4] / "layer2_notation/notation_system/taxonomy/legacy/cwsr-symbol-registry-v0.4.0.json"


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
    """Load the archived registry only for pre-v1.2.1 compatibility scores."""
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





def _symbol_registry_payload() -> dict[str, Any]:
    if not SYMBOL_REGISTRY.exists():
        raise FileNotFoundError(f"CWSR symbol registry not found: {SYMBOL_REGISTRY}")
    payload = json.loads(SYMBOL_REGISTRY.read_text(encoding="utf-8"))
    if not isinstance(payload.get("symbols"), list):
        raise ValueError("CWSR symbol registry must contain a symbols list.")
    return payload


def _symbol_glyphs(annotation: Any, registry: dict[str, dict[str, Any]], pdfmetrics: Any = None) -> str:
    """Render only explicitly authored semantic IDs; never infer meaning from prose.

    If a configured font lacks a glyph, render its stable ID as a readable fallback.
    """
    if isinstance(annotation, dict):
        ids = annotation.get("ids", annotation.get("symbols", []))
    else:
        ids = annotation
    if not isinstance(ids, list):
        return ""
    glyphs = []
    for symbol_id in ids:
        if isinstance(symbol_id, str) and symbol_id in registry:
            glyph = registry[symbol_id]["glyph"]
            if pdfmetrics is not None and any(
                _font_for_character(char, pdfmetrics) == "Helvetica" for char in glyph
            ):
                glyph = f"[{symbol_id}]"
            glyphs.append(glyph)
    return " ".join(glyphs)


def _used_symbol_ids(score: dict[str, Any], registry: dict[str, dict[str, Any]]) -> list[str]:
    """Collect explicitly authored IDs plus the mandatory hierarchy delimiters."""
    used = {"group_open", "group_close", "page_open", "page_close",
            "line_open", "line_close", "character_open", "character_close"}
    def visit(value: Any) -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                if key in ("notation_symbols", "symbol_ids", "symbols"):
                    values = child if isinstance(child, list) else []
                    used.update(item for item in values if isinstance(item, str) and item in registry)
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)
    visit(score)
    return [symbol_id for symbol_id in registry if symbol_id in used]


def _normalise_human_score(score: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Return work/page metadata and normalized line records for current and legacy scores."""
    work = _mapping(score.get("work"))
    art = _mapping(score.get("art_whole"))
    descriptive = _mapping(score.get("descriptive"))
    beginning = _mapping(descriptive.get("Beginning"))
    title = _first(work, "title", default=_first(beginning, "title", default=score.get("score_id", "CWSR score")))
    page_records: list[dict[str, Any]] = []

    if isinstance(score.get("pages"), list) and score["pages"]:
        for page_index, raw_page in enumerate(score["pages"], 1):
            page = _mapping(raw_page)
            page_records.append({
                "page_number": _first(page, "page_index", "page_number", default=page_index),
                "page": page,
                "lines": [_mapping(line) for line in page.get("lines", [])],
            })
    elif isinstance(score.get("systems"), list) and score["systems"]:
        page = _mapping(score.get("page")) or _mapping(_mapping(score.get("performance_hierarchy")).get("page"))
        page_records.append({
            "page_number": 1,
            "page": page,
            "lines": [_mapping(line) for line in score["systems"]],
        })
    elif isinstance(score.get("lines"), list) and score["lines"]:
        page_records.append({
            "page_number": 1, "page": _mapping(score.get("page")),
            "lines": [_mapping(line) for line in score["lines"]],
        })
    elif isinstance(score.get("paragraph"), list) and isinstance(score.get("lines"), list):
        # Reserved for legacy paragraph/lines scores; handled by the lines branch above.
        pass
    else:
        raise ValueError("Human score needs pages[].lines[], systems[], or lines[].")

    normalized = []
    for page_record in page_records:
        lines = []
        for line_index, raw_line in enumerate(page_record["lines"], 1):
            line = _mapping(raw_line)
            raw_characters = line.get("characters")
            if not isinstance(raw_characters, list):
                raw_characters = line.get("sequence", [])
            characters = []
            for item in raw_characters:
                item = _mapping(item)
                if item.get("type") == "interval" or item.get("type") in ("gap", "rest"):
                    characters.append({"_event_type": "gap", **item})
                    continue
                glyph = _first(item, "glyph", "character", "text")
                if isinstance(glyph, str) and len(glyph) == 1:
                    characters.append({
                        **item, "glyph": glyph,
                        "_structure": _first(item, "symbolic_character", "structure", "Structure", "composition"),
                        "_rhythm": _first(item, "rhythm", "rhythmic_value", default=item.get("duration_beats")),
                        "_performance": _first(item, "performance", "performance_plan", default=item.get("hint")),
                        "_stroke_count": len(item.get("stroke_events", item.get("strokes", [])))
                            if isinstance(item.get("stroke_events", item.get("strokes", [])), list) else None,
                    })
            if not characters and isinstance(line.get("text"), str):
                characters = [{"glyph": glyph} for glyph in line["text"] if not glyph.isspace()]
            lines.append({
                "line_number": _first(line, "line_index", "line_number", "system_index", default=line_index),
                "line": line,
                "characters": characters,
            })
        normalized.append({**page_record, "lines": lines})
    metadata = {
        "title": title,
        "script": _first(_mapping(score.get("script")), "name_zh", "id", default=_first(beginning, "category", default="unspecified")),
        "score_version": _first(score, "score_version", "schema_version", default="legacy"),
        "work": work,
        "art": art,
        "layout": _mapping(score.get("layout")) or _mapping(art.get("layout")),
        "whole_rhythm": _first(_mapping(art.get("continuous_rhythm")), "profile", default=art.get("rhythm")),
        "whole_performance": _first(art, "performance", default=score.get("whole_work_performance")),
    }
    return metadata, normalized


def _display(value: Any) -> str:
    if value is None or value == "":
        return "unspecified"
    if isinstance(value, dict):
        # Keep human score compact while retaining authored fields.
        return "; ".join(f"{key}: {_clean(item)}" for key, item in value.items())
    if isinstance(value, list):
        return "; ".join(_display(item) for item in value)
    return str(value)


def render_pdf(score_path: Path, output_path: Path) -> Path:
    """Dispatch a CWSR score to its schema-specific PDF renderer.

    v1.2.1 uses one recursive view with one character per column and multiple
    aligned semantic rows. Pre-v1.2.1 inputs retain their historical layout.
    """
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape, portrait
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.pdfgen import canvas
    except ImportError as exc:
        raise RuntimeError("PDF generation requires ReportLab: pip install reportlab") from exc

    score = json.loads(score_path.read_text(encoding="utf-8"))
    if score.get("schema_version") == "1.2.1":
        from layer1_intelligence.notation_authoring.rendering.pdf.cwsr_score_renderer_v1_2_1 import (
            render_score as render_v1_2_score,
        )
        return render_v1_2_score(score, output_path)

    if score.get("schema_version") == "1.0.0":
        # Forward-only v1 instances use concept-owned symbols and never load
        # the legacy standalone registry below.
        from layer1_intelligence.notation_authoring.rendering.pdf.legacy.cwsr_score_renderer_v1 import (
            render_score as render_v1_score,
        )
        return render_v1_score(score, output_path)

    metadata, pages = _normalise_human_score(score)
    title = metadata["title"]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    _register_render_fonts(pdfmetrics, UnicodeCIDFont, TTFont)
    registry_payload = _symbol_registry_payload()
    registry = {item["id"]: item for item in registry_payload["symbols"]}
    used_symbol_ids = _used_symbol_ids(score, registry)
    page_size = landscape(A4)
    width, height = page_size
    pdf = canvas.Canvas(str(output_path), pagesize=page_size)
    pdf.setTitle(f"{title} — CWSR human score {metadata['score_version']}")
    pdf.setAuthor("Lican Huang")
    pdf.setSubject(f"CWSR page overview, line score, character detail and symbol registry {registry_payload.get('registry_version', 'unknown')}")

    margin = 34
    bottom = 38

    def text(x: float, y: float, value: Any, size: float = 8, font: str = CJK_FONT) -> None:
        _draw_mixed_text(pdf, x, y, _display(value)[:180], size, pdfmetrics)

    def header(view: str, page_label: str = "") -> float:
        text(margin, height - 27, f"{title}  |  {metadata['script']}  |  CWSR", 13)
        text(margin, height - 42,
             f"Score {metadata['score_version']}  |  {view}  |  {page_label}", 7)
        pdf.setStrokeColor(colors.grey)
        pdf.line(margin, height - 51, width - margin, height - 51)
        return height - 70

    def next_page(view: str, label: str = "") -> float:
        pdf.showPage()
        return header(view, label)

    # VIEW A: page-level Zhangfa and spatial overview.
    for page in pages:
        page_meta = _mapping(page["page"])
        y = header("A — PAGE / ZHANGFA OVERVIEW", f"Source page {page['page_number']}")
        text(margin, y, "Zhangfa / composition:", 9)
        y -= 14
        text(margin + 8, y, _first(page_meta, "zhangfa", "composition", "structure",
                                  default=_first(metadata["layout"], "symbolic_description", "composition",
                                                 default=page_meta)), 8)
        y -= 14
        text(margin + 8, y, f"Direction: {_first(page_meta, 'character_direction', 'writing_direction', default=_first(metadata['layout'], 'direction', default='unspecified'))}; "
                            f"line order: {_first(page_meta, 'line_order', 'line_direction', default=_first(metadata['layout'], 'line_direction', default='unspecified'))}", 7)
        y -= 14
        text(margin + 8, y, f"Page rhythm: {_first(page_meta, 'rhythm', 'page_rhythm', default='unspecified')}", 7)
        y -= 12
        text(margin + 8, y, f"Page performance: {_first(page_meta, 'performance', 'page_performance', default='unspecified')}", 7)
        page_symbols = _symbol_glyphs(page_meta.get("notation_symbols", []), registry, pdfmetrics)
        if page_symbols:
            y -= 11
            text(margin + 8, y, f"Notation: {page_symbols}", 11)
        legacy_zhangfa = [_mapping(item["line"].get("Zhangfa")) for item in page["lines"] if item["line"].get("Zhangfa")]
        if legacy_zhangfa and not page_meta:
            y -= 12
            text(margin + 8, y, f"Legacy Zhangfa (stored on lines): {_display(legacy_zhangfa[0])}", 7)
        y -= 22

        # Traditional vertical layout is drawn right-to-left only when declared.
        direction = str(_first(page_meta, "line_order", "line_direction",
                                default=_first(metadata["layout"], "line_direction", default=""))).lower()
        vertical = str(_first(page_meta, "character_direction", "writing_direction",
                              default=_first(metadata["layout"], "direction", default=""))).lower()
        is_vertical = "vertical" in vertical or "top-to-bottom" in vertical or "top_to_bottom" in vertical
        line_records = page["lines"]
        available_height = max(100, y - bottom - 12)
        cell = min(38, available_height / max(1, max((len(line["characters"]) for line in line_records), default=1)))
        col_gap = 54
        x_right = width - margin - 28
        for line_pos, line_record in enumerate(line_records):
            x = x_right - line_pos * col_gap if ("right-to-left" in direction or "right_to_left" in direction) else margin + 20 + line_pos * col_gap
            line = line_record["line"]
            text(x - 6, y, f"L{line_record['line_number']}", 7)
            for char_pos, char in enumerate(line_record["characters"]):
                if char.get("_event_type") == "gap":
                    continue
                cy = y - 18 - char_pos * cell if is_vertical else y - 18
                if cy < bottom:
                    break
                pdf.setStrokeColor(colors.lightgrey)
                pdf.roundRect(x - 8, cy - 5, 30, 30, 3, stroke=1, fill=0)
                text(x, cy + 4, char["glyph"], 16)
            if not is_vertical:
                text(x, y - 46, "".join(c.get("glyph", "") for c in line_record["characters"] if c.get("_event_type") != "gap"), 10)
        if not line_records:
            text(margin, y, "No line records.", 8)
        pdf.showPage()

    # VIEW B: multi-character line score, with character rhythm/performance and rests.
    y = header("B — MULTI-CHARACTER LINE SCORE")
    for page in pages:
        for line_record in page["lines"]:
            line = line_record["line"]
            line_label = f"Page {page['page_number']} / Line {line_record['line_number']}"
            if y < bottom + 100:
                y = next_page("B — MULTI-CHARACTER LINE SCORE")
            text(margin, y, line_label, 10)
            y -= 14
            line_zhangfa = _mapping(line.get("Zhangfa"))
            text(margin + 8, y, f"Line rhythm: {_first(line, 'rhythm', 'tempo_profile', 'rhythm_beats', default=_first(line_zhangfa, 'rhythm_beats', default='unspecified'))}", 7)
            y -= 11
            text(margin + 8, y, f"Line performance: {_first(line, 'performance', 'performance_plan', 'gesture', default=_first(line_zhangfa, 'gesture', default='unspecified'))}", 7)
            line_symbols = _symbol_glyphs(line.get("notation_symbols", []), registry, pdfmetrics)
            if line_symbols:
                y -= 11
                text(margin + 8, y, f"Notation: {line_symbols}", 11)
            y -= 20
            x = margin + 10
            for char in line_record["characters"]:
                if char.get("_event_type") == "gap":
                    gap_label = f"REST / GAP  rhythm={_first(char, 'rhythm', default='unspecified')}"
                    text(x, y, gap_label, 6)
                    x += min(100, 35 + len(gap_label) * 2)
                    continue
                if x > width - margin - 90:
                    y -= 64
                    x = margin + 10
                pdf.setStrokeColor(colors.lightgrey)
                pdf.roundRect(x, y - 20, 72, 61, 3, stroke=1, fill=0)
                text(x + 7, y + 20, char["glyph"], 17)
                text(x + 5, y + 7, f"R: {_first(char, '_rhythm', 'rhythm', default='unspecified')}", 5)
                text(x + 5, y - 1, f"P: {_first(char, '_performance', 'performance', default='unspecified')}", 5)
                char_symbols = _symbol_glyphs(char.get("notation_symbols", []), registry, pdfmetrics)
                if char_symbols:
                    text(x + 5, y - 14, char_symbols, 9)
                x += 82
            y -= 65
            text(margin + 8, y, f"Cadence / ending: {_first(line, 'cadence', 'ending_rhythm', default='unspecified')}", 7)
            y -= 24
    pdf.showPage()

    # VIEW C: one character occurrence per primary row.
    y = header("C — CHARACTER DETAIL (ONE CHARACTER PER ROW)")
    columns = [
        ("Page / Line / Pos", 82), ("Character", 48), ("Structure / components", 190),
        ("Rhythm", 125), ("Performance", 150), ("Stroke notes", 100), ("Evidence / status", width - 2 * margin - 695),
    ]
    xs = [margin]
    for _, col_width in columns:
        xs.append(xs[-1] + col_width)

    def draw_table_header() -> None:
        nonlocal y
        pdf.setFillColor(colors.whitesmoke)
        pdf.rect(margin, y - 16, width - 2 * margin, 16, fill=1, stroke=0)
        pdf.setFillColor(colors.black)
        for idx, (label, _) in enumerate(columns):
            text(xs[idx] + 2, y - 11, label, 6, "Helvetica")
        y -= 20

    draw_table_header()
    occurrence = 0
    for page in pages:
        for line_record in page["lines"]:
            for position, char in enumerate(line_record["characters"], 1):
                if char.get("_event_type") == "gap":
                    continue
                occurrence += 1
                if y < bottom + 25:
                    y = next_page("C — CHARACTER DETAIL (ONE CHARACTER PER ROW)")
                    draw_table_header()
                line = line_record["line"]
                structure = _first(char, "_structure", "Structure", "composition", "hint", default="unspecified")
                rhythm = _first(char, "_rhythm", "rhythm", "duration_beats", default="unspecified")
                performance = _first(char, "_performance", "performance", "hint", default="unspecified")
                strokes = char.get("stroke_events", char.get("strokes", []))
                stroke_note = f"{len(strokes)} annotated" if isinstance(strokes, list) and strokes else "unspecified"
                status = _first(char, "evidence_status", "verification_status", "status", default="unspecified")
                values = [
                    f"{page['page_number']} / {line_record['line_number']} / {position}",
                    char["glyph"] + "  " + _symbol_glyphs(char.get("notation_symbols", []), registry),
                    structure, rhythm, performance, stroke_note, status,
                ]
                rendered = [_display(value) for value in values]
                # Wrap cells by approximate character width; row height follows the tallest cell.
                wrapped = []
                for idx, value in enumerate(rendered):
                    max_chars = max(8, int((columns[idx][1] - 6) / 4.0))
                    wrapped.append([value[i:i + max_chars] for i in range(0, len(value), max_chars)] or [""])
                row_height = max(24, max(len(cell_lines) for cell_lines in wrapped) * 8 + 8)
                pdf.setFillColor(colors.white if occurrence % 2 else colors.whitesmoke)
                pdf.rect(margin, y - row_height + 2, width - 2 * margin, row_height, fill=1, stroke=0)
                pdf.setFillColor(colors.black)
                for idx, cell_lines in enumerate(wrapped):
                    for row_idx, cell_text in enumerate(cell_lines):
                        text(xs[idx] + 2, y - 9 - row_idx * 8, cell_text, 5.6)
                pdf.setStrokeColor(colors.lightgrey)
                pdf.line(margin, y - row_height + 2, width - margin, y - row_height + 2)
                y -= row_height
    # VIEW D: registry-backed notation key. All glyph meanings are explained.
    symbols_per_column = 25
    columns_per_page = 2
    per_page = symbols_per_column * columns_per_page
    for page_start in range(0, len(used_symbol_ids), per_page):
        y = next_page("D — SYMBOL LEGEND / NOTATION KEY",
                      f"Registry {registry_payload.get('registry_version', 'unknown')}")
        text(margin, y, "Glyphs are semantic notation marks. IDs are stable; glyphs are their visual forms.", 8)
        y -= 20
        batch = used_symbol_ids[page_start:page_start + per_page]
        for index, symbol_id in enumerate(batch):
            column = index // symbols_per_column
            row = index % symbols_per_column
            x = margin + column * ((width - 2 * margin) / columns_per_page)
            row_y = y - row * 18
            item = registry[symbol_id]
            glyph = item.get("glyph", "")
            glyph_ok = all(_font_for_character(char, pdfmetrics) != "Helvetica" for char in glyph)
            rendered_glyph = glyph if glyph_ok else f"[{symbol_id}]"
            _draw_mixed_text(pdf, x, row_y, rendered_glyph, 13, pdfmetrics)
            meaning = item.get("meaning_en", item.get("meaning_zh", ""))
            meaning_zh = item.get("meaning_zh", "")
            scope = ", ".join(item.get("scope", []))
            description = f"{symbol_id} — {meaning_zh} / {meaning} [{scope}]"
            _draw_mixed_text(pdf, x + 38, row_y + 1, description[:104], 5.8, pdfmetrics)
            example = item.get("example", "")
            if example:
                _draw_mixed_text(pdf, x + 38, row_y - 7, f"Example: {example}"[:104], 4.8, pdfmetrics)
        pdf.showPage()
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