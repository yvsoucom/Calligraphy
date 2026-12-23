"""Lexical retrieval that returns evidence, not unsupported generated answers."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import re

from .extractor import _STOP, _WORDS


def _tokens(text):
    return {w.casefold() for w in _WORDS.findall(text) if w.casefold() not in _STOP}


class EvidenceRetriever:
    """Rank stored knowledge and dialogue by transparent token overlap."""

    def __init__(self, store):
        self.store = store

    @staticmethod
    def _score(query_tokens, text):
        tokens = _tokens(text)
        if not query_tokens or not tokens:
            return 0.0
        overlap = len(query_tokens & tokens)
        return overlap / len(query_tokens)

    def retrieve(self, query, *, limit=10, verified_only=False, include_dialogue=True):
        qtokens = _tokens(query)
        # The underlying store performs substring matching. Query each token and
        # merge by stable ID so multi-word queries do not require an exact phrase.
        candidate_limit = max(limit * 10, limit)
        knowledge_by_id = {}
        dialogue_by_id = {}
        for token in sorted(qtokens):
            for item in self.store.search_knowledge(
                token, include_unverified=not verified_only, limit=candidate_limit
            ):
                knowledge_by_id[item["knowledge_id"]] = item
            if include_dialogue:
                for record in self.store.search_dialogue(token, limit=candidate_limit):
                    dialogue_by_id[record["record_id"]] = record
        ranked = []
        for item in knowledge_by_id.values():
            score = self._score(qtokens, item["title"] + " " + item["content"])
            if score > 0:
                ranked.append({
                    "kind": "knowledge",
                    "id": item["knowledge_id"],
                    "title": item["title"],
                    "content": item["content"],
                    "provenance": item["provenance"],
                    "validation_status": item["validation_status"],
                    "source_record_ids": item["source_record_ids"],
                    "confidence": item["confidence"],
                    "score": round(score, 4),
                })
        if include_dialogue:
            for record in dialogue_by_id.values():
                score = self._score(qtokens, record["content"])
                if score > 0:
                    ranked.append({
                        "kind": "dialogue",
                        "id": record["record_id"],
                        "title": record["speaker"] + " dialogue",
                        "content": record["content"],
                        "provenance": record["provenance"],
                        "validation_status": record["validation_status"],
                        "source_record_ids": [record["record_id"]],
                        "confidence": None,
                        "score": round(score, 4),
                    })
        ranked.sort(key=lambda x: (x["score"], x["validation_status"] == "verified"), reverse=True)
        return ranked[:limit]

    def explain(self, query, *, limit=5, verified_only=False):
        evidence = self.retrieve(query, limit=limit, verified_only=verified_only)
        if not evidence:
            return {
                "query": query,
                "answer": "No matching stored evidence was found. No conclusion is inferred.",
                "evidence": [],
                "evidence_sufficiency": "none",
            }
        verified = [e for e in evidence if e["validation_status"] == "verified"]
        status = "verified_evidence_available" if verified else "unverified_or_dialogue_evidence_only"
        lines = [
            f'- [{e["kind"]}; {e["validation_status"]}; score={e["score"]}] {e["content"]}'
            for e in evidence
        ]
        return {
            "query": query,
            "answer": "Retrieved evidence (not a newly verified conclusion):\n" + "\n".join(lines),
            "evidence": evidence,
            "evidence_sufficiency": status,
        }
