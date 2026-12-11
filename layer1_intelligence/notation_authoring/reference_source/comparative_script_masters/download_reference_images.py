#!/usr/bin/env python3
"""Download the four documented comparative calligraphy reference files.

Run from any directory:
    python path/to/download_reference_images.py

The files are saved beside this script in images/. This script does not
transcribe strokes or infer performance data.
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "reference_images.json"
OUT = HERE / "images"


def main() -> int:
    records = json.loads(MANIFEST.read_text(encoding="utf-8"))["items"]
    OUT.mkdir(parents=True, exist_ok=True)
    failures = []

    for item in records:
        url = item["download_url"]
        target = OUT / item["local_filename"]
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "CalligraphyResearchReferenceDownloader/1.0"},
        )
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                data = response.read()
                content_type = response.headers.get("Content-Type", "")
            if not data:
                raise ValueError("empty response")
            if "text/html" in content_type.lower():
                raise ValueError(
                    "received an HTML page, not the image/PDF; use the official "
                    "source page to download the asset manually"
                )
            target.write_bytes(data)
            print(f"DOWNLOADED {target.name}: {len(data):,} bytes ({content_type})")
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            failures.append((target.name, str(exc)))
            print(f"FAILED {target.name}: {exc}", file=sys.stderr)

    if failures:
        print("\nSome downloads need manual retrieval:", file=sys.stderr)
        for name, reason in failures:
            print(f"- {name}: {reason}", file=sys.stderr)
        return 1
    print(f"\nAll {len(records)} reference files downloaded to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
