# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Provider interfaces and a local catalog adapter for research discovery.

Network search and page retrieval are intentionally provider-injected. This keeps
credentials, terms of service, rate limits, and source-specific behavior outside
the notation-research core.
"""

import json
from pathlib import Path
from typing import Iterable, Protocol, Sequence

from .research_models import SourceRecord


class SearchProvider(Protocol):
    def search(self, query: str) -> Iterable[SourceRecord]:
        """Return candidate sources relevant to a research query."""


class DocumentReader(Protocol):
    def read(self, source: SourceRecord) -> str:
        """Read a source and return its text content."""


class LocalCatalogSearch:
    """Search a committed JSON reference catalog without network access."""

    def __init__(self, catalog_path: str):
        self.catalog_path = Path(catalog_path)

    def search(self, query: str) -> Sequence[SourceRecord]:
        if not self.catalog_path.is_file():
            raise FileNotFoundError(self.catalog_path)
        data = json.loads(self.catalog_path.read_text(encoding="utf-8"))
        terms = {part.casefold() for part in query.split() if part.strip()}
        matches = []
        for script, details in data.get("scripts", {}).items():
            for work in details.get("reference_works", []):
                haystack = " ".join(
                    str(work.get(key, "")) for key in
                    ("title", "artist", "institution", "evidence_scope", "url")
                )
                haystack = f"{script} {details.get('name_zh', '')} {haystack}".casefold()
                if not terms or all(term in haystack for term in terms):
                    matches.append(SourceRecord(
                        title=work.get("title", "Untitled reference"),
                        uri=work.get("url", ""),
                        source_type="curated_catalog",
                        publisher=work.get("institution", ""),
                        evidence_scope=work.get("evidence_scope", ""),
                        metadata={
                            "script": script,
                            "artist": work.get("artist", ""),
                            "catalog_validation_status": work.get("validation_status", "unspecified"),
                        },
                    ))
        return matches
