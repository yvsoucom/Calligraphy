"""Create a normalized mask and conservative geometry report for a calligraphy image.

This performs image preparation only. It does NOT infer stroke order or recover the
original brush trajectory from a static raster image.
"""
from __future__ import annotations
import argparse, json
from collections import deque
from pathlib import Path
from PIL import Image, ImageOps, ImageFilter


def analyze(image_path: Path, output_dir: Path, threshold: int = 190) -> dict:
    image = Image.open(image_path).convert("L")
    image = ImageOps.autocontrast(image)
    # Otsu-like simple threshold is intentionally user-adjustable.
    mask = image.point(lambda value: 255 if value < threshold else 0)
    bbox = mask.getbbox()
    if bbox is None:
        raise ValueError("No dark foreground found; adjust threshold or check the image.")
    cropped = mask.crop(bbox)
    output_dir.mkdir(parents=True, exist_ok=True)
    normalized_path = output_dir / (image_path.stem + "_binary.png")
    cropped.save(normalized_path)
    # Connected components are only image regions; touching strokes can merge.
    px = cropped.load(); width, height = cropped.size
    seen = bytearray(width * height)
    components = []
    for y in range(height):
        for x in range(width):
            index = y * width + x
            if seen[index] or px[x, y] == 0:
                continue
            q = deque([(x, y)]); seen[index] = 1
            minx = maxx = x; miny = maxy = y; area = 0
            while q:
                cx, cy = q.popleft(); area += 1
                minx=min(minx,cx); maxx=max(maxx,cx); miny=min(miny,cy); maxy=max(maxy,cy)
                for nx, ny in ((cx-1,cy),(cx+1,cy),(cx,cy-1),(cx,cy+1)):
                    if 0 <= nx < width and 0 <= ny < height:
                        ni = ny*width+nx
                        if not seen[ni] and px[nx,ny] != 0:
                            seen[ni]=1; q.append((nx,ny))
            components.append({"bbox":[minx,miny,maxx+1,maxy+1],"area_pixels":area})
    report = {
        "input_image": str(image_path), "normalized_mask": str(normalized_path),
        "original_size": list(image.size), "foreground_bbox_original": list(bbox),
        "normalized_size": [width,height], "threshold": threshold,
        "connected_component_count": len(components), "components": components,
        "limitations": [
            "Connected components are not equivalent to calligraphic strokes.",
            "Touching or connected strokes may appear as one component.",
            "Stroke order, centerline, pressure, speed and brush angle cannot be reliably recovered from a final static image alone.",
            "Human or expert-guided annotation is required before treating trajectories as ground truth."
        ],
        "status": "image_preprocessed_stroke_annotation_pending"
    }
    (output_dir / (image_path.stem + "_analysis.json")).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description="Normalize a calligraphy image and report foreground components.")
    p.add_argument("image", type=Path); p.add_argument("--output-dir", type=Path, default=Path("reference_analysis"))
    p.add_argument("--threshold", type=int, default=190)
    a=p.parse_args(); report=analyze(a.image,a.output_dir,a.threshold)
    print(f"Prepared mask: {report['normalized_mask']}")
    print(f"Connected image regions: {report['connected_component_count']} (not a stroke count)")
if __name__ == "__main__": main()
