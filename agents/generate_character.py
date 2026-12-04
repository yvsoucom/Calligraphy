"""Generate CWSR character notation first, then render images from that notation.

Copyright (c) 2024-2026 Lican Huang and Rui Huang
SPDX-License-Identifier: MIT
Conception: Rui Huang
Software design and implementation: Lican Huang

Experimental output is explicitly marked unvalidated unless independently reviewed.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from agents.llm_adapter import OpenAICompatibleLLM, LLMUnavailable
from notation.core.schema import normalize_style
from notation.core.stroke_inventory import strokes_for_style, load_stroke_inventory
from real_calligraphy.cwsr_simulator import STYLE_PROFILES, save_svg

STYLES = ("kaishu", "xingshu", "caoshu", "lishu", "zhuanshu")

SYSTEM_PROMPT = """You generate experimental CWSR character notation as strict JSON.
Return one JSON object with keys: composition, strokes, Structure, hint, style_notes.
Each stroke must have id, type, start, end; optional segments is an array of
{subtype,start,end}. Coordinates use a 1..9 grid with [row,column], origin top-left.
Preserve correct character identity, conventional stroke order, and style-specific form using the target style rules. The five scripts are not interchangeable. Never merely relabel Kaishu topology as another script. Do not invent historical certainty. If unsure,
make the best candidate and list uncertainties in style_notes. Do not include
Markdown or prose outside JSON."""

def _template_path(root: Path, character: str, style: str = "kaishu") -> Path:
    candidate = root / "character_lib" / style / f"{character}.candidate.json"
    return candidate if candidate.exists() else root / "character_lib" / style / f"{character}.json"

def load_source_template(root: Path, character: str, style: str = "kaishu"):
    path = _template_path(root, character, style)
    if not path.exists():
        return None, None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read source template {path}: {exc}") from exc
    return data, path

def _normalise_strokes(raw_strokes):
    if not isinstance(raw_strokes, list) or not raw_strokes:
        raise ValueError("Notation must contain a non-empty strokes array.")
    strokes = []
    for i, item in enumerate(raw_strokes, 1):
        if not isinstance(item, dict):
            raise ValueError(f"Stroke {i} must be an object.")
        stroke_type = item.get("stroke_type", item.get("type"))
        if not isinstance(stroke_type, str) or not stroke_type.strip():
            raise ValueError(f"Stroke {i} is missing its type.")
        record = dict(item)
        record["id"] = int(item.get("id", i))
        record["stroke_type"] = stroke_type.strip().lower().replace("_", "-")
        record["type"] = record["stroke_type"]
        if "start" not in record or "end" not in record:
            if not record.get("segments"):
                raise ValueError(f"Stroke {i} needs start/end or segments.")
            record["start"] = record["segments"][0]["start"]
            record["end"] = record["segments"][-1]["end"]
        for label in ("start", "end"):
            pt = record[label]
            if (not isinstance(pt, (list, tuple)) or len(pt) != 2
                    or any(not isinstance(v, (int, float)) or not 1 <= v <= 9 for v in pt)):
                raise ValueError(f"Stroke {i} {label} must be a [row,column] point in 1..9.")
            record[label] = [float(pt[0]), float(pt[1])]
        if record.get("segments"):
            for seg in record["segments"]:
                for label in ("start", "end"):
                    pt = seg.get(label)
                    if (not isinstance(pt, (list, tuple)) or len(pt) != 2
                            or any(not isinstance(v, (int, float)) or not 1 <= v <= 9 for v in pt)):
                        raise ValueError(f"Stroke {i} segment {label} must be a [row,column] point in 1..9.")
        strokes.append(record)
    return strokes

def _normalise_notation(character, style, payload, provenance):
    strokes = _normalise_strokes(payload.get("strokes"))
    return {
        "cwsr_schema_version": "2.0",
        "notation_type": "CWSR",
        "style": style,
        "character": character,
        "levels": {
            "stroke": {"count": len(strokes), "coordinate_system": "9x9_grid"},
            "character": {"composition": payload.get("composition", {"type": "independent"})},
            "composition": {},
            "performance": {"hint": payload.get("hint", {})}
        },
        "payload": {
            "composition": payload.get("composition", {"type": "independent"}),
            "strokes": strokes,
            "Structure": payload.get("Structure", {}),
            "hint": payload.get("hint", {}),
            "style_notes": payload.get("style_notes", [])
        },
        "provenance": provenance,
        "rendering": {
            "engine": "cwsr_style_aware_brush_simulator_v2",
            "parameters": STYLE_PROFILES[style],
            "rendered_from": "payload.strokes",
            "simulation": "centerline_spline_pressure_nib_orientation_variable_width_outline",
            "note": "Style profiles are explicit experimental hypotheses; authentic forms require reference validation."
        },
        "validation": {
            "status": "not_validated",
            "checks": ["json_structure", "stroke_coordinate_bounds"],
            "warning": "Structural validation is not proof of correct stroke order or historical style authenticity."
        }
    }

def _fallback_style_payload(source, style):
    if style != "kaishu":
        raise ValueError(
            f"No reviewed {style} template exists. Refusing to relabel Kaishu strokes as {style}; "
            "provide a style-specific character template or use --llm to generate a candidate."
        )
    return {
        "composition": source.get("composition", {"type": "independent"}),
        "strokes": source["strokes"],
        "Structure": source.get("Structure", {}),
        "hint": source.get("hint", {}),
        "style_notes": ["Loaded the existing Kaishu source template; no cross-style conversion performed."]
    }


def _llm_payload(llm, character, style, source, inventory):
    user = {
        "task": "Create candidate CWSR notation for this single Chinese character.",
        "character": character,
        "target_style": style,
        "source_kaishu_template": source,
        "style_stroke_inventory": strokes_for_style(style, inventory),
        "style_constraints": {
            "kaishu": "Keep strokes distinct and structurally clear; encode controlled starts, turns and finishes.",
            "xingshu": "Represent connected movement, permissible linking, abbreviated joins and variable stroke continuity; do not simply copy Kaishu.",
            "caoshu": "Represent style-appropriate simplification, merged trajectories and cursive structural transformations; do not preserve every Kaishu stroke mechanically.",
            "lishu": "Represent clerical-script structural proportions and characteristic horizontal wave-tail forms where appropriate.",
            "zhuanshu": "Represent seal-script structure with rounded continuous turns and comparatively uniform stroke width."
        }[style],
        "requirements": [
            "Return complete ordered strokes and normalized 1..9 grid geometry.",
            "Use type names present in the supplied inventory where possible.",
            "For compound strokes include ordered segments.",
            "Do not copy Kaishu unchanged unless justified by the character/style.",
            "Do not fabricate evidence references.",
            "List uncertain decisions in style_notes."
        ]
    }
    result = llm.complete_json(SYSTEM_PROMPT, json.dumps(user, ensure_ascii=False))
    if not isinstance(result, dict):
        raise ValueError("LLM response must be a JSON object.")
    return result


def render_svg(document, output_path, size=1024):
    """Render using the style-aware CWSR brush-trajectory simulator."""
    save_svg(document, str(output_path), size=size)
    return Path(output_path)


def render_png(svg_path, png_path):
    try:
        import cairosvg
    except ImportError:
        return None
    cairosvg.svg2png(url=str(svg_path), write_to=str(png_path))
    return Path(png_path)

def generate_character(root, character, output_dir, styles=STYLES, llm=None, size=1024):
    if len(character) != 1 or not (("\u3400" <= character <= "\u9fff") or ("\uf900" <= character <= "\ufaff")):
        raise ValueError("This first version expects one CJK Chinese character per run.")
    kaishu_source, kaishu_source_path = load_source_template(root, character, "kaishu")
    inventory = load_stroke_inventory()
    if llm is None:
        missing_styles = [normalize_style(s) for s in styles
                          if load_source_template(root, character, normalize_style(s))[0] is None]
        if missing_styles:
            names = ", ".join(missing_styles)
            raise ValueError(
                f"No style-specific template exists for {character!r}: {names}. "
                "The generator will not reuse Kaishu topology for another script. "
                "Use --llm to create candidate notation or add reviewed templates."
            )
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "framework": "CWSR",
        "task": "automatic_character_notation_and_rendering",
        "character": character,
        "styles": [],
        "image_generation": "SVG rendered from the generated CWSR notation; PNG conversion attempted when CairoSVG is installed.",
        "overall_validation": "not_validated"
    }
    for style_value in styles:
        style = normalize_style(style_value)
        style_source, style_source_path = load_source_template(root, character, style)
        if style_source is not None:
            payload = _fallback_style_payload(style_source, style)
            method = f"reviewed_or_local_{style}_template" if style != "kaishu" else "source_kaishu_template"
        elif llm is not None:
            payload = _llm_payload(llm, character, style, kaishu_source, inventory)
            method = "llm_generated_candidate"
        else:
            raise ValueError(
                f"No {style} template exists for {character!r}. Refusing to reuse Kaishu topology. "
                "Use --llm or supply a reviewed style-specific template."
            )
        source_path = style_source_path or kaishu_source_path
        provenance = {
            "method": method,
            "source_template": str(source_path.relative_to(root)) if source_path else None,
            "llm_used": llm is not None,
            "evidence_refs": [],
            "notes": "Candidate output; expert/reference validation is still required."
        }
        doc = _normalise_notation(character, style, payload, provenance)
        stem = f"{character}_{style}"
        notation_path = output_dir / f"{stem}.cwsr.json"
        svg_path = output_dir / f"{stem}.svg"
        png_path = output_dir / f"{stem}.png"
        notation_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
        render_svg(doc, svg_path, size=size)
        png_result = render_png(svg_path, png_path)
        manifest["styles"].append({
            "style": style, "notation": notation_path.name,
            "svg": svg_path.name, "png": png_result.name if png_result else None,
            "stroke_count": len(doc["payload"]["strokes"]),
            "generation_method": method,
            "validation": doc["validation"]["status"]
        })
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return manifest

def main():
    parser = argparse.ArgumentParser(
        description="Generate CWSR notation for a Chinese character, then render SVG/PNG images."
    )
    parser.add_argument("character", help="One Chinese character, e.g. 永")
    parser.add_argument("--styles", default="all", help="all or comma-separated style IDs")
    parser.add_argument("--output", default=None, help="Output directory")
    parser.add_argument("--llm", action="store_true", help="Generate style-specific notation with the configured LLM.")
    parser.add_argument("--base-url", default=None)
    parser.add_argument("--model", default=None)
    parser.add_argument("--api-key-env", default="CWSR_LLM_API_KEY")
    parser.add_argument("--size", type=int, default=1024)
    args = parser.parse_args()
    styles = STYLES if args.styles.strip().lower() == "all" else tuple(
        normalize_style(x) for x in args.styles.split(",") if x.strip()
    )
    if not styles:
        parser.error("At least one style is required.")
    llm = OpenAICompatibleLLM(
        base_url=args.base_url, model=args.model, api_key_env=args.api_key_env
    ) if args.llm else None
    root = Path(__file__).resolve().parents[1]
    output = Path(args.output) if args.output else root / "generated" / args.character
    try:
        manifest = generate_character(root, args.character, output, styles, llm, args.size)
    except (ValueError, LLMUnavailable) as exc:
        parser.error(str(exc))
    print(f"Generated CWSR notation and images for {args.character}:")
    for item in manifest["styles"]:
        print(f"  {item['style']}: {item['notation']} -> {item['svg']}"
              + (f" + {item['png']}" if item["png"] else ""))
    print("All outputs are candidates marked not_validated.")

if __name__ == "__main__":
    main()
