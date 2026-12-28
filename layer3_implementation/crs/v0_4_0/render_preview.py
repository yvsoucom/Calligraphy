# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
"""Deterministic typographic/layout preview; deliberately not a brush simulator."""
from __future__ import annotations
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring
from .compiler import compile_cwsr_to_crp, sha256_json
from .validation import validate_crp

RENDERER_ID = "crs-v0.4.0-typographic-layout-preview"
RENDERER_VERSION = "0.2.0"

def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def _installed_cjk_fonts() -> list[str]:
    """Return CJK-capable font families already installed on the host; never fetch fonts."""
    try:
        result = subprocess.run(
            ["fc-list", ":lang=zh", "--format", "%{family}\\n"],
            check=False, capture_output=True, text=True, timeout=5
        )
    except (OSError, subprocess.TimeoutExpired):
        return []
    families = []
    for line in result.stdout.splitlines():
        family = line.split(",")[0].strip()
        if family and family not in families:
            families.append(family)
    return families

def render_svg(score: dict, plan: dict, *, width: int = 960, height: int = 1280,
               font_family: str | None = None) -> bytes:
    family = font_family or "'Noto Serif CJK SC','Songti SC','STSong','PingFang SC',serif"
    root = Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "width": str(width), "height": str(height),
        "viewBox": f"0 0 {width} {height}", "role": "img", "aria-label": "CRS v0.4.0 typographic layout preview"})
    SubElement(root, "title").text = "静夜思 — CRS v0.4.0 review preview"
    SubElement(root, "desc").text = "Typographic glyph layout from a geometry-free CWSR score. No brush trajectories are simulated."
    SubElement(root, "rect", {"x": "0", "y": "0", "width": str(width), "height": str(height), "fill": "#f8f4eb"})
    SubElement(root, "text", {"x": str(width/2), "y": "58", "text-anchor": "middle", "font-size": "25",
        "font-family": family, "fill": "#29251f"}).text = str(score.get("work", {}).get("title", "CWSR score"))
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
                "font-family": family, "fill": "#25211c"}).text = glyph
    SubElement(root, "text", {"x": str(width/2), "y": str(height-46), "text-anchor": "middle", "font-size": "11",
        "font-family": "sans-serif", "fill": "#776e63"}).text = "Glyph identity and relative order are source-linked; glyph contours come from a host font."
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
    fonts = _installed_cjk_fonts()
    selected_font = fonts[0] if fonts else None
    svg_bytes = render_svg(score, plan, font_family=selected_font)
    plan_path.write_bytes(plan_bytes)
    svg_path.write_bytes(svg_bytes)

    png_record = None
    if selected_font:
        try:
            import cairosvg
        except ImportError as exc:
            raise RuntimeError("PNG preview requires CairoSVG; install cairosvg") from exc
        cairosvg.svg2png(bytestring=svg_bytes, write_to=str(png_path))
        png_record = {"path": png_path.as_posix(), "sha256": _sha(png_path.read_bytes())}
    else:
        # Avoid emitting a broken PNG containing tofu/missing-glyph boxes.
        png_path.unlink(missing_ok=True)

    source_hash = sha256_json(score)
    char_count = sum(len(line.get("characters", [])) for page in score["work"]["pages"] for line in page.get("lines", []))
    stroke_count = sum(len(char.get("stroke_plan", {}).get("strokes", []))
                       for page in score["work"]["pages"] for line in page.get("lines", [])
                       for char in line.get("characters", []))
    crp_strokes = [stroke for character in plan["characters"] for stroke in character.get("strokes", [])]
    classification_counts = {}
    for stroke in crp_strokes:
        level = stroke.get("classification", {}).get("level", "UNCLASSIFIED")
        classification_counts[level] = classification_counts.get(level, 0) + 1
    component_records = [component for character in plan["characters"] for component in character.get("components", [])]
    decomposition_count = sum(component.get("structure_status") == "SOURCE_DECOMPOSITION_CANDIDATE" and component.get("role") == "decomposition_root" for component in component_records)
    fallback_count = sum(component.get("structure_status") == "WHOLE_GLYPH_FALLBACK" for component in component_records)
    report = {
        "crs_schema_version": "0.4.0", "status": "PARTIAL_PREVIEW",
        "source_score": {"score_id": score["score_id"], "sha256": source_hash,
                         "path": source_path.as_posix()},
        "crp": {"plan_id": plan["plan_id"], "sha256": _sha(plan_bytes), "path": plan_path.as_posix()},
        "renderer": {"id": RENDERER_ID, "version": RENDERER_VERSION,
                     "mode": "typographic-layout-preview", "font_family": selected_font,
                     "font_source": "host-installed-only",
                     "font_coverage": "available" if selected_font else "unavailable"},
        "summary": {"pages": len(score["work"]["pages"]), "characters": char_count,
                    "source_stroke_units": stroke_count, "compiled_stroke_records": len(crp_strokes),
                    "stroke_classification_levels": classification_counts,
                    "source_geometry_landmark_records": sum("geometry" in stroke for stroke in crp_strokes),
                    "resolved_target_stroke_trajectories": 0, "unresolved_target_stroke_trajectories": stroke_count,
                    "sourced_character_decomposition_candidates": decomposition_count, "whole_glyph_fallbacks": fallback_count},
        "assumptions": ["The first page's line/character order is laid out vertically, right-to-left, from the CWSR work layout declaration.",
                        "Page size, glyph cell size, margins and font choice are renderer-profile defaults, not source evidence.",
                        "Glyph contours are supplied by an already-installed host font; no brush path or stroke trajectory is inferred."],
        "limitations": ["This artifact is a typographic/layout preview, not a calligraphy stroke simulation.",
                        "Font-derived source landmarks are reference geometry only, not calligraphic brush trajectories.",
                        "Primary-feature labels do not establish compound stroke subtypes; compound classification remains pending where no exact evidence is supplied.",
                        "Character decomposition records are sourced candidates and require exact-glyph/script review before being treated as verified.",
                        "SVG glyph appearance depends on the viewer's installed CJK fonts.",
                        "A PNG is emitted only when the render host already has a CJK-capable font; no fonts are downloaded or bundled."],
        "artifacts": {"crp": {"path": plan_path.as_posix(), "sha256": _sha(plan_bytes)},
                      "svg": {"path": svg_path.as_posix(), "sha256": _sha(svg_bytes)},
                      "png": png_record}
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
    print(f"SVG: {report['artifacts']['svg']['path']}")
    if report["artifacts"]["png"]:
        print(f"PNG: {report['artifacts']['png']['path']}")
    else:
        print("PNG skipped: no CJK-capable host font is installed.")

if __name__ == "__main__":
    main()
