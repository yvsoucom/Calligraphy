"""Ingest a locally downloaded, rights-reviewed calligraphy exemplar.

Copyright (c) 2024-2026 Lican Huang and Rui Huang
Conception: Rui Huang | Implementation: Lican Huang
"""
from __future__ import annotations
import argparse, json, shutil
from pathlib import Path
from datetime import datetime, timezone

STYLES = ("kaishu", "xingshu", "caoshu", "lishu", "zhuanshu")

def ingest(character: str, style: str, image: Path, source_url: str,
           artist: str, work: str, rights: str, output_root: Path) -> Path:
    if len(character) != 1:
        raise ValueError("character must be exactly one CJK character")
    if style not in STYLES:
        raise ValueError(f"style must be one of: {', '.join(STYLES)}")
    if not image.is_file():
        raise FileNotFoundError(image)
    if not source_url.strip() or not rights.strip():
        raise ValueError("source_url and rights status are required; use 'permission pending' if not yet cleared")
    target_dir = output_root / character / style / "images"
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / image.name
    shutil.copy2(image, target)
    metadata = {
        "character": character, "style": style,
        "image_file": target.name,
        "source_url": source_url, "artist": artist or None, "work": work or None,
        "rights_status": rights,
        "ingested_at": datetime.now(timezone.utc).isoformat(),
        "usage_warning": "Do not redistribute unless rights_status explicitly confirms permission/license for redistribution.",
        "analysis_status": "not_analyzed",
        "stroke_annotation_status": "pending_human_review"
    }
    meta_path = target.with_suffix(target.suffix + ".metadata.json")
    meta_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    return target

def main():
    p = argparse.ArgumentParser(description="Add one source image to a CWSR style-specific reference set.")
    p.add_argument("character"); p.add_argument("style", choices=STYLES); p.add_argument("image", type=Path)
    p.add_argument("--source-url", required=True); p.add_argument("--artist", default=""); p.add_argument("--work", default="")
    p.add_argument("--rights", required=True, help="e.g. CC BY-SA 3.0, public domain, permission pending")
    p.add_argument("--output-root", type=Path, default=Path("reference_data"))
    a = p.parse_args()
    print(ingest(a.character, a.style, a.image, a.source_url, a.artist, a.work, a.rights, a.output_root))
if __name__ == "__main__": main()
