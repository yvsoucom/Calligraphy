# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Pluggable local/web discovery and bounded public HTML retrieval."""

import ipaddress, json, os, socket
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener
from .research_models import SourceRecord


class SearchProvider:
    def search(self, query):
        raise NotImplementedError


class DocumentReader:
    def read(self, source):
        raise NotImplementedError


class LocalCatalogSearch:
    def __init__(self, catalog_path):
        self.catalog_path = Path(catalog_path)

    def search(self, query):
        if not self.catalog_path.is_file():
            raise FileNotFoundError(self.catalog_path)
        data = json.loads(self.catalog_path.read_text(encoding="utf-8"))
        terms = {x.casefold() for x in query.split() if x.strip()}
        found = []
        for script, details in data.get("scripts", {}).items():
            for work in details.get("reference_works", []):
                hay = (script + " " + details.get("name_zh", "") + " " +
                       " ".join(str(work.get(k, "")) for k in
                                ("title", "artist", "institution", "evidence_scope", "url"))).casefold()
                if all(term in hay for term in terms):
                    found.append(SourceRecord(
                        title=work.get("title", "Untitled reference"),
                        uri=work.get("url", ""), source_type="curated_catalog",
                        publisher=work.get("institution", ""),
                        evidence_scope=work.get("evidence_scope", ""),
                        metadata={"script": script, "artist": work.get("artist", ""),
                                  "catalog_validation_status": work.get("validation_status", "unspecified")},
                    ))
        return found


def _validate_public_url(url):
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Only absolute HTTP(S) URLs are allowed")
    host = parsed.hostname.rstrip(".").casefold()
    if host in {"localhost", "localhost.localdomain"} or host.endswith(".local"):
        raise ValueError("Local network destinations are not allowed")
    try:
        ips = {ipaddress.ip_address(host)}
    except ValueError:
        try:
            ips = {ipaddress.ip_address(x[4][0]) for x in
                   socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80))}
        except OSError as exc:
            raise ValueError("Could not resolve source host") from exc
    if not ips or any(not ip.is_global for ip in ips):
        raise ValueError("Private, loopback, link-local, and reserved destinations are not allowed")


class _SafeRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _validate_public_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class BraveWebSearch:
    """Brave Search API adapter; configure BRAVE_SEARCH_API_KEY externally."""
    endpoint = "https://api.search.brave.com/res/v1/web/search"

    def __init__(self, api_key="", timeout=15, count=10):
        self.api_key = api_key or os.environ.get("BRAVE_SEARCH_API_KEY", "")
        self.timeout, self.count = timeout, max(1, min(int(count), 20))

    def search(self, query):
        if not self.api_key:
            raise RuntimeError("Set BRAVE_SEARCH_API_KEY to enable Brave web search")
        if not query.strip():
            raise ValueError("Search query must not be empty")
        req = Request(f"{self.endpoint}?q={quote(query)}&count={self.count}",
                      headers={"Accept":"application/json",
                               "X-Subscription-Token":self.api_key,
                               "User-Agent":"CalligraphyNotationResearch/1.0"})
        with build_opener(_SafeRedirectHandler()).open(req, timeout=self.timeout) as response:
            payload = json.loads(response.read(2_000_000).decode("utf-8"))
        records = []
        for item in payload.get("web", {}).get("results", []):
            uri = item.get("url", "")
            try:
                _validate_public_url(uri)
            except ValueError:
                continue
            records.append(SourceRecord(
                title=item.get("title") or uri, uri=uri, source_type="web_search",
                publisher=urlparse(uri).netloc, evidence_scope=item.get("description", ""),
                metadata={"provider":"Brave Search", "query":query}))
        return records


class _TextExtractor(HTMLParser):
    blocked = {"script", "style", "noscript", "svg"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.depth = [], 0
    def handle_starttag(self, tag, attrs):
        if tag.lower() in self.blocked:
            self.depth += 1
        elif not self.depth and tag.lower() in {"p","div","br","li","h1","h2","h3"}:
            self.parts.append("\n")
    def handle_endtag(self, tag):
        if tag.lower() in self.blocked and self.depth:
            self.depth -= 1
    def handle_data(self, data):
        if not self.depth and data.strip():
            self.parts.append(data.strip() + " ")
    def text(self):
        return " ".join(" ".join(self.parts).split())


class HttpDocumentReader:
    """Fetch public HTML/plain text with redirect, timeout, and byte limits."""
    def __init__(self, timeout=15, max_bytes=2_000_000):
        self.timeout, self.max_bytes = timeout, max(1024, int(max_bytes))
        self.opener = build_opener(_SafeRedirectHandler())

    def read(self, source):
        _validate_public_url(source.uri)
        req = Request(source.uri, headers={"Accept":"text/html,application/xhtml+xml,text/plain;q=0.8",
                                           "User-Agent":"CalligraphyNotationResearch/1.0"})
        try:
            with self.opener.open(req, timeout=self.timeout) as response:
                kind = response.headers.get_content_type()
                if kind not in {"text/html","application/xhtml+xml","text/plain"}:
                    raise ValueError(f"Unsupported content type: {kind}")
                size = response.headers.get("Content-Length")
                if size and int(size) > self.max_bytes:
                    raise ValueError("Source exceeds configured maximum size")
                raw = response.read(self.max_bytes + 1)
                if len(raw) > self.max_bytes:
                    raise ValueError("Source exceeds configured maximum size")
                text = raw.decode(response.headers.get_content_charset() or "utf-8", errors="replace")
        except (HTTPError, URLError, TimeoutError, OSError) as exc:
            raise RuntimeError(f"Unable to retrieve {source.uri}: {exc}") from exc
        if kind == "text/plain":
            return text
        parser = _TextExtractor()
        parser.feed(text)
        return parser.text()
