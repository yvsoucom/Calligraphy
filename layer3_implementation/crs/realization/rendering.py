"""SVG and PNG rendering from calculated hierarchy frames."""
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring
from layer3_implementation.real_calligraphy.svg_renderer import SVGRenderer


def _draw_guide(group, cell, guide):
    if not guide or not guide.get("visible"):
        return
    divisions = int(guide["divisions"])
    for index in range(1, divisions):
        position = cell * index / divisions
        SubElement(group, "line", {"x1": str(position), "y1": "0", "x2": str(position), "y2": str(cell),
            "stroke": "#c9c1b4", "stroke-width": "0.45", "stroke-dasharray": "2 3", "data-guide": "advisory"})
        SubElement(group, "line", {"x1": "0", "y1": str(position), "x2": str(cell), "y2": str(position),
            "stroke": "#c9c1b4", "stroke-width": "0.45", "stroke-dasharray": "2 3", "data-guide": "advisory"})


def render_svg(work):
    page = work["output_page"]
    width, height = page["width_px"], page["height_px"]
    root = Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "width": f"{width:.3f}",
        "height": f"{height:.3f}", "viewBox": f"0 0 {width:.3f} {height:.3f}",
        "role": "img", "aria-label": "Partial CRS-driven calligraphy simulation"})
    SubElement(root, "title").text = "CRS-driven calligraphy simulation"
    SubElement(root, "desc").text = "Partial realization using source-linked median geometry only."
    SubElement(root, "rect", {"x": "0", "y": "0", "width": str(width), "height": str(height), "fill": "#f7f2e8"})
    SubElement(root, "text", {"x": str(width/2), "y": "36", "text-anchor": "middle", "font-size": "23",
        "font-family": "serif", "fill": "#28231d"}).text = str(work["context"].get("title", "CRS realization"))
    SubElement(root, "text", {"x": str(width/2), "y": "60", "text-anchor": "middle", "font-size": "10",
        "font-family": "sans-serif", "fill": "#665f55"}).text = "Partial simulation · source geometry only · unresolved glyphs are not simulated"
    renderer = SVGRenderer()
    for page_index, page_node in enumerate(work["pages"]):
        for line in page_node["lines"]:
            for char in line["characters"]:
                frame = char["layout_frame"]
                x, y, cell, _ = frame["bounds"]
                scale = cell / 160.0
                group = SubElement(root, "g", {"data-page-index": str(page_index + 1),
                    "data-line-ref": str(line["source_node_ref"]), "data-character-ref": str(char["source_node_ref"]),
                    "data-glyph": str(char["glyph"]), "transform": f"translate({x:.4f},{y:.4f}) scale({scale:.8f})"})
                SubElement(group, "rect", {"x": "0", "y": "0", "width": "160", "height": "160",
                    "fill": "none", "stroke": "#d7cdbd", "stroke-width": "0.8", "stroke-dasharray": "3 5"})
                _draw_guide(group, 160.0, frame.get("guide_grid"))
                rendered = 0
                for stroke in char["strokes"]:
                    if stroke["status"] != "simulated_from_source_geometry":
                        continue
                    meta = stroke["geometry_metadata"]
                    stroke_group = SubElement(group, "g", {"data-stroke-id": str(stroke.get("task_id") or ""),
                        "data-source-node-ref": stroke["source_node_ref"], "data-geometry-provenance": "knowledge_derived",
                        "data-source-dataset": str(meta.get("source_dataset") or ""),
                        "data-stroke-type-concept-id": str(stroke.get("stroke_type_concept_id") or "")})
                    renderer.render_ink(stroke_group, stroke["samples"], params=stroke["render_params"])
                    rendered += 1
                if not rendered:
                    SubElement(group, "text", {"x": "80", "y": "90", "text-anchor": "middle", "font-size": "12",
                        "font-family": "sans-serif", "fill": "#8c8377", "data-placeholder": "not-simulated"}).text = "NOT SIMULATED"
    return tostring(root, encoding="utf-8", xml_declaration=True)


def render_png(svg_bytes, output_path, output_width=None):
    try:
        import cairosvg
    except ImportError as exc:
        raise RuntimeError("PNG output requires CairoSVG") from exc
    path = Path(output_path)
    kwargs = {"bytestring": svg_bytes, "write_to": str(path)}
    if output_width is not None:
        kwargs["output_width"] = output_width
    cairosvg.svg2png(**kwargs)
    return path
