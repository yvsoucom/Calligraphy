"""Bounded visual tuning for the He Shaoji 門 Lishu benchmark.

The reference image is consumed only by the evaluator. Its pixels and crop
coordinates are never passed to semantic analysis or path generation.
Requires Pillow and CairoSVG for local image comparison.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import random
from pathlib import Path
from typing import Any

from PIL import Image

from real_calligraphy.generation import generate_character

PARAMETER_VALUES = {
    "width": (1.0, 1.15, 1.3),
    "horizontal_width_multiplier": (1.0, 1.12, 1.24),
    "rightward_shear": (0.0, 0.035, 0.07),
    "ink": (0.12, 0.22, 0.32),
    "pressure": (0.08, 0.16, 0.24),
    "turn_gain": (0.05, 0.115, 0.18),
}


def _binary_mask(image: Image.Image, threshold: int) -> Image.Image:
    gray = image.convert("L")
    return gray.point(lambda value: 255 if value < threshold else 0)


def _normalized_mask(mask: Image.Image, size: int = 128) -> tuple[Image.Image, float]:
    bounds = mask.getbbox()
    if bounds is None:
        raise ValueError("reference or generated image contains no dark ink pixels")
    crop = mask.crop(bounds)
    aspect = crop.width / max(1, crop.height)
    scale = min((size - 8) / crop.width, (size - 8) / crop.height)
    width = max(1, round(crop.width * scale))
    height = max(1, round(crop.height * scale))
    resized = crop.resize((width, height), Image.Resampling.NEAREST)
    canvas = Image.new("L", (size, size), 0)
    canvas.paste(resized, ((size - width) // 2, (size - height) // 2))
    return canvas, aspect


def _score(reference: Image.Image, candidate: Image.Image) -> dict[str, float]:
    ref, ref_aspect = _normalized_mask(reference)
    cand, cand_aspect = _normalized_mask(candidate)
    ref_pixels = list(ref.getdata())
    cand_pixels = list(cand.getdata())
    intersection = sum(1 for a, b in zip(ref_pixels, cand_pixels) if a and b)
    union = sum(1 for a, b in zip(ref_pixels, cand_pixels) if a or b)
    iou = intersection / max(1, union)

    size = ref.width
    projection_errors = []
    for axis in ("row", "column"):
        for index in range(size):
            if axis == "row":
                start, end = index * size, (index + 1) * size
            else:
                start, end = index, size * size
            if axis == "row":
                ref_count = sum(1 for value in ref_pixels[start:end] if value)
                cand_count = sum(1 for value in cand_pixels[start:end] if value)
            else:
                ref_count = sum(1 for offset in range(0, size * size, size)
                                if ref_pixels[offset + index])
                cand_count = sum(1 for offset in range(0, size * size, size)
                                 if cand_pixels[offset + index])
            projection_errors.append(abs(ref_count - cand_count) / size)
    projection_similarity = max(0.0, 1.0 - sum(projection_errors) / len(projection_errors))
    aspect_similarity = math.exp(-2.0 * abs(math.log(max(1e-6, cand_aspect / ref_aspect))))
    combined = 0.65 * iou + 0.20 * projection_similarity + 0.15 * aspect_similarity
    return {
        "score": combined,
        "silhouette_iou": iou,
        "projection_similarity": projection_similarity,
        "aspect_similarity": aspect_similarity,
        "reference_aspect_ratio": ref_aspect,
        "candidate_aspect_ratio": cand_aspect,
    }


def _load_reference(image_path: Path, annotations_path: Path, threshold: int) -> tuple[Image.Image, list[int]]:
    annotations = json.loads(annotations_path.read_text(encoding="utf-8"))
    region = annotations["glyph_regions"][0]
    bbox = region.get("tight_ink_bbox_xyxy")
    if not bbox or len(bbox) != 4:
        raise ValueError("the first glyph annotation must contain tight_ink_bbox_xyxy")
    with Image.open(image_path) as image:
        crop = image.crop(tuple(bbox))
    return _binary_mask(crop, threshold), list(bbox)


def optimize(
    reference_image: Path,
    annotations: Path,
    output_dir: Path,
    *,
    trials: int = 48,
    seed: int = 42,
    threshold: int = 140,
) -> dict[str, Any]:
    try:
        import cairosvg
    except ImportError as exc:
        raise RuntimeError("Install CairoSVG to rasterize SVG candidates: python -m pip install CairoSVG") from exc

    reference, bbox = _load_reference(reference_image, annotations, threshold)
    rng = random.Random(seed)
    keys = tuple(PARAMETER_VALUES)
    combinations = list(itertools.product(*(PARAMETER_VALUES[key] for key in keys)))
    rng.shuffle(combinations)
    selected = combinations[:max(1, min(trials, len(combinations)))]
    output_dir.mkdir(parents=True, exist_ok=True)
    results = []

    for index, values in enumerate(selected):
        overrides = dict(zip(keys, values))
        generated = generate_character(
            "門", "lishu", tradition="Han clerical-script convention",
            seed=seed, render=True,
            master_profile_id="he_shaoji_kong_zhou",
            master_profile_overrides=overrides,
        )
        visual = generated["visual_rendering"]
        png_bytes = cairosvg.svg2png(
            bytestring=visual["svg"].encode("utf-8"),
            output_width=256, output_height=256,
        )
        from io import BytesIO
        with Image.open(BytesIO(png_bytes)) as raster:
            candidate_mask = _binary_mask(raster, threshold)
        metrics = _score(reference, candidate_mask)
        record = {
            "trial": index,
            "candidate_file": f"candidate_{index:03d}.svg",
            "seed": seed,
            "parameters": overrides,
            **metrics,
            "evidence_status": generated["evidence_status"],
            "visual_status": visual["visual_status"],
            "reference_geometry_used_for_generation": False,
        }
        results.append(record)
        (output_dir / f"candidate_{index:03d}.svg").write_text(
            visual["svg"], encoding="utf-8"
        )

    results.sort(key=lambda item: item["score"], reverse=True)
    summary = {
        "optimizer_version": "master-profile-bounded-search-0.1",
        "benchmark_id": "lishu_he_shaoji_kong_zhou_stele_1860",
        "character": "門",
        "reference_image": reference_image.name,
        "reference_bbox_xyxy": bbox,
        "threshold": threshold,
        "seed": seed,
        "trials": len(results),
        "search_space": {key: list(values) for key, values in PARAMETER_VALUES.items()},
        "objective": "0.65 silhouette IoU + 0.20 row/column projection similarity + 0.15 aspect similarity",
        "best_candidate": results[0],
        "results": results,
        "acceptance": "visual proxy ranking only; expert review and multi-character validation required",
        "limitations": [
            "Reference pixels are used only for independent evaluation, never for generation paths.",
            "Silhouette similarity is not a measure of historical brush motion, pressure, speed, or ink chemistry.",
            "The semantic sequence and role map are provisional canonical Lishu conventions, not a verified He Shaoji stroke record.",
            "Do not accept the top score automatically; review glyph legibility and structure.",
        ],
    }
    (output_dir / "optimization_results.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (output_dir / "best_candidate.svg").write_text(
        (output_dir / results[0]["candidate_file"]).read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-image", required=True, type=Path)
    parser.add_argument("--annotations", type=Path, default=Path(
        "reference_data/master_calligraphers/he_shaoji_kong_zhou_image_annotations.json"
    ))
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/he_shaoji_men_tuning"))
    parser.add_argument("--trials", type=int, default=48)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--threshold", type=int, default=140)
    args = parser.parse_args()
    result = optimize(
        args.reference_image, args.annotations, args.output_dir,
        trials=args.trials, seed=args.seed, threshold=args.threshold,
    )
    print(json.dumps({
        "best_score": result["best_candidate"]["score"],
        "best_parameters": result["best_candidate"]["parameters"],
        "output_dir": str(args.output_dir),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
