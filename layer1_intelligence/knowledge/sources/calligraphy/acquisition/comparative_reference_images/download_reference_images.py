# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

#!/usr/bin/env python3
"""Conservative downloader for comparative calligraphy references.

No downloads occur unless the corresponding catalogue record explicitly sets
"download_allowed": true after asset-level rights review.
"""
from __future__ import annotations

import hashlib
import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

CALLIGRAPHY_ROOT = Path(__file__).resolve().parents[2]
MANIFEST = CALLIGRAPHY_ROOT / "catalogues" / "comparative_exemplars.json"
WORK_BY_ID = {
    "yan_zhenqing_duobao_pagoda": ("yan_zhenqing", "duobao_pagoda_stele_met"),
    "huaisu_autobiography": ("huaisu", "autobiography"),
    "he_shaoji_clerical": ("he_shaoji", "clerical_script_horizontal"),
    "deng_shiru_seal_script": ("deng_shiru", "xunzi_seal_script"),
}


def main() -> int:
    catalogue = json.loads(MANIFEST.read_text(encoding="utf-8"))
    failures = []
    for item in catalogue.get("items", []):
        if item.get("download_allowed") is not True:
            print(f"SKIP {item.get('id')}: asset-level download permission not approved")
            continue
        if item.get("id") not in WORK_BY_ID:
            failures.append(f"unknown work mapping for {item.get('id')}")
            continue
        calligrapher_id, work_id = WORK_BY_ID[item["id"]]
        target_dir = (CALLIGRAPHY_ROOT / "calligraphers" / calligrapher_id /
                      "works" / work_id / "images")
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / item["local_filename"]
        request = urllib.request.Request(
            item["download_url"],
            headers={"User-Agent": "CalligraphyResearchReferenceDownloader/2.0"},
        )
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                payload = response.read()
                content_type = response.headers.get("Content-Type", "")
            if not payload or "text/html" in content_type.lower():
                raise ValueError(f"unexpected response content type: {content_type}")
            if target.exists():
                raise FileExistsError(f"refusing to overwrite original asset: {target}")
            target.write_bytes(payload)
            digest = hashlib.sha256(payload).hexdigest()
            print(f"DOWNLOADED {item['id']}: {len(payload):,} bytes sha256={digest}")
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            failures.append(f"{item['id']}: {exc}")
    if failures:
        print("\n".join(failures))
        return 1
    print(f"Completed at {datetime.now(timezone.utc).isoformat()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
