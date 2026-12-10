# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Small orchestration primitives for evidence-led notation research."""

import json
from pathlib import Path
from typing import Iterable, List, Optional

from .research_models import EvidenceRecord, SourceRecord
from .source_adapters import SearchProvider


class JsonlResearchStore:
    """Append-only local evidence store; each line is an independent JSON record."""

    def __init__(self, path: str):
        self.path = Path(path)

    def append(self, evidence: EvidenceRecord) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({
                "record_type": "evidence",
                "record": {
                    **evidence.__dict__,
                    "source": evidence.source.__dict__,
                },
            }, ensure_ascii=False) + "\n")


def discover_sources(query: str, providers: Iterable[SearchProvider]) -> List[SourceRecord]:
    """Query configured providers and de-duplicate results by normalized URI/title."""
    found = []
    seen = set()
    for provider in providers:
        for source in provider.search(query):
            key = (source.uri.strip().rstrip("/").casefold(), source.title.strip().casefold())
            if key in seen:
                continue
            seen.add(key)
            found.append(source)
    return found


def record_evidence(
    question: str,
    claim: str,
    source: SourceRecord,
    store: Optional[JsonlResearchStore] = None,
    *,
    evidence_kind: str = "observation",
    confidence: Optional[float] = None,
    excerpt: str = "",
    limitations: str = "",
) -> EvidenceRecord:
    """Record a sourced claim while retaining its scope and uncertainty."""
    evidence = EvidenceRecord(
        question=question,
        claim=claim,
        source=source,
        evidence_kind=evidence_kind,
        confidence=confidence,
        excerpt=excerpt,
        limitations=limitations,
    )
    if store is not None:
        store.append(evidence)
    return evidence
