"""Acquire a National Palace Museum calligraphy image through its IIIF manifest.

The downloader preserves source files and provenance. It does not crop glyphs,
infer brush trajectories, or use reference contours to drive generation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

DEFAULT_MANIFEST_URL = (
    "https://digitalarchive.npm.gov.tw/Integrate/GetJson?cid=17545&dept=P"
)
DEFAULT_OUTPUT = "reference_sources/master_calligraphers/he_shaoji_zhangqian"
ATTRIBUTION = (
    "清何紹基臨張遷碑　軸。國立故宮博物院，台北，"
    "CC BY 4.0 @ www.npm.gov.tw"
)
USER_AGENT = "CWSR-CalligraphyResearch/0.1 (IIIF source acquisition)"


def _list(value: Any) -> list[Any]:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _service_id(body: Any) -> str | None:
    """Return an IIIF Image API service id or direct image URL."""
    for candidate in _list(body):
        if not isinstance(candidate, dict):
            continue
        services = _list(candidate.get("service") or candidate.get("services"))
        for service in services:
            if isinstance(service, str):
                return service.rstrip("/")
            if isinstance(service, dict):
                identifier = service.get("id") or service.get("@id")
                if identifier:
                    return str(identifier).rstrip("/")
        identifier = candidate.get("id") or candidate.get("@id")
        if identifier:
            return str(identifier)
    return None


def extract_image_services(manifest: dict[str, Any]) -> list[str]:
    """Read canvas image services from IIIF Presentation API 2 or 3."""
    canvases: list[Any] = []
    sequences = _list(manifest.get("sequences"))
    if sequences and isinstance(sequences[0], dict):
        canvases = _list(sequences[0].get("canvases"))
    if not canvases:
        canvases = _list(manifest.get("items"))

    result: list[str] = []
    for canvas in canvases:
        if not isinstance(canvas, dict):
            continue
        found = None
        for annotation in _list(canvas.get("images")):
            if isinstance(annotation, dict):
                found = _service_id(annotation.get("resource"))
                if found:
                    break
        if not found:
            for page in _list(canvas.get("items")):
                if not isinstance(page, dict):
                    continue
                for annotation in _list(page.get("items")):
                    if isinstance(annotation, dict):
                        found = _service_id(annotation.get("body"))
                        if found:
                            break
                if found:
                    break
        if found:
            result.append(found)

    if not result and isinstance(manifest.get("manifest"), dict):
        return extract_image_services(manifest["manifest"])
    return result


def image_url_for_service(service_id: str, size: str = "max") -> str:
    parsed = urlparse(service_id)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"Refusing non-HTTPS image service: {service_id}")
    lower_path = parsed.path.lower()
    if lower_path.endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff")):
        return service_id
    base = service_id.removesuffix("/info.json").rstrip("/")
    return f"{base}/full/{size}/0/default.jpg"


def _request(url: str, timeout: int, max_bytes: int, retries: int) -> bytes:
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": USER_AGENT, "Accept": "application/json,image/jpeg,*/*"}
            )
            with urllib.request.urlopen(request, timeout=timeout) as response:
                content_length = response.headers.get("Content-Length")
                if content_length and int(content_length) > max_bytes:
                    raise ValueError(
                        f"Response is {content_length} bytes; limit is {max_bytes}"
                    )
                data = response.read(max_bytes + 1)
            if len(data) > max_bytes:
                raise ValueError(f"Response exceeded the {max_bytes}-byte safety limit")
            return data
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = exc
            if attempt < retries:
                wait = min(2 ** (attempt - 1), 8)
                print(
                    f"Request failed ({exc}); retry {attempt + 1}/{retries} in {wait}s",
                    file=sys.stderr,
                    flush=True,
                )
                time.sleep(wait)
    assert last_error is not None
    raise last_error


def _selected_pages(value: str | None, count: int) -> list[int]:
    if not value:
        return list(range(1, count + 1))
    selected: list[int] = []
    for part in value.split(","):
        try:
            number = int(part.strip())
        except ValueError as exc:
            raise ValueError(f"Invalid page number: {part!r}") from exc
        if number < 1 or number > count:
            raise ValueError(f"Page {number} is outside 1..{count}")
        if number not in selected:
            selected.append(number)
    return selected


def acquire(
    manifest_url: str = DEFAULT_MANIFEST_URL,
    output_dir: str | Path = DEFAULT_OUTPUT,
    *,
    pages: str | None = None,
    size: str = "max",
    timeout: int = 30,
    retries: int = 3,
    max_image_mb: int = 80,
) -> dict[str, Any]:
    if size not in {"max", "full"}:
        raise ValueError("size must be 'max' or 'full'")
    if timeout < 1 or retries < 1 or max_image_mb < 1:
        raise ValueError("timeout, retries, and max_image_mb must be positive")

    print(f"Fetching IIIF manifest: {manifest_url}", file=sys.stderr, flush=True)
    manifest_bytes = _request(manifest_url, timeout, 10 * 1024 * 1024, retries)
    manifest = json.loads(manifest_bytes.decode("utf-8-sig"))
    services = extract_image_services(manifest)
    if not services:
        raise ValueError(
            "Manifest contained no recognized IIIF canvas image services. "
            "Keep the manifest for inspection; do not guess image URLs."
        )

    selected = _selected_pages(pages, len(services))
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "manifest.json").write_bytes(manifest_bytes)

    downloaded = []
    max_bytes = max_image_mb * 1024 * 1024
    for page in selected:
        service = services[page - 1]
        url = image_url_for_service(service, size=size)
        print(
            f"Downloading page {page}/{len(services)}: {url}",
            file=sys.stderr,
            flush=True,
        )
        payload = _request(url, timeout, max_bytes, retries)
        if not payload.startswith(bytes.fromhex("ffd8ff")):
            raise ValueError(
                f"Page {page} did not return JPEG bytes; response saved nowhere. "
                "Inspect the manifest and image service before retrying."
            )
        filename = f"page-{page:03d}.jpg"
        (destination / filename).write_bytes(payload)
        downloaded.append({
            "canvas_number": page,
            "file": filename,
            "image_service": service,
            "image_url": url,
            "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
        })

    provenance = {
        "schema_version": "calligraphy-reference-acquisition-0.1",
        "source": {
            "institution": "National Palace Museum, Taipei",
            "catalogue_id": "17545",
            "object_number": "贈書000191N000000000",
            "work_id": "贈書00019100000",
            "title_zh": "清何紹基臨張遷碑　軸",
            "title_en": "Copying the Zhang Qian Stele",
            "artist": "He Shaoji (何紹基)",
            "script": "clerical script (隸書)",
            "catalogue_url": "https://digitalarchive.npm.gov.tw/Collection/Detail/17545?dep=P",
            "manifest_url": manifest_url,
            "catalogue_note": (
                "The museum describes this as He Shaoji's personal reinterpretation, "
                "not a faithful copy of the Han stele."
            ),
        },
        "rights": {
            "license": "CC BY 4.0",
            "attribution": ATTRIBUTION,
            "license_url": "https://creativecommons.org/licenses/by/4.0/",
            "note": (
                "The catalogue page offers a 6-megapixel CC BY 4.0 download. "
                "This script requests the IIIF maximum image; verify delivered "
                "dimensions and tier before redistribution."
            ),
        },
        "retrieval": {
            "requested_size": size,
            "retrieved_utc": None,
            "downloaded_canvases": downloaded,
        },
        "research_limits": [
            "The source is He Shaoji's Qing-period interpretation, not the Han original.",
            "The image records a finished work, not a live brush-motion trace.",
            "Do not infer exact pressure, speed, brush angle, or moisture from contours alone.",
            "Reference imagery is for independent evaluation, never direct path tracing.",
        ],
    }
    (destination / "provenance.json").write_text(
        json.dumps(provenance, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"Saved {len(downloaded)} image(s) and provenance to {destination}",
        file=sys.stderr,
        flush=True,
    )
    return provenance


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest-url", default=DEFAULT_MANIFEST_URL)
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT)
    parser.add_argument("--pages", help="1-based comma-separated canvas numbers")
    parser.add_argument("--size", choices=("max", "full"), default="max")
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--max-image-mb", type=int, default=80)
    args = parser.parse_args()
    try:
        result = acquire(
            args.manifest_url,
            args.output_dir,
            pages=args.pages,
            size=args.size,
            timeout=args.timeout,
            retries=args.retries,
            max_image_mb=args.max_image_mb,
        )
    except (OSError, ValueError, urllib.error.URLError, json.JSONDecodeError) as exc:
        print(f"Reference acquisition failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result["retrieval"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
