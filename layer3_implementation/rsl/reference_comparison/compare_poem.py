# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
"""Reference-aligned, multilevel comparison for a complete CWSR poem.

Dependencies: Pillow and NumPy. This module deliberately requires an immutable
reference image and explicit per-character crop boxes. It never treats a
generated image as ground truth and never fabricates missing stroke labels.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_foreground(path: str | Path, threshold: int | None = None) -> np.ndarray:
    image = Image.open(path).convert("L")
    pixels = np.asarray(image, dtype=np.uint8)
    border = np.concatenate((pixels[0], pixels[-1], pixels[:, 0], pixels[:, -1]))
    background = int(np.median(border))
    distance = np.abs(pixels.astype(np.int16) - background)
    if threshold is None:
        # Robust fixed contrast threshold; callers may override for unusual scans.
        threshold = max(12, int(np.percentile(distance, 75) * 0.35))
    mask = distance >= threshold
    if not mask.any():
        raise ValueError(f"No foreground detected in {path}")
    return mask


def crop_and_register(mask: np.ndarray, bbox: list[int] | None, size: int = 256) -> np.ndarray:
    if bbox is not None:
        x0, y0, x1, y1 = map(int, bbox)
        if not (0 <= x0 < x1 <= mask.shape[1] and 0 <= y0 < y1 <= mask.shape[0]):
            raise ValueError(f"Invalid crop box: {bbox}")
        mask = mask[y0:y1, x0:x1]
    ys, xs = np.where(mask)
    if not len(xs):
        raise ValueError("Crop contains no foreground")
    # Translation + uniform scale only; preserve character aspect ratio.
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    tight = mask[y0:y1, x0:x1]
    h, w = tight.shape
    scale = (size * 0.82) / max(h, w)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    resized = Image.fromarray((tight * 255).astype("uint8")).resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("L", (size, size), 0)
    canvas.paste(resized, ((size - nw) // 2, (size - nh) // 2))
    return np.asarray(canvas) >= 128


def iou(a: np.ndarray, b: np.ndarray) -> float:
    union = np.logical_or(a, b).sum()
    return float(np.logical_and(a, b).sum() / union) if union else 1.0


def projection_similarity(a: np.ndarray, b: np.ndarray) -> float:
    scores = []
    for axis in (0, 1):
        x, y = a.sum(axis=axis).astype(float), b.sum(axis=axis).astype(float)
        denom = np.linalg.norm(x) * np.linalg.norm(y)
        scores.append(float(np.dot(x, y) / denom) if denom else 1.0)
    return sum(scores) / len(scores)


def chamfer_similarity(a: np.ndarray, b: np.ndarray) -> float:
    # Exact distance transform without SciPy: nearest foreground pixel search
    # is intentionally simple and adequate for 256x256 research prototypes.
    pa, pb = np.argwhere(a), np.argwhere(b)
    if not len(pa) or not len(pb):
        return 0.0
    def directed(src, dst):
        total = 0.0
        for start in range(0, len(src), 256):
            block = src[start:start + 256]
            d2 = ((block[:, None, :] - dst[None, :, :]) ** 2).sum(axis=2)
            total += np.sqrt(d2.min(axis=1)).sum()
        return total / len(src)
    distance = (directed(pa, pb) + directed(pb, pa)) / 2
    return float(math.exp(-distance / math.hypot(*a.shape)))


def compare_masks(reference: np.ndarray, candidate: np.ndarray) -> dict:
    if reference.shape != candidate.shape:
        raise ValueError("Masks must be registered to the same canvas")
    metrics = {
        "silhouette_iou": iou(reference, candidate),
        "chamfer_similarity": chamfer_similarity(reference, candidate),
        "projection_similarity": projection_similarity(reference, candidate),
    }
    weights = {"silhouette_iou": 0.40, "chamfer_similarity": 0.35, "projection_similarity": 0.25}
    metrics["composite_similarity"] = sum(metrics[k] * weights[k] for k in weights)
    return metrics


def compare_poem(reference_path: str | Path, candidate_path: str | Path,
                 crop_manifest: dict, output_path: str | Path) -> dict:
    reference_path, candidate_path = Path(reference_path), Path(candidate_path)
    reference_hash = sha256_file(reference_path)
    candidate_hash = sha256_file(candidate_path)
    expected_reference_hash = crop_manifest.get("reference_sha256") or crop_manifest.get("reference_asset", {}).get("sha256")
    if expected_reference_hash not in (None, reference_hash):
        raise ValueError("Reference hash differs from immutable crop manifest")
    ref = load_foreground(reference_path)
    cand = load_foreground(candidate_path)
    page_metrics = compare_masks(crop_and_register(ref, None), crop_and_register(cand, None))
    characters = []
    for item in crop_manifest.get("characters", []):
        bbox = item.get("reference_bbox")
        cbbox = item.get("candidate_bbox")
        if bbox is None or cbbox is None:
            characters.append({"glyph": item["glyph"], "status": "unresolved_crop"})
            continue
        rmask = crop_and_register(ref, bbox)
        cmask = crop_and_register(cand, cbbox)
        characters.append({"glyph": item["glyph"], "status": "compared",
                           "metrics": compare_masks(rmask, cmask)})
    line_groups = {}
    for item, record in zip(crop_manifest.get("characters", []), characters):
        if record.get("status") != "compared":
            continue
        line_groups.setdefault(str(item.get("line_index", 1)), []).append(record["metrics"])
    line_metrics = {}
    for line_id, records in line_groups.items():
        keys = set.intersection(*(set(record) for record in records))
        line_metrics[line_id] = {key: float(np.mean([record[key] for record in records]))
                                 for key in sorted(keys)}
    result = {
        "artifact_type": "whole_poem_reference_comparison",
        "version": "0.1.0",
        "reference": {"path": str(reference_path), "sha256": reference_hash, "immutable": True},
        "candidate": {"path": str(candidate_path), "sha256": candidate_hash},
        "registration": "foreground_bbox_uniform_scale_translate",
        "whole_work": page_metrics,
        "lines": line_metrics,
        "characters": characters,
        "limitations": [
            "No component/stroke metric is emitted without explicit trustworthy segmentation/correspondence.",
            "Similarity is geometric, not a judgment of historical authenticity or artistic quality.",
            "Machine findings require human review before changing verified knowledge."
        ]
    }
    Path(output_path).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result
