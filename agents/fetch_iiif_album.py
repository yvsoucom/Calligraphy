"""Download a rights-documented National Palace Museum IIIF album.

This utility retrieves source pages only. It does not crop glyphs, infer stroke
paths, or claim that visible ink contours reveal the historical brush trajectory.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

DEFAULT_MANIFEST = (
    "https://digitalarchive.npm.gov.tw/opendata/Integrate/GetJson"
    "?cid=1947&dept=P&imageName="
)
DEFAULT_ATTRIBUTION = (
    "Song Rubbing of the Duobao Pagoda Stele, National Palace Museum, Taipei, "
    "CC BY 4.0 @ www.npm.gov.tw"
)


def _get(mapping: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in mapping:
            return mapping[key]
    return None


def _as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _first_service(service: Any) -> dict[str, Any] | None:
    for item in _as_list(service):
        if isinstance(item, str):
            return {"id": item}
        if isinstance(item, dict):
            return item
    return None


def _image_service_or_id(body: Any) -> str | None:
    if isinstance(body, list):
        for item in body:
            found = _image_service_or_id(item)
            if found:
                return found
        return None
    if not isinstance(body, dict):
        return None
    service = _first_service(_get(body, "service", "services"))
    if service:
        service_id = _get(service, "id", "@id")
        if service_id:
            return str(service_id).rstrip("/")
    image_id = _get(body, "id", "@id")
    return str(image_id) if image_id else None


def extract_canvas_image_ids(manifest: dict[str, Any]) -> list[str]:
    """Extract image-service IDs from IIIF Presentation v2 or v3 manifests."""
    canvases: list[Any] = []
    sequences = _as_list(manifest.get("sequences"))
    if sequences and isinstance(sequences[0], dict):
        canvases = _as_list(sequences[0].get("canvases"))
    if not canvases:
        canvases = _as_list(manifest.get("items"))

    image_ids: list[str] = []
    for canvas in canvases:
        if not isinstance(canvas, dict):
            continue
        # IIIF Presentation API 2: canvas.images[].resource
        annotations = _as_list(canvas.get("images"))
        found_on_canvas = None
        for annotation in annotations:
            if isinstance(annotation, dict):
                found_on_canvas = _image_service_or_id(annotation.get("resource"))
                if found_on_canvas:
                    break
        if found_on_canvas:
            image_ids.append(found_on_canvas)
            continue

        # IIIF Presentation API 3: canvas.items[].items[].body
        pages = _as_list(canvas.get("items"))
        found_on_canvas = None
        for page in pages:
            if not isinstance(page, dict):
                continue
            for annotation in _as_list(page.get("items")):
                if not isinstance(annotation, dict):
                    continue
                found_on_canvas = _image_service_or_id(annotation.get("body"))
                if found_on_canvas:
                    break
            if found_on_canvas:
                break
        if found_on_canvas:
            image_ids.append(found_on_canvas)

    # Some collection wrappers place a manifest under a nested "manifest" key.
    if not image_ids and isinstance(manifest.get("manifest"), dict):
        return extract_canvas_image_ids(manifest["manifest"])
    return image_ids


def _safe_image_url(service_id: str, size: str) -> str:
    parsed = urlparse(service_id)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"Refusing non-HTTPS or invalid image service URL: {service_id}")
    path = parsed.path.lower()
    # A Presentation manifest may expose a direct image URL instead of an
    # Image API service. Preserve that URL rather than appending API segments.
    if path.endswith(("/default.jpg", "/default.png", ".jpg", ".jpeg", ".png", ".tif", ".tiff")):
        return service_id
    base = service_id.removesuffix("/info.json").rstrip("/")
    return f"{base}/full/{size}/0/default.jpg"


def _read_url(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "CWSR-ReferenceResearch/1.0 (academic use)"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def _parse_pages(value: str | None, count: int) -> list[int]:
    if not value:
        return list(range(1, count + 1))
    pages: list[int] = []
    for token in value.split(","):
        token = token.strip()
        if not re.fullmatch(r"\d+", token):
            raise ValueError(f"Invalid page number: {token!r}")
        page = int(token)
        if not 1 <= page <= count:
            raise ValueError(f"Page {page} outside album range 1..{count}")
        if page not in pages:
            pages.append(page)
    return pages


def download_album(
    manifest_url: str = DEFAULT_MANIFEST,
    output_dir: str | Path = "reference_sources/npm_p1947",
    *,
    pages: str | None = None,
    size: str = "full",
) -> dict[str, Any]:
    """Download selected IIIF canvases and write provenance metadata."""
    if size not in {"max", "full"}:
        raise ValueError("size must be 'max' or 'full'")
    manifest_bytes = _read_url(manifest_url)
    manifest = json.loads(manifest_bytes.decode("utf-8-sig"))
    image_ids = extract_canvas_image_ids(manifest)
    if not image_ids:
        raise ValueError(
            "No IIIF canvas image services found. Save the museum's manifest "
            "JSON and inspect its structure before attempting a custom adapter."
        )

    selected = _parse_pages(pages, len(image_ids))
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "iiif_manifest.json").write_bytes(manifest_bytes)

    downloaded: list[dict[str, Any]] = []
    for page_number in selected:
        service_id = image_ids[page_number - 1]
        image_url = _safe_image_url(service_id, size)
        payload = _read_url(image_url)
        if not payload.startswith(b"\\xff\\xd8\\xff"):
            raise ValueError(
                f"IIIF page {page_number} did not return JPEG data; "
                "the service may have returned an error page or a different format."
            )
        filename = f"page-{page_number:03d}.jpg"
        (destination / filename).write_bytes(payload)
        downloaded.append({
            "album_page": page_number,
            "file": filename,
            "image_service": service_id,
            "image_url": image_url,
            "bytes": len(payload),
        })

    provenance = {
        "source": {
            "institution": "National Palace Museum, Taipei",
            "object_number": "P1947 / 故帖000019",
            "title": "Song Rubbing of the Duobao Pagoda Stele",
            "attributed_calligrapher": "Yan Zhenqing (inscription attribution)",
            "script": "regular script (楷書)",
            "catalogue_url": "https://digitalarchive.npm.gov.tw/Collection/Detail?dep=P&id=1947",
            "manifest_url": manifest_url,
        },
        "rights": {
            "selected_tier": "CC BY 4.0 6-megapixel image tier; verify actual tier delivered",
            "attribution": DEFAULT_ATTRIBUTION,
            "license_url": "https://creativecommons.org/licenses/by/4.0/",
            "changes_made": "Downloaded original IIIF page images; no image alteration by this utility.",
        },
        "retrieval": {
            "iiif_size_request": size,
            "downloaded_pages": downloaded,
        },
        "research_limits": [
            "This album is a rubbing, not the original brush-written surface.",
            "A page image is not a glyph crop or a stroke-level annotation.",
            "Visible ink contours do not uniquely determine the hidden brush trajectory.",
            "Do not publish a derived crop without preserving attribution and license information.",
        ],
    }
    (destination / "provenance.json").write_text(
        json.dumps(provenance, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return provenance


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest-url", default=DEFAULT_MANIFEST)
    parser.add_argument("--output-dir", default="reference_sources/npm_p1947")
    parser.add_argument(
        "--pages",
        help="Comma-separated 1-based album page numbers; default downloads all canvases.",
    )
    parser.add_argument("--size", choices=("max", "full"), default="full")
    args = parser.parse_args()
    try:
        result = download_album(
            args.manifest_url, args.output_dir, pages=args.pages, size=args.size
        )
    except (OSError, ValueError, urllib.error.URLError, json.JSONDecodeError) as exc:
        print(f"IIIF download failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result["retrieval"], ensure_ascii=False, indent=2))
    print(f"Provenance written to {Path(args.output_dir) / 'provenance.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
