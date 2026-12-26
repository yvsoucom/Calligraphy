"""Render a CRS calligraphy realization using source-linked stroke geometry.

Only geometry carried through the CRS source hierarchy is simulated. Missing
geometry remains unresolved; no stroke-family seed paths or guessed character
layouts are substituted. The median points are source-derived geometric guides,
not claims about historical brush trajectories.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any
from xml.etree.ElementTree import Element, SubElement, tostring

from layer3_implementation.crs.validation import validate_crs_instance
from layer3_implementation.real_calligraphy.stroke_physics import StrokePhysics
from layer3_implementation.real_calligraphy.svg_renderer import SVGRenderer

CANVAS = {
    "cell_size": 160,
    "margin_x": 110,
    "margin_top": 150,
    "line_gap": 70,
    "character_gap": 34,
    "width": 1120,
    "height": 1120,
    "source_canvas_size": 1024.0,
}
SIMULATION_PROFILE = {
    "profile_id": "crs.baseline.heuristic.calligraphy.v1",
    "origin": "implementation_selected",
    "stroke_width_cell_px": 6.0,
    "pressure_curve": {"start": 0.9, "peak": 1.2, "end": 0.7},
    "wetness": 0.82,
    "feibai": 0.04,
    "gesture": "press-lift",
    "motion": "controlled",
    "emphasis": "central",
    "samples_per_segment": 16,
}


class CRSCalligraphySimulationError(ValueError):
    """Raised when a CRS instance cannot be safely simulated."""


def _canonical_json(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _walk_source_nodes(node: dict, result: dict[str, dict]) -> None:
    node_id = node.get("node_id")
    if not isinstance(node_id, str) or not node_id:
        raise CRSCalligraphySimulationError("CRS source node is missing node_id")
    if node_id in result:
        raise CRSCalligraphySimulationError(f"duplicate CRS source node: {node_id}")
    result[node_id] = node
    for child in node.get("children", []):
        _walk_source_nodes(child, result)


def _source_median_points(source_node: dict) -> tuple[list[tuple[float, float]] | None, dict]:
    context = source_node.get("source_context", {})
    information = context.get("information", {}) if isinstance(context, dict) else {}
    attributes = information.get("attributes", {}) if isinstance(information, dict) else {}
    if not isinstance(attributes, dict):
        return None, {}
    points = attributes.get("median_points")
    metadata = {
        "geometry_format": attributes.get("geometry_format"),
        "coordinate_space": attributes.get("coordinate_space"),
        "source_dataset": attributes.get("source_dataset"),
        "source_glyph_record": attributes.get("source_glyph_record"),
        "source_blob_sha": attributes.get("source_blob_sha"),
        "source_refs": information.get("source_refs", []),
        "provenance_refs": information.get("provenance_refs", []),
        "epistemic_status": information.get("epistemic_status"),
        "geometry_path_present": isinstance(attributes.get("geometry_path"), str),
    }
    if not isinstance(points, list) or len(points) < 2:
        return None, metadata
    normalized = []
    for point in points:
        if not isinstance(point, (list, tuple)) or len(point) != 2:
            raise CRSCalligraphySimulationError("source median point must be an [x,y] pair")
        x, y = point
        if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
            raise CRSCalligraphySimulationError("source median coordinates must be numeric")
        # Hanzi Writer medians may extend a little beyond the nominal
        # 0..1024 glyph viewBox (for example, the 霜 source record has y=-34).
        # Preserve those source coordinates rather than clipping or guessing.
        source_min, source_max = -128.0, CANVAS["source_canvas_size"] + 128.0
        if not (source_min <= float(x) <= source_max and
                source_min <= float(y) <= source_max):
            raise CRSCalligraphySimulationError(
                "source median points exceed the supported Hanzi Writer geometry bounds"
            )
        scale = CANVAS["cell_size"] / CANVAS["source_canvas_size"]
        normalized.append((float(x) * scale, float(y) * scale))
    return normalized, metadata


def _character_strokes(character: dict, source_nodes: dict[str, dict]):
    strokes = character.get("strokes")
    if not isinstance(strokes, list):
        raise CRSCalligraphySimulationError("CRS realization character must contain a strokes array")
    for stroke in strokes:
        source_ref = stroke.get("source_node_ref")
        source_node = source_nodes.get(source_ref)
        if source_node is None or source_node.get("node_type") != "stroke":
            raise CRSCalligraphySimulationError(
                f"unresolved CRS source stroke reference: {source_ref!r}"
            )
        points, metadata = _source_median_points(source_node)
        yield stroke, source_node, points, metadata


def simulate_crs_instance(
    crs_instance: dict,
    output_dir: str | Path,
    *,
    render_png: bool = True,
) -> dict:
    """Validate and render a CRS instance, preserving unresolved geometry.

    Returns a deterministic execution report. SVG is always written. PNG is
    written when render_png=True and CairoSVG is installed.
    """
    if not isinstance(crs_instance, dict):
        raise CRSCalligraphySimulationError("CRS instance must be an object")
    validate_crs_instance(crs_instance)

    hierarchy = crs_instance.get("source_hierarchy")
    realization = crs_instance.get("realization_hierarchy")
    if not isinstance(hierarchy, dict) or not isinstance(realization, dict):
        raise CRSCalligraphySimulationError(
            "CRS instance requires source_hierarchy and realization_hierarchy"
        )
    source_nodes: dict[str, dict] = {}
    _walk_source_nodes(hierarchy, source_nodes)

    pages = realization.get("pages")
    if not isinstance(pages, list) or not pages:
        raise CRSCalligraphySimulationError("CRS realization hierarchy contains no pages")

    width, height = CANVAS["width"], CANVAS["height"]
    cell = CANVAS["cell_size"]
    root = Element("svg", {
        "xmlns": "http://www.w3.org/2000/svg",
        "width": str(width),
        "height": str(height),
        "viewBox": f"0 0 {width} {height}",
        "role": "img",
        "aria-label": "Partial CRS-driven calligraphy simulation of Li Bai Jingyesi",
    })
    SubElement(root, "title").text = "Jingyesi — CRS-driven calligraphy simulation"
    SubElement(root, "desc").text = (
        "Partial realization using only source-linked Hanzi Writer median geometry. "
        "Faint character labels mark glyphs for which the CRS source contains no geometry; "
        "they are not simulated calligraphy."
    )
    SubElement(root, "rect", {
        "x": "0", "y": "0", "width": str(width), "height": str(height),
        "fill": "#f7f2e8",
    })
    SubElement(root, "text", {
        "x": str(width / 2), "y": "58", "text-anchor": "middle",
        "font-size": "30", "font-family": "serif", "fill": "#28231d",
    }).text = "Jingyesi"
    SubElement(root, "text", {
        "x": str(width / 2), "y": "94", "text-anchor": "middle",
        "font-size": "13", "font-family": "sans-serif", "fill": "#665f55",
    }).text = "Partial simulation · source geometry only · unresolved glyphs are not simulated"

    physics = StrokePhysics()
    renderer = SVGRenderer()
    total_characters = 0
    characters_with_geometry = 0
    total_strokes = 0
    simulated_strokes = 0
    unresolved_strokes = 0
    unresolved_characters = []
    character_reports = []

    for page_index, page in enumerate(pages):
        lines = page.get("lines", [])
        for line_index, line in enumerate(lines):
            characters = line.get("characters", [])
            for char_index, character in enumerate(characters):
                total_characters += 1
                glyph = character.get("glyph", "�")
                line_id = line.get("source_node_ref", f"line-{line_index+1}")
                char_id = character.get("source_node_ref", f"character-{total_characters}")
                # CWSR's declared layout default is vertical, top-to-bottom,
                # right-to-left. The page frame is a neutral rendering of that
                # declared default, not a claim about historical manuscript layout.
                x = width - CANVAS["margin_x"] - cell - line_index * (
                    cell + CANVAS["line_gap"]
                )
                y = CANVAS["margin_top"] + char_index * (
                    cell + CANVAS["character_gap"]
                )
                group = SubElement(root, "g", {
                    "data-page-index": str(page_index + 1),
                    "data-line-ref": str(line_id),
                    "data-character-ref": str(char_id),
                    "data-glyph": str(glyph),
                    "transform": f"translate({x},{y})",
                })
                SubElement(group, "rect", {
                    "x": "0", "y": "0", "width": str(cell), "height": str(cell),
                    "fill": "none", "stroke": "#d7cdbd", "stroke-width": "0.8",
                    "stroke-dasharray": "3 5",
                })
                char_simulated = 0
                char_total = 0
                for stroke, source_node, points, metadata in _character_strokes(
                    character, source_nodes
                ):
                    total_strokes += 1
                    char_total += 1
                    stroke_id = source_node.get("source_id")
                    if points is None:
                        unresolved_strokes += 1
                        continue
                    params = {
                        "width_start": SIMULATION_PROFILE["stroke_width_cell_px"],
                        "width_peak": SIMULATION_PROFILE["stroke_width_cell_px"] * 1.18,
                        "width_end": SIMULATION_PROFILE["stroke_width_cell_px"] * 0.82,
                        "pressure_start": SIMULATION_PROFILE["pressure_curve"]["start"],
                        "pressure_peak": SIMULATION_PROFILE["pressure_curve"]["peak"],
                        "pressure_end": SIMULATION_PROFILE["pressure_curve"]["end"],
                    }
                    samples = physics.simulate_gesture_v2(
                        size=float(cell),
                        stroke_width=SIMULATION_PROFILE["stroke_width_cell_px"],
                        pressure_curve=dict(SIMULATION_PROFILE["pressure_curve"]),
                        wetness=SIMULATION_PROFILE["wetness"],
                        feibai=SIMULATION_PROFILE["feibai"],
                        gesture=SIMULATION_PROFILE["gesture"],
                        motion=SIMULATION_PROFILE["motion"],
                        emphasis=SIMULATION_PROFILE["emphasis"],
                        num_points=SIMULATION_PROFILE["samples_per_segment"],
                        points=points,
                    )
                    stroke_group = SubElement(group, "g", {
                        "data-stroke-id": str(stroke_id or ""),
                        "data-source-node-ref": str(source_node["node_id"]),
                        "data-geometry-provenance": "knowledge_derived",
                        "data-source-dataset": str(metadata.get("source_dataset") or ""),
                    })
                    renderer.render_ink(stroke_group, samples, params=params)
                    simulated_strokes += 1
                    char_simulated += 1

                if char_simulated:
                    characters_with_geometry += 1
                else:
                    unresolved_characters.append({
                        "glyph": glyph,
                        "source_node_ref": char_id,
                        "reason": "No source median_points geometry is present in the CRS source hierarchy.",
                    })
                    # This is a typographic locator only, never counted as a
                    # simulated or reconstructed brush-written character.
                    SubElement(group, "text", {
                        "x": str(cell / 2), "y": str(cell * 0.56),
                        "text-anchor": "middle", "font-size": "14",
                        "font-family": "sans-serif", "fill": "#8c8377",
                        "data-placeholder": "not-simulated",
                    }).text = "NOT SIMULATED"

                character_reports.append({
                    "glyph": glyph,
                    "character_ref": char_id,
                    "source_stroke_count": char_total,
                    "simulated_stroke_count": char_simulated,
                    "unresolved_stroke_count": char_total - char_simulated,
                    "status": "simulated_from_source_geometry" if char_simulated == char_total
                              else "partial_source_geometry" if char_simulated
                              else "unresolved_no_source_geometry",
                })

    if total_characters == 0 or total_strokes == 0:
        raise CRSCalligraphySimulationError("CRS realization hierarchy contains no stroke events")

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    svg_path = output / "libai_jingyesi_crs_simulation.svg"
    svg_bytes = tostring(root, encoding="utf-8", xml_declaration=True)
    svg_path.write_bytes(svg_bytes)

    png_path = None
    if render_png:
        try:
            import cairosvg
        except ImportError as exc:
            raise CRSCalligraphySimulationError(
                "PNG output requires CairoSVG; install it with 'python -m pip install cairosvg'"
            ) from exc
        png_path = output / "libai_jingyesi_crs_simulation.png"
        cairosvg.svg2png(bytestring=svg_bytes, write_to=str(png_path), output_width=1680)

    source_score = crs_instance.get("source_score", {})
    crs_hash = _sha256(_canonical_json(crs_instance))
    run_config = {
        "simulator": "CRSCalligraphySimulator",
        "version": "0.1.0",
        "profile": SIMULATION_PROFILE,
        "canvas": CANVAS,
        "geometry_policy": "simulate only source-linked median_points; never synthesize missing glyph geometry",
    }
    run_id = _sha256(_canonical_json({
        "crs_sha256": crs_hash,
        "configuration": run_config,
    }))[:20]
    report = {
        "execution_run_id": f"crs-run-{run_id}",
        "status": "partial" if unresolved_strokes else "complete",
        "source_score": {
            "score_id": source_score.get("score_id"),
            "score_version": source_score.get("score_version"),
            "schema_version": source_score.get("schema_version"),
            "sha256": source_score.get("sha256"),
        },
        "crs_instance": {
            "instance_id": crs_instance.get("instance_id"),
            "schema_version": crs_instance.get("crs_schema_version"),
            "sha256": crs_hash,
        },
        "simulation_profile": run_config,
        "summary": {
            "character_count": total_characters,
            "characters_with_source_geometry": characters_with_geometry,
            "strokes_in_crs": total_strokes,
            "simulated_strokes": simulated_strokes,
            "unresolved_strokes": unresolved_strokes,
        },
        "epistemic_limits": [
            "The source median points are dataset-derived geometric guides, not observed historical brush trajectories.",
            "Brush width, pressure curve, wetness, dry-brush effect and motion profile are implementation-selected baseline parameters, not claims from CWSR or historical evidence.",
            "Characters without source median geometry are shown only as faint typographic placeholders and are not simulated calligraphy.",
            "This output is a partial digital realization, not a reconstruction of Li Bai's handwriting or a historical calligrapher's performance.",
        ],
        "characters": character_reports,
        "unresolved_characters": unresolved_characters,
        "artifacts": {
            "svg": {"path": svg_path.as_posix(), "sha256": _sha256(svg_bytes)},
            "png": ({
                "path": png_path.as_posix(),
                "sha256": _sha256(png_path.read_bytes()),
            } if png_path else None),
        },
    }
    report_path = output / "libai_jingyesi_crs_simulation.report.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--crs", required=True, help="Path to a validated CRS JSON instance")
    parser.add_argument(
        "--output-dir",
        default="artifacts/calligraphy/libai_jingyesi",
        help="Directory for SVG, PNG and execution report",
    )
    parser.add_argument("--no-png", action="store_true", help="Write SVG and report only")
    args = parser.parse_args()
    instance = json.loads(Path(args.crs).read_text(encoding="utf-8"))
    report = simulate_crs_instance(instance, args.output_dir, render_png=not args.no_png)
    print(json.dumps(report["summary"], ensure_ascii=False, sort_keys=True))
    print(f"Execution report: {Path(args.output_dir) / 'libai_jingyesi_crs_simulation.report.json'}")


if __name__ == "__main__":
    main()
