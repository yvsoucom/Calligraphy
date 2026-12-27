"""Public hierarchical CRS simulator; accepts a CRS dictionary or JSON path."""
import argparse
import json
from pathlib import Path
from layer3_implementation.crs.validation import validate_crs_instance
from .context import RunContext
from .work import realize_work
from .rendering import render_svg, render_png as render_png_file
from .report import build_report


class CRSCalligraphySimulationError(ValueError):
    pass


def load_crs_instance(value):
    if isinstance(value, (str, Path)):
        try:
            return json.loads(Path(value).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise CRSCalligraphySimulationError(f"cannot load CRS JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise CRSCalligraphySimulationError("CRS input must be an object or JSON path")
    return value


def simulate_crs_instance(crs_instance, output_dir, *, render_png=True, profile=None, render_png_output=None):
    crs = load_crs_instance(crs_instance)
    try:
        validate_crs_instance(crs)
        context = RunContext.build(crs, profile)
        hierarchy = crs.get("realization_hierarchy")
        if not isinstance(hierarchy, dict) or not hierarchy.get("pages"):
            raise ValueError("realization_hierarchy must contain pages")
        output_page = (profile or {}).get("output_page") if isinstance(profile, dict) else None
        work = realize_work(hierarchy, context, output_page=output_page)
        if not any(stroke for page in work["pages"] for line in page["lines"]
                   for char in line["characters"] for stroke in char["strokes"]):
            raise ValueError("no stroke events in CRS hierarchy")
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        svg_path = out / "libai_jingyesi_crs_simulation.svg"
        svg = render_svg(work)
        svg_path.write_bytes(svg)
        png_enabled = render_png if render_png_output is None else render_png_output
        png_path = render_png_file(svg, out / "libai_jingyesi_crs_simulation.png") if png_enabled else None
        report = build_report(crs, context, work, svg_path, svg, png_path, profile)
        (out / "libai_jingyesi_crs_simulation.report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return report
    except CRSCalligraphySimulationError:
        raise
    except Exception as exc:
        raise CRSCalligraphySimulationError(str(exc)) from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--crs", required=True)
    parser.add_argument("--output-dir", default="artifacts/calligraphy/libai_jingyesi")
    parser.add_argument("--no-png", action="store_true")
    args = parser.parse_args()
    report = simulate_crs_instance(args.crs, args.output_dir, render_png=not args.no_png)
    print(json.dumps(report["summary"], ensure_ascii=False, sort_keys=True))
    print(f"Execution report: {Path(args.output_dir) / 'libai_jingyesi_crs_simulation.report.json'}")


if __name__ == "__main__":
    main()
