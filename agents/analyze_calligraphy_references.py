"""Analyse all downloaded 龍 SVG references and write a JSON report.

Run: python -m agents.analyze_calligraphy_references
"""
from __future__ import annotations

import argparse
from pathlib import Path

from real_calligraphy.references import analyze_reference_directory

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=ROOT / "reference_sources" / "commons_long_svg",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "artifacts" / "龍_reference_analysis.json",
    )
    args = parser.parse_args()
    if not args.input_dir.is_dir():
        parser.error(f"SVG reference directory does not exist: {args.input_dir}")
    manifest = ROOT / "reference_data" / "龍" / "commons_svg_references.json"
    report = analyze_reference_directory(args.input_dir, args.output, manifest)
    print(f"Analysed {report['glyph_count']} SVG glyph files.")
    print(f"JSON report: {args.output}")
    for glyph in report["glyphs"]:
        descriptor = glyph["shape_descriptor"]
        style = glyph.get("source", {}).get("style", "unclassified")
        print(
            f"- {glyph['file']} [{style}]: {glyph['path_count']} paths; "
            f"sampled_points={descriptor['sampled_point_count']}; "
            f"aspect_ratio={descriptor['aspect_ratio']}; "
            f"unsupported={glyph['unsupported_path_commands']}"
        )
    print(f"Pairwise contour comparisons: {len(report['pairwise_shape_comparison'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
