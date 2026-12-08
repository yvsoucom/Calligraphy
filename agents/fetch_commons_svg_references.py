#!/usr/bin/env python3
"""Fetch the five Commons SVG references for 龍 with provenance.

The SVGs are vector glyph representations, not historical brush trajectories.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from urllib.parse import quote
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "reference_data" / "龍" / "commons_svg_references.json"
DEFAULT_OUTPUT = ROOT / "reference_sources" / "commons_long_svg"

def fetch(url: str, timeout: float, retries: int) -> bytes:
    last_error = None
    for attempt in range(retries + 1):
        request_url = quote(url, safe=":/?=&%")
        request = Request(
            request_url,
            headers={
                "User-Agent": "CWSR-reference-research/1.0 (academic research; contact via repository)",
                "Accept": "image/svg+xml,application/xml,text/xml,*/*",
            },
        )
        try:
            with urlopen(request, timeout=timeout) as response:
                payload = response.read()
            if b"<svg" not in payload[:8192] and b":svg" not in payload[:8192]:
                raise ValueError(f"Response is not recognisable SVG content: {url}")
            ET.fromstring(payload)
            return payload
        except (HTTPError, URLError, TimeoutError, OSError, ValueError, ET.ParseError) as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(min(2 ** attempt, 8))
    raise RuntimeError(f"Unable to retrieve {url}: {last_error}")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--retries", type=int, default=2)
    args = parser.parse_args()

    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    provenance = {
        "character": data["character"],
        "unicode": data["unicode"],
        "source_host": data["source_host"],
        "interpretation_warning": data["interpretation_policy"]["svg_paths_do_not_mean"],
        "downloads": [],
    }

    failures = 0
    for item in data["references"]:
        filename = item["filename"]
        destination = args.output_dir / filename
        try:
            payload = fetch(item["download_url"], args.timeout, args.retries)
            destination.write_bytes(payload)
            root = ET.fromstring(payload)
            view_box = root.attrib.get("viewBox")
            width = root.attrib.get("width")
            height = root.attrib.get("height")
            paths = sum(1 for node in root.iter() if node.tag.rsplit("}", 1)[-1] == "path")
            record = {
                **item,
                "local_file": str(destination),
                "bytes": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest(),
                "svg_viewBox": view_box,
                "svg_width": width,
                "svg_height": height,
                "path_element_count": paths,
                "download_status": "downloaded_and_xml_parsed",
            }
            print(f"OK {item['style']}: {destination} ({len(payload)} bytes; {paths} paths)")
        except Exception as exc:
            failures += 1
            record = {**item, "download_status": "failed", "error": str(exc)}
            print(f"FAILED {item['style']}: {exc}", file=sys.stderr)
        provenance["downloads"].append(record)

    provenance_path = args.output_dir / "provenance.json"
    provenance_path.write_text(
        json.dumps(provenance, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Provenance: {provenance_path}")
    return 1 if failures else 0

if __name__ == "__main__":
    raise SystemExit(main())
