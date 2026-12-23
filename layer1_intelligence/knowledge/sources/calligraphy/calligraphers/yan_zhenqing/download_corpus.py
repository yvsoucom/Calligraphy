# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

#!/usr/bin/env python3
"""Download rights-cleared starter images for the Yan Zhenqing study corpus.

Run from the repository root:
    python layer1_intelligence/knowledge/sources/calligraphy/calligraphers/yan_zhenqing/download_corpus.py

Only corpus records with download_allowed=true are downloaded. Original source
files are kept unchanged; SHA-256 and retrieval metadata are written to
download_report.json. Each image is stored under its work's images/ directory.
"""
from __future__ import annotations

import hashlib
import json
import mimetypes
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "corpus.json"
WORK_ROOT = HERE / "works"
REPORT = HERE / "download_report.json"
USER_AGENT = "CalligraphyResearchCorpusDownloader/1.2 (source attribution preserved)"


def request_bytes(url: str) -> tuple[bytes, str]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=90) as response:
        payload = response.read()
        content_type = response.headers.get("Content-Type", "")
    if not payload:
        raise ValueError("empty response")
    if "text/html" in content_type.lower():
        raise ValueError(f"expected image bytes, received {content_type}")
    return payload, content_type


def get_image_url(record: dict) -> tuple[str, str]:
    if record.get("api_url"):
        metadata, _ = request_bytes(record["api_url"])
        obj = json.loads(metadata.decode("utf-8"))
        image_url = obj.get("primaryImage")
        if not image_url:
            raise ValueError("Met API record has no primaryImage")
        return image_url, image_url
    url = record.get("download_url")
    if not url:
        raise ValueError("no download_url or api_url configured")
    return url, url


def image_extension(payload: bytes, content_type: str, url: str) -> str:
    if payload.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if payload.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if payload.startswith((b"II*\x00", b"MM\x00*")):
        return ".tif"
    guessed = mimetypes.guess_extension(content_type.split(";", 1)[0].strip())
    if guessed in {".jpg", ".jpeg", ".png", ".tif", ".tiff"}:
        return ".jpg" if guessed == ".jpeg" else guessed
    raise ValueError(f"unrecognized image format (content-type={content_type}, url={url})")


def main() -> int:
    corpus = json.loads(MANIFEST.read_text(encoding="utf-8"))
    report = {
        "corpus_id": corpus["corpus_id"],
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "records": [],
    }
    failures = 0
    for record in corpus["works"]:
        if not record.get("download_allowed", False):
            report["records"].append({
                "work_id": record["id"], "status": "skipped_rights_or_review_pending",
                "source_page": record["source_page"],
            })
            continue
        try:
            url, source_url = get_image_url(record)
            payload, content_type = request_bytes(url)
            ext = image_extension(payload, content_type, url)
            target_dir = WORK_ROOT / record["id"] / "images"
            target_dir.mkdir(parents=True, exist_ok=True)
            target = target_dir / (record["id"] + ext)
            if target.exists():
                expected = (record.get("local_asset") or {}).get("sha256")
                existing_digest = hashlib.sha256(target.read_bytes()).hexdigest()
                if expected and existing_digest == expected:
                    report["records"].append({
                        "work_id": record["id"], "status": "already_present_verified",
                        "source_page": record["source_page"],
                        "local_path": str(target.relative_to(HERE)),
                        "bytes": target.stat().st_size, "sha256": existing_digest,
                        "license": record["license"], "attribution": record["attribution"],
                    })
                    print(f"ALREADY PRESENT {record['id']}: sha256={existing_digest}")
                    continue
                raise FileExistsError(f"refusing to overwrite existing source asset with unverified/different hash: {target}")
            target.write_bytes(payload)
            digest = hashlib.sha256(payload).hexdigest()
            report["records"].append({
                "work_id": record["id"], "status": "downloaded",
                "source_page": record["source_page"], "retrieval_url": source_url,
                "local_path": str(target.relative_to(HERE)),
                "content_type": content_type, "bytes": len(payload),
                "sha256": digest, "license": record["license"],
                "attribution": record["attribution"],
            })
            print(f"DOWNLOADED {record['id']}: {len(payload):,} bytes sha256={digest}")
        except (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
            failures += 1
            report["records"].append({
                "work_id": record["id"], "status": "download_failed",
                "source_page": record["source_page"], "error": str(exc),
            })
            print(f"FAILED {record['id']}: {exc}", file=sys.stderr)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Report: {REPORT}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
