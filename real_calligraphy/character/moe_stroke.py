"""Retrieve and parse official Taiwan MOE standard-script stroke geometry.

The MOE page embeds per-character XML with ordered stroke outlines and track
points. This is source geometry, not geometry authored by the user. Track
points describe the MOE animation path; they are not claimed to be a historical
calligrapher's measured pressure or pen trajectory.
"""
from __future__ import annotations

import json
import re
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

MOE_ORIGIN = "https://stroke-order.learningweb.moe.edu.tw"
MOE_CHARACTER_URL = MOE_ORIGIN + "/dictView.jsp?ID={codepoint}"


def character_page_url(character: str) -> str:
    if not isinstance(character, str) or len(character) != 1:
        raise ValueError("character must be exactly one Unicode code point")
    return MOE_CHARACTER_URL.format(codepoint=ord(character))


def extract_inline_stroke_xml(html: str, expected_character: str) -> str | None:
    """Extract xml[decimal-codepoint] JS string and verify its Unicode field."""
    url = character_page_url(expected_character)
    codepoint = ord(expected_character)
    pattern = rf'xml\[{codepoint}\]\s*=\s*"((?:[^"\\]|\\.)*)"'
    match = re.search(pattern, html)
    if match is None:
        return None
    try:
        xml_text = json.loads('"' + match.group(1) + '"')
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid escaped MOE stroke XML at {url}") from exc
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise ValueError(f"Malformed MOE stroke XML at {url}") from exc
    if root.attrib.get("unicode") != expected_character:
        raise ValueError(
            f"MOE XML character mismatch: expected {expected_character!r}, "
            f"got {root.attrib.get('unicode')!r}"
        )
    return xml_text


def _number(attrs: dict[str, str], key: str) -> float:
    try:
        return float(attrs[key])
    except (KeyError, ValueError) as exc:
        raise ValueError(f"Missing or invalid numeric coordinate {key!r}") from exc


def parse_moe_stroke_xml(xml_text: str, expected_character: str) -> dict[str, Any]:
    """Parse ordered MOE stroke outline and track data into a stable JSON form."""
    if len(expected_character) != 1:
        raise ValueError("character must be exactly one Unicode code point")
    root = ET.fromstring(xml_text)
    if root.attrib.get("unicode") != expected_character:
        raise ValueError("MOE XML Unicode attribute does not match requested character")

    strokes: list[dict[str, Any]] = []
    for index, stroke_node in enumerate(root.findall(".//Stroke"), 1):
        outline_node = stroke_node.find("Outline")
        track_node = stroke_node.find("Track")
        if outline_node is None or track_node is None:
            raise ValueError(f"Stroke {index} is missing Outline or Track")

        outline: list[dict[str, Any]] = []
        for command in list(outline_node):
            tag = command.tag.rsplit("}", 1)[-1]
            attrs = command.attrib
            if tag == "MoveTo":
                outline.append({"type": "M", "x": _number(attrs, "x"), "y": _number(attrs, "y")})
            elif tag == "LineTo":
                outline.append({"type": "L", "x": _number(attrs, "x"), "y": _number(attrs, "y")})
            elif tag == "QuadTo":
                outline.append({
                    "type": "Q",
                    "begin": {"x": _number(attrs, "x1"), "y": _number(attrs, "y1")},
                    "end": {"x": _number(attrs, "x2"), "y": _number(attrs, "y2")},
                })
            elif tag == "CubicTo":
                outline.append({
                    "type": "C",
                    "begin": {"x": _number(attrs, "x1"), "y": _number(attrs, "y1")},
                    "mid": {"x": _number(attrs, "x2"), "y": _number(attrs, "y2")},
                    "end": {"x": _number(attrs, "x3"), "y": _number(attrs, "y3")},
                })
            else:
                raise ValueError(f"Unsupported MOE outline command: {tag}")

        track: list[dict[str, float]] = []
        for point in list(track_node):
            tag = point.tag.rsplit("}", 1)[-1]
            if tag != "MoveTo":
                continue
            item = {"x": _number(point.attrib, "x"), "y": _number(point.attrib, "y")}
            if "size" in point.attrib:
                item["size"] = _number(point.attrib, "size")
            track.append(item)
        if not outline or not track:
            raise ValueError(f"Stroke {index} has empty outline or track")
        strokes.append({
            "stroke_index": index,
            "outline": outline,
            "track": track,
            "stroke_type": None,
            "stroke_type_status": "not_classified_by_source_geometry_parser",
        })

    if not strokes:
        raise ValueError("MOE XML contains no Stroke elements")
    return {
        "character": expected_character,
        "unicode": f"U+{ord(expected_character):04X}",
        "script": "kaishu",
        "tradition": "Taiwan MOE standard-script teaching convention",
        "stroke_count": len(strokes),
        "stroke_order_status": "official_MOE_ordered_animation_data",
        "stroke_geometry_status": "official_MOE_outline_and_track_points",
        "stroke_type_status": "requires_expert_taxonomy_mapping",
        "brush_pressure_status": "not_historically_measured",
        "strokes": strokes,
        "source": {
            "title": "Ministry of Education Taiwan — Learning Program for Stroke of Chinese Characters",
            "url": character_page_url(expected_character),
            "index_url": "https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=28",
        },
    }


def make_moe_geometry_provider(fetcher=None):
    """Create an on-demand geometry provider for the evidence resolver.

    The default fetcher performs a read-only request to the official MOE site.
    Tests and offline workflows can inject a deterministic fetcher.
    """
    if fetcher is None:
        fetcher = fetch_moe_character_strokes

    def provider(character: str, style: str) -> dict[str, Any] | None:
        if style != "kaishu":
            return None
        return fetcher(character)

    return provider


def fetch_moe_character_strokes(character: str, *, timeout: float = 25.0) -> dict[str, Any] | None:
    """Fetch one character's official MOE stroke animation data (read-only GET)."""
    url = character_page_url(character)
    request = Request(
        url,
        headers={"User-Agent": "Calligraphy-CWSR research reference fetcher/1.0"},
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            html = response.read().decode("utf-8", errors="replace")
    except HTTPError as exc:
        raise RuntimeError(f"MOE stroke page returned HTTP {exc.code}: {url}") from exc
    except URLError as exc:
        raise RuntimeError(f"Unable to retrieve MOE stroke page {url}: {exc}") from exc

    xml_text = extract_inline_stroke_xml(html, character)
    if xml_text is None:
        return None
    return parse_moe_stroke_xml(xml_text, character)
