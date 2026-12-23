"""Conservative, dependency-free extraction of reviewable knowledge candidates.

This is a deterministic baseline, not a language-understanding model. It proposes
candidate statements from dialogue and preserves source record IDs. Nothing is
considered verified merely because it was extracted.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import hashlib
import re

_CUES = (
    " is ", " are ", " means ", " should ", " must ", " requires ",
    " principle ", " rule ", " therefore ", " because ", " we define ",
)
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?。！？])\s+")
_WORDS = re.compile(r"[a-zA-Z][a-zA-Z0-9_-]{2,}|[\u4e00-\u9fff]{2,}")
_STOP = {
    "the", "and", "for", "that", "this", "with", "from", "into", "are",
    "was", "were", "should", "would", "could", "have", "has", "had",
    "not", "but", "then", "than", "when", "where", "which", "what",
}


def _category(sentence: str) -> str:
    s = sentence.lower()
    if any(x in s for x in (" should ", " must ", " requires ", " rule ")):
        return "rule"
    if any(x in s for x in (" principle ", " means ", " is ", " are ")):
        return "concept"
    if any(x in s for x in (" because ", " therefore ")):
        return "reasoning"
    return "observation"


def _stable_id(source_id: str, sentence: str) -> str:
    digest = hashlib.sha256((source_id + "\0" + sentence.casefold()).encode("utf-8")).hexdigest()
    return "kc-" + digest[:24]


class KnowledgeExtractor:
    """Turn dialogue records into unverified, source-linked knowledge candidates."""

    def __init__(self, store, *, min_chars: int = 35):
        self.store = store
        self.min_chars = min_chars

    def extract_candidates(self, records):
        candidates = []
        seen = set()
        for record in records:
            content = record.get("content", "")
            if not isinstance(content, str):
                continue
            for raw in _SENTENCE_SPLIT.split(content.strip()):
                sentence = " ".join(raw.split()).strip(" \t\r\n-•")
                normalized = " " + sentence.casefold() + " "
                if len(sentence) < self.min_chars or not any(cue in normalized for cue in _CUES):
                    continue
                if sentence.endswith("?") or sentence.count(" ") < 4:
                    continue
                source_id = record.get("record_id")
                if not source_id:
                    continue
                key = (source_id, sentence.casefold())
                if key in seen:
                    continue
                seen.add(key)
                candidates.append({
                    "knowledge_id": _stable_id(source_id, sentence),
                    "title": sentence[:100],
                    "content": sentence,
                    "category": _category(normalized),
                    "provenance": "ai_inference",
                    "source_record_ids": [source_id],
                    "source_refs": list(record.get("source_refs", [])),
                    "confidence": 0.55,
                    "validation_status": "unreviewed",
                    "privacy": record.get("privacy", "internal"),
                })
        return candidates

    def extract_for_query(self, query, *, limit=100):
        records = self.store.search_dialogue(query, limit=limit)
        return self.extract_candidates(records)

    def persist_candidates(self, candidates):
        """Persist candidates idempotently using deterministic knowledge IDs."""
        created = []
        for item in candidates:
            try:
                created.append(self.store.add_knowledge(
                    title=item["title"], content=item["content"],
                    category=item["category"], provenance=item["provenance"],
                    source_record_ids=item["source_record_ids"],
                    source_refs=item["source_refs"], confidence=item["confidence"],
                    validation_status="unreviewed", privacy=item["privacy"],
                    knowledge_id=item["knowledge_id"],
                ))
            except Exception as exc:
                # An existing deterministic ID means this candidate was already
                # persisted. Do not hide unrelated database errors.
                if "UNIQUE constraint failed" not in str(exc):
                    raise
        return created
