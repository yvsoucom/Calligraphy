"""Deterministic hierarchical execution report."""
from .context import canonical_json, digest
from .physics import BASELINE_PROFILE


def build_report(crs, context, work, svg_path, svg_bytes, png_path, profile=None):
    chars = []
    unresolved_chars = []
    total = simulated = with_geometry = 0
    for page in work["pages"]:
        for line in page["lines"]:
            for char in line["characters"]:
                strokes = char["strokes"]
                total += len(strokes)
                done = sum(stroke["status"] == "simulated_from_source_geometry" for stroke in strokes)
                simulated += done
                if done:
                    with_geometry += 1
                if done < len(strokes):
                    unresolved_chars.append({"glyph": char["glyph"], "source_node_ref": char["source_node_ref"],
                        "reason": "One or more strokes lack source geometry or supported taxonomy dispatch."})
                chars.append({"glyph": char["glyph"], "character_ref": char["source_node_ref"],
                    "source_stroke_count": len(strokes), "simulated_stroke_count": done,
                    "unresolved_stroke_count": len(strokes)-done,
                    "status": "simulated_from_source_geometry" if done == len(strokes) else
                              "partial_source_geometry" if done else "unresolved_no_source_geometry"})
    unresolved = total - simulated
    selected = dict(BASELINE_PROFILE)
    selected.update({k: v for k, v in (profile or {}).items() if k != "output_page"})
    config = {"simulator": "HierarchicalCRSSimulator", "version": "0.3.0",
        "profile": selected, "output_page": work["output_page"],
        "geometry_policy": "explicit WORK taxonomy dispatch; source median_points only; no synthesized geometry"}
    run = digest(canonical_json({"crs_sha256": context.crs_sha256, "configuration": config}))[:20]
    src = crs.get("source_score", {})
    return {"execution_run_id": f"crs-run-{run}", "status": "partial" if unresolved else "complete",
        "source_score": {k: src.get(k) for k in ("score_id", "score_version", "schema_version", "sha256")},
        "crs_instance": {"instance_id": crs.get("instance_id"), "schema_version": crs.get("crs_schema_version"),
                         "sha256": context.crs_sha256},
        "simulation_profile": config,
        "layout": {"page_count": len(work["layout_frames"]), "warnings": work["layout_warnings"],
                   "coordinate_system": "output-pixel-top-left", "transform_order": "character -> line -> page -> output"},
        "summary": {"character_count": len(chars), "characters_with_source_geometry": with_geometry,
                    "strokes_in_crs": total, "simulated_strokes": simulated, "unresolved_strokes": unresolved},
        "epistemic_limits": [
            "A4 is an implementation-selected output page when no output page is supplied; it is not a claim about historical paper.",
            "Source median points are dataset-derived guides, not observed historical brush trajectories.",
            "Brush width, pressure, wetness, dry-brush and motion are implementation-selected, not score-authored or historical evidence.",
            "Missing geometry and unsupported taxonomy IDs remain unresolved; placeholders are not simulated calligraphy.",
            "Character grids are advisory references and never create or constrain source stroke geometry.",
            "This is a partial digital realization, not a reconstruction of Li Bai's handwriting or a historical performance."],
        "characters": chars, "unresolved_characters": unresolved_chars,
        "artifacts": {"svg": {"path": svg_path.as_posix(), "sha256": digest(svg_bytes)},
                      "png": {"path": png_path.as_posix(), "sha256": digest(png_path.read_bytes())} if png_path else None}}
