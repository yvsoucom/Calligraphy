#!/usr/bin/env python3
"""Fetch the Commons SVG reference set for 龍 with provenance.

The SVGs are vector glyph representations, not historical brush trajectories.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from urllib.parse import quote, urlparse

from real_calligraphy.references import inspect_svg_bytes

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "reference_data" / "龍" / "commons_svg_references.json"
DEFAULT_OUTPUT = ROOT / "reference_sources" / "commons_long_svg"
USER_AGENT = (
    "CWSR-reference-research/1.1 "
    "(https://github.com/yvsoucom/Calligraphy; academic reference-glyph research)"
)


class RateLimitError(RuntimeError):
    """Commons has asked this client to slow down or stop."""


def _retry_after_seconds(value: str | None) -> float | None:
    if not value:
        return None
    try:
        return max(0.0, float(value))
    except ValueError:
        try:
            return max(0.0, parsedate_to_datetime(value).timestamp() - time.time())
        except (TypeError, ValueError, OverflowError):
            return None


def fetch(url: str, timeout: float, retries: int) -> bytes:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != "commons.wikimedia.org":
        raise ValueError(f"Only HTTPS Wikimedia Commons downloads are allowed: {url}")

    request_url = quote(url, safe=":/?=&%")
    request = Request(
        request_url,
        headers={
            "User-Agent": USER_AGENT,
            "Api-User-Agent": USER_AGENT,
            "Accept": "image/svg+xml,application/xml,text/xml,*/*",
        },
    )

    for attempt in range(retries + 1):
        try:
            with urlopen(request, timeout=timeout) as response:
                payload = response.read()
            inspect_svg_bytes(payload)
            return payload
        except HTTPError as exc:
            body = exc.read(1000).decode("utf-8", errors="replace")
            detail = f"HTTP {exc.code}: {body[:300]}"
            if exc.code in (403, 429, 503):
                wait = _retry_after_seconds(exc.headers.get("Retry-After"))
                suffix = (
                    f" Retry-After={wait:.0f}s." if wait is not None
                    else " No Retry-After value was supplied."
                )
                raise RateLimitError(
                    f"Commons rate-limited this download ({detail}).{suffix} "
                    "The downloader will stop rather than send more requests."
                ) from exc
            if attempt >= retries:
                raise RuntimeError(f"Unable to retrieve {url}: {detail}") from exc
            time.sleep(min(2 ** attempt, 8))
        except (URLError, TimeoutError, OSError, ValueError) as exc:
            if attempt >= retries:
                raise RuntimeError(f"Unable to retrieve {url}: {exc}") from exc
            time.sleep(min(2 ** attempt, 8))

    raise RuntimeError(f"Unable to retrieve {url}: retries exhausted")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument(
        "--request-delay",
        type=float,
        default=5.0,
        help="Seconds to wait between successful Commons file downloads (default: 5).",
    )
    args = parser.parse_args()

    if args.timeout <= 0 or args.retries < 0 or args.request_delay < 0:
        parser.error("--timeout must be positive; --retries and --request-delay cannot be negative")

    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    provenance = {
        "character": data["character"],
        "unicode": data["unicode"],
        "source_host": data["source_host"],
        "user_agent": USER_AGENT,
        "interpretation_warning": data["interpretation_policy"]["svg_paths_do_not_mean"],
        "downloads": [],
    }

    failures = 0
    rate_limited = False
    for index, item in enumerate(data["references"]):
        if index and args.request_delay:
            time.sleep(args.request_delay)

        filename = Path(item["filename"]).name
        destination = args.output_dir / filename
        try:
            payload = fetch(item["download_url"], args.timeout, args.retries)
            inspection = inspect_svg_bytes(payload)
            temporary = destination.with_suffix(destination.suffix + ".part")
            temporary.write_bytes(payload)
            temporary.replace(destination)
            record = {
                **item,
                "local_file": str(destination),
                "bytes": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest(),
                "svg_viewBox": inspection["viewBox"],
                "svg_width": inspection["width"],
                "svg_height": inspection["height"],
                "path_element_count": inspection["path_count"],
                "svg_inspection": inspection,
                "download_status": "downloaded_validated_and_inspected",
            }
            print(
                f"OK {item['style']}: {destination} "
                f"({len(payload)} bytes; {inspection['path_count']} paths)"
            )
        except RateLimitError as exc:
            failures += 1
            rate_limited = True
            record = {**item, "download_status": "rate_limited", "error": str(exc)}
            print(f"STOP {item['style']}: {exc}", file=sys.stderr)
        except Exception as exc:
            failures += 1
            record = {**item, "download_status": "failed", "error": str(exc)}
            print(f"FAILED {item['style']}: {exc}", file=sys.stderr)

        provenance["downloads"].append(record)
        if rate_limited:
            break

    provenance_path = args.output_dir / "provenance.json"
    provenance_path.write_text(
        json.dumps(provenance, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Provenance: {provenance_path}")
    if rate_limited:
        print(
            "Commons rate limit encountered. Wait before rerunning; "
            "do not repeatedly retry the same files.",
            file=sys.stderr,
        )
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
