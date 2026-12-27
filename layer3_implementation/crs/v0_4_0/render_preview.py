# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
"""Deterministic typographic/layout preview; deliberately not a brush simulator."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring
from .compiler import compile_cwsr_to_crp, sha256_json
from .validation import validate_crp

RENDERER_ID = "crs-v0.4.0-typographic-layout-preview"
RENDERER_VERSION = "0.1.0"

def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def render_svg(score: dict, plan: dict, *, width: int = 960, height: int = 1280) -> bytes:
    root = Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "width": str(width), "height": str(height),
        "viewBox": f"0 0 {width} {height}", "role": "img", "aria-label": "CRS v0.4.0 typographic layout preview"})
    SubElement(root, "title").text = "静夜思 — CRS v0.4.0 review preview"
    SubElement(root, "desc").text = "Typographic glyph layout from a geometry-free CWSR score. No brush trajectories are simulated."
    SubElement(root, "rect", {"x": "0", "y": "0", "width": str(width), "height": str(height), "fill": "#f8f4eb"})
    SubElement(root, "text", {"x": str(width/2), "y": "58", "text-anchor": "middle", "font-size": "25",
        "font-family": "serif", "fill": "#29251f"}).text = str(score.get("work", {}).get("title", "CWSR score"))
    SubElement(root, "text", {"x": str(width/2), "y": "88", "text-anchor": "middle", "font-size": "12",
        "font-family": "sans-serif", "fill": "#6c6255"}).text = "CRS v0.4.0 · typographic/layout preview · not brush-stroke realization"
    pages = score.get("work", {}).get("pages", [])
    if not pages:
        raise ValueError("score has no pages to preview")
    page = pages[0]
    lines = page.get("lines", [])
    # Vertical Chinese layout: first line at the right, subsequent lines progress left.
    for li, line in enumerate(lines):
        chars = line.get("characters", [])
        x = width - 150 - li * 145
        for ci, char in enumerate(chars):
            y = 190 + ci * 105
            glyph = str(char.get("glyph", "□"))
            group = SubElement(root, "g", {"data-character-id": str(char.get("character_id", "")),
                "data-source-status": "glyph-identity-authored", "data-target-geometry": "unresolved"})
            SubElement(group, "rect", {"x": str(x-42), "y": str(y-58), "width": "84", "height": "84",
                "rx": "2", "fill": "none", "stroke": "#d8cebd", "stroke-width": "1"})
            SubElement(group, "text", {"x": str(x), "y": str(y), "text-anchor": "middle", "font-size": "58",
                "font-family": "'Noto Serif CJK SC','Songti SC','STSong',serif", "fill": "#25211c"}).text = glyph
    SubElement(root, "text", {"x": str(width/2), "y": str(height-46), "text-anchor": "middle", "font-size": "11",
        "font-family": "sans-serif", "fill": "#776e63"}).text = "Glyph identity and relative order are source-linked; character glyph shapes are font-rendered."
    return tostring(root, encoding="utf-8", xml_declaration=True)

def render_candidate(source_path: str | Path, output_dir: str | Path) -> dict:
    source_path, output_dir = Path(source_path), Path(output_dir)
    score = json.loads(source_path.read_text(encoding="utf-8"))
    plan = compile_cwsr_to_crp(score)
    validate_crp(plan)
    output_dir.mkdir(parents=True, exist_ok=True)
    plan_path = output_dir / "libai_jingyesi_crs_v0.4.0.crp.json"
    svg_path = output_dir / "libai_jingyesi_crs_v0.4.0_preview.svg"
    png_path = output_dir / "libai_jingyesi_crs_v0.4.0_preview.png"
    report_path = output_dir / "libai_jingyesi_crs_v0.4.0.report.json"
    plan_bytes = (json.dumps(plan, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    svg_bytes = render_svg(score, plan)
    plan_path.write_bytes(plan_bytes)
    svg_path.write_bytes(svg_bytes)
    try:
        import cairosvg
    except ImportError as exc:
        raise RuntimeError("PNG preview requires CairoSVG; install cairosvg") from exc
    cairosvg.svg2png(bytestring=svg_bytes, write_to=str(png_path))
    source_hash = sha256_json(score)
    char_count = sum(len(line.get("characters", [])) for page in score["work"]["pages"] for line in page.get("lines", []))
    stroke_count = sum(len(char.get("stroke_plan", {}).get("strokes", []))
                       for page in score["work"]["pages"] for line in page.get("lines", [])
                       for char in line.get("characters", []))
    report = {
        "crs_schema_version": "0.4.0", "status": "PARTIAL_PREVIEW",
        "source_score": {"score_id": score["score_id"], "sha256": source_hash,
                         "path": source_path.as_posix()},
        "crp": {"plan_id": plan["plan_id"], "sha256": _sha(plan_bytes), "path": plan_path.as_posix()},
        "renderer": {"id": RENDERER_ID, "version": RENDERER_VERSION,
                     "mode": "typographic-layout-preview", "font_fallbacks": ["Noto Serif CJK SC", "Songti SC", "STSong", "serif"]},
        "summary": {"pages": len(score["work"]["pages"]), "characters": char_count,
                    "source_stroke_units": stroke_count, "resolved_target_stroke_trajectories": 0,
                    "unresolved_target_stroke_units": stroke_count},
        "assumptions": ["The first page's line/character order is laid out vertically, right-to-left, from the CWSR work layout declaration.",
                        "Page size, glyph cell size, margins and font choice are renderer-profile defaults, not source evidence.",
                        "Glyph contours are supplied by the selected system font; no brush path or stroke trajectory is inferred."],
        "limitations": ["This artifact is a typographic/layout preview, not a calligraphy stroke simulation.",
                        "Stroke geometry remains unresolved; no source median_points or geometry_path data are read.",
                        "Font availability and glyph appearance may vary across systems."],
        "artifacts": {"crp": {"path": plan_path.as_posix(), "sha256": _sha(plan_bytes)},
                      "svg": {"path": svg_path.as_posix(), "sha256": _sha(svg_bytes)},
                      "png": {"path": png_path.as_posix(), "sha256": _sha(png_path.read_bytes())}}
    }
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    parser.add_argument("--output-dir", default="artifacts/calligraphy/libai_jingyesi_v0_4_0")
    args = parser.parse_args()
    report = render_candidate(args.source, args.output_dir)
    print(json.dumps(report["summary"], ensure_ascii=False, sort_keys=True))
    print(f"PNG: {report['artifacts']['png']['path']}")

if __name__ == "__main__":
    main()
