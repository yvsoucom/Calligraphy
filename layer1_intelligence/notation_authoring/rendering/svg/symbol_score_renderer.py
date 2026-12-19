# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

"""Render a CWSR notation score as SVG, PDF, PNG, or JPG (Layer 1 authoring).

SVG is generated with the Python standard library. PDF/PNG/JPG export
requires the optional cairosvg package: pip install cairosvg.
"""

from __future__ import annotations

import argparse
import json
import html
from pathlib import Path


PAGE_W, PAGE_H = 1190, 842  # A3 landscape-like study sheet


def _text(x: int, y: int, value: str, size: int = 20, weight: str = "normal",
          fill: str = "#202020", family: str = "'Noto Serif CJK SC', 'Songti SC', serif") -> str:
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}">{html.escape(str(value))}</text>'
    )


def render_svg(score: dict) -> str:
    content = score["content"]
    notation = score["score_notation"]
    groups = {g["id"]: g for g in score["editorial_groups"]}
    rhythms = {r["group_id"]: r for r in notation["phrase_level_interpretive_rhythm"]}
    chars = notation["characters"]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE_W}" height="{PAGE_H}" viewBox="0 0 {PAGE_W} {PAGE_H}">',
        '<rect width="100%" height="100%" fill="#fbf8f0"/>',
        '<rect x="24" y="24" width="1142" height="794" rx="8" fill="none" stroke="#9c927f" stroke-width="1.5"/>',
        _text(54, 70, score["title_zh"], 34, "bold"),
        _text(54, 101, f'{score["title_en"]}  |  CWSR symbolic score  |  {score["script_name_zh"] if "script_name_zh" in score else "行書"}', 15, fill="#655e52"),
        _text(54, 133, "24-character main text — editorial phrase grouping; NOT the historical four-line layout", 16, "bold", "#8a4b30"),
        '<line x1="54" y1="150" x2="1136" y2="150" stroke="#b9ad98"/>'
    ]

    row_y = 205
    for group_id in [g["id"] for g in score["editorial_groups"]]:
        group = groups[group_id]
        row_chars = [c for c in chars if c["group_id"] == group_id]
        parts.append(_text(60, row_y - 24, f'{group_id}  [{group["start_index"]:02d}–{group["end_index"]:02d}]', 13, "bold", "#756b5c"))
        x = 70
        for c in row_chars:
            parts.append(_text(x, row_y + 22, c["character"], 38, "normal", "#191919"))
            parts.append(_text(x + 2, row_y + 48, f'{c["index"]:02d}', 10, fill="#8d8579"))
            x += 76
        rhythm = rhythms[group_id]
        parts.append(_text(520, row_y + 4, rhythm["symbols"], 27, "bold", "#344b53"))
        parts.append(_text(700, row_y + 2, rhythm["interpretation"], 13, fill="#514c43"))
        parts.append(f'<line x1="60" y1="{row_y + 45}" x2="1130" y2="{row_y + 45}" stroke="#ded6c8"/>')
        row_y += 86

    parts.append(_text(60, 742, "Separate inscription (not part of the 24-character main text):  山陰張侯", 17, "bold"))
    parts.append(_text(60, 770, "Stroke order, character construction, exact lineation and historical brush actions: pending source-based transcription.", 13, fill="#8a4b30"))
    parts.append(_text(60, 797, "Phrase rhythm marks are provisional interpretation cues, not measured or historically verified timing.", 12, fill="#655e52"))

    # Compact legend across the lower right.
    legend = score["symbol_legend"]
    lx, ly = 690, 742
    for i, item in enumerate(legend):
        col, row = i % 6, i // 6
        xx, yy = lx + col * 76, ly + row * 27
        parts.append(_text(xx, yy, item["glyph"], 19, "bold", "#344b53"))
        parts.append(_text(xx + 23, yy, item["id"], 9, fill="#655e52"))

    parts.append("</svg>")
    return "\n".join(parts)


def export_score(score_path: Path, output_dir: Path, formats: list[str]) -> list[Path]:
    score = json.loads(score_path.read_text(encoding="utf-8"))
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = score_path.stem
    svg_path = output_dir / f"{stem}.svg"
    svg = render_svg(score)
    svg_path.write_text(svg, encoding="utf-8")
    outputs = [svg_path]

    conversions = [fmt for fmt in formats if fmt != "svg"]
    if conversions:
        try:
            import cairosvg
        except ImportError as exc:
            raise RuntimeError(
                "PDF/PNG/JPG export requires cairosvg. Install it with: pip install cairosvg"
            ) from exc

        for fmt in conversions:
            target = output_dir / f"{stem}.{fmt}"
            if fmt == "pdf":
                cairosvg.svg2pdf(bytestring=svg.encode("utf-8"), write_to=str(target))
            elif fmt == "png":
                cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=str(target), scale=2)
            elif fmt == "jpg":
                # CairoSVG writes PNG bytes; Pillow performs the JPEG conversion.
                try:
                    from PIL import Image
                except ImportError as exc:
                    raise RuntimeError("JPG export also requires Pillow: pip install pillow") from exc
                import io
                png_bytes = cairosvg.svg2png(bytestring=svg.encode("utf-8"), scale=2)
                with Image.open(io.BytesIO(png_bytes)) as image:
                    image.convert("RGB").save(target, quality=95)
            outputs.append(target)
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--score",
        required=True,
        help="Path to a CWSR symbolic score JSON file.",
    )
    parser.add_argument("--output-dir", default=None,\n                        help="Destination directory (defaults to the source notation instance directory).")
    parser.add_argument("--formats", nargs="+", choices=["svg", "pdf", "png", "jpg"],
                        default=["svg", "pdf", "png"])
    args = parser.parse_args()
    score_path = Path(args.score)\n    output_dir = Path(args.output_dir) if args.output_dir else score_path.resolve().parent\n    paths = export_score(score_path, output_dir, args.formats)
    for path in paths:
        print(path)


if __name__ == "__main__":
    main()
