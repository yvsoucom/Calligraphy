"""Fetch the openly licensed 龍 script comparison chart with attribution metadata.

Copyright (c) 2024-2026 Lican Huang and Rui Huang
Conception: Rui Huang | Implementation: Lican Huang
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
from urllib.request import Request, urlopen

URL = "https://upload.wikimedia.org/wikipedia/commons/b/b8/Chinese_character_%E9%BE%8D_-_Dragon-Syaoran.png"
ATTRIBUTION = {
    "title": "Chinese character 龍 - Dragon-Syaoran.png",
    "author": "Syaoran",
    "source": "https://commons.wikimedia.org/wiki/File:Chinese_character_%E9%BE%8D_-_Dragon-Syaoran.png",
    "license": "CC BY-SA 3.0 (the file page also offers GFDL)",
    "license_url": "https://creativecommons.org/licenses/by-sa/3.0/",
    "changes": "No changes made to the downloaded source image.",
    "note": "A script comparison chart, not a set of five verified brush-trajectory recordings."
}

def fetch(output: Path) -> Path:
    output.parent.mkdir(parents=True, exist_ok=True)
    request = Request(URL, headers={"User-Agent": "CWSR-reference-research/0.1 (educational research)"})
    with urlopen(request, timeout=30) as response:
        content_type = response.headers.get("Content-Type", "")
        data = response.read()
    if not content_type.lower().startswith("image/") or not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("The source did not return the expected PNG image.")
    output.write_bytes(data)
    output.with_suffix(".attribution.json").write_text(json.dumps(ATTRIBUTION, ensure_ascii=False, indent=2), encoding="utf-8")
    return output

def main():
    parser = argparse.ArgumentParser(description="Download the CC BY-SA 龍 script comparison chart.")
    parser.add_argument("--output", default="reference_data/龍/comparison_chart/Chinese_character_Long_Dragon-Syaoran.png")
    args = parser.parse_args()
    path = fetch(Path(args.output))
    print(f"Downloaded: {path}")
    print(f"Attribution: {path.with_suffix('.attribution.json')}")

if __name__ == "__main__": main()
