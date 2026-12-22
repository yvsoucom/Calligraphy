"""Local-first knowledge-gap detection and provenance-aware web discovery.

This module separates retrieval, discovery, review, and promotion. It has no
built-in network client: callers inject a search provider so web access,
credentials, rate limits, and source policies remain configurable.
Search hits are candidates, never verified knowledge.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable, Iterable
from urllib.parse import urlparse

DOMAINS = ("WORK", "RHYTHM", "PERFORMANCE")


def _norm(value: Any) -> str:
    return str(value or "").strip().casefold()


def assess_local_knowledge_coverage(
    analysis_plan: dict[str, Any],
    reviewed_knowledge: Iterable[dict[str, Any]] = (),
) -> dict[str, Any]:
    """Only reviewed records with matching domain/scope count as local coverage.

    Planner source_candidates are retrieval leads and intentionally do not count
    as reviewed knowledge. A reviewed record must identify its domain, status,
    and applicable scope (or explicitly declare itself cross-scope).
    """
    records = list(reviewed_knowledge)
    gaps: list[dict[str, Any]] = []
    covered: list[dict[str, Any]] = []
    for task in analysis_plan.get("tasks", []):
        for domain in task.get("required_domains", DOMAINS):
            matches = []
            for record in records:
                if _norm(record.get("domain")) != _norm(domain):
                    continue
                if _norm(record.get("review_status")) not in {"reviewed", "verified"}:
                    continue
                scope = _norm(record.get("scope"))
                if scope not in {_norm(task.get("scope")), "cross_scope", "general"}:
                    continue
                applies_to = record.get("applies_to", [])
                node_id = task.get("node_id")
                if applies_to and node_id not in applies_to and "*" not in applies_to:
                    continue
                matches.append(record.get("knowledge_id") or record.get("record_id") or "unnamed")
            row = {
                "task_id": task.get("task_id"), "scope": task.get("scope"),
                "node_id": task.get("node_id"), "domain": domain,
                "local_knowledge_ids": matches,
            }
            if matches:
                covered.append(row)
            else:
                row["gap_status"] = "gap_detected"
                gaps.append(row)
    return {
        "coverage_policy": "Only reviewed/verified records with matching domain and scope count as local coverage.",
        "task_domain_count": len(covered) + len(gaps),
        "covered_count": len(covered), "gap_count": len(gaps),
        "covered": covered, "gaps": gaps,
    }


def build_web_search_queries(
    gaps: Iterable[dict[str, Any]], *, title: str | None = None,
    script_profile: str | None = None, style: str | None = None,
    exemplar: str | None = None,
) -> list[dict[str, str]]:
    """Build focused, auditable search requests for each task/domain gap."""
    queries = []
    for gap in gaps:
        terms = [str(x or "").strip() for x in (
            title, script_profile, style, exemplar,
            str(gap.get("scope") or "").replace("_", " "),
            gap.get("domain"),
        ) if str(x or "").strip()]
        domain = gap.get("domain")
        if domain == "WORK":
            terms += ["calligraphy structure composition script primary source"]
        elif domain == "RHYTHM":
            terms += ["calligraphy rhythm continuity pace scholarly analysis"]
        elif domain == "PERFORMANCE":
            terms += ["calligraphy brush gesture performance historical evidence"]
        queries.append({
            "task_id": str(gap.get("task_id", "")),
            "scope": str(gap.get("scope") or ""),
            "node_id": str(gap.get("node_id") or ""),
            "domain": str(domain or ""),
            "query": " ".join(terms),
        })
    seen, result = set(), []
    for item in queries:
        key = (item["task_id"], item["domain"], item["query"])
        if key not in seen:
            seen.add(key)
            result.append(item)
    return result


def _canonical_url(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    value = value.strip()
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return None
    return value


def collect_web_candidates(
    search_requests: Iterable[dict[str, str]],
    search_provider: Callable[[str], Iterable[dict[str, Any]]],
    *, accessed_at: str | None = None,
) -> dict[str, Any]:
    """Normalize injected search results into provenance-aware unreviewed candidates.

    Provider contract: search_provider(query) yields dictionaries with a URL and
    preferably title, creator, institution, publication date and persistent ID.
    Provider snippets are discovery aids, not extracted evidence claims.
    """
    timestamp = accessed_at or datetime.now(timezone.utc).isoformat()
    candidates, errors = [], []
    for request in search_requests:
        try:
            hits = search_provider(request["query"])
            for hit in hits:
                if not isinstance(hit, dict):
                    continue
                url = _canonical_url(hit.get("url") or hit.get("link"))
                if not url:
                    continue
                candidates.append({
                    "candidate_id": f"web-{len(candidates) + 1:05d}",
                    "task_id": request.get("task_id"),
                    "scope": request.get("scope"),
                    "node_id": request.get("node_id"),
                    "domain": request.get("domain"),
                    "source": {
                        "title": hit.get("title"),
                        "creator": hit.get("creator") or hit.get("author"),
                        "institution": hit.get("institution") or hit.get("publisher"),
                        "url": url,
                        "persistent_id": hit.get("persistent_id") or hit.get("doi") or hit.get("ark"),
                        "publication_date": hit.get("publication_date"),
                        "accessed_at": timestamp,
                        "locator": hit.get("locator"),
                        "language": hit.get("language"),
                    },
                    "discovery": {
                        "provider": hit.get("provider"),
                        "snippet": hit.get("snippet") or hit.get("description"),
                        "query": request.get("query"),
                    },
                    "evidence_claims": [],
                    "rights": {
                        "status": hit.get("rights_status") or "unknown",
                        "license": hit.get("license"),
                        "terms_url": hit.get("terms_url"),
                        "download_reuse_allowed": False,
                    },
                    "review_status": "discovered_unreviewed",
                    "verification_status": "unverified",
                    "review_required": True,
                    "promotion_blocked_until_review": True,
                })
        except Exception as exc:
            errors.append({"task_id": request.get("task_id"), "error": str(exc)})
    return {
        "discovery_status": "completed_with_errors" if errors else "completed",
        "candidate_count": len(candidates), "candidates": candidates,
        "errors": errors,
        "policy": "Search snippets and result metadata are leads only; no claim is verified or ingested as trusted knowledge.",
    }


def attach_reviewed_claim(
    candidate: dict[str, Any], *, claim: str, evidence_text: str,
    locator: str, reviewer: str, review_status: str = "reviewed",
    rights_status: str = "unknown",
    corroborating_sources: list[str] | None = None,
) -> dict[str, Any]:
    """Attach an evidence claim; verified status requires corroboration."""
    allowed = {"reviewed", "verified", "conflicting", "rejected", "needs_human_review"}
    if review_status not in allowed:
        raise ValueError(f"Unsupported review_status: {review_status}")
    if not all(isinstance(x, str) and x.strip() for x in (claim, evidence_text, locator, reviewer)):
        raise ValueError("claim, evidence_text, locator, and reviewer are required")
    corroborators = list(corroborating_sources or [])
    if review_status == "verified":
        if not corroborators:
            raise ValueError("Verified claims require at least one independent corroborating source.")
        if rights_status == "blocked":
            raise ValueError("Rights-blocked material cannot be promoted to verified reusable knowledge.")
    record = dict(candidate)
    record["evidence_claims"] = list(candidate.get("evidence_claims", [])) + [{
        "claim": claim, "evidence_text": evidence_text, "locator": locator,
        "reviewer": reviewer, "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "corroborating_sources": corroborators, "review_status": review_status,
    }]
    record["review_status"] = review_status
    record["rights"] = dict(candidate.get("rights", {}))
    record["rights"]["status"] = rights_status
    record["verification_status"] = "verified" if review_status == "verified" else "unverified"
    record["promotion_blocked_until_review"] = review_status != "verified"
    return record


def classify_unresolved_gap(
    gap: dict[str, Any], *, reason: str = "insufficient_reliable_evidence"
) -> dict[str, Any]:
    """Close a search attempt without manufacturing a conclusion."""
    states = {
        "insufficient_reliable_evidence": "unknown_after_search",
        "conflicting_sources": "conflicting",
        "rights_restricted": "blocked_by_rights",
        "search_unavailable": "needs_human_review",
    }
    if reason not in states:
        raise ValueError(f"Unsupported unresolved reason: {reason}")
    result = dict(gap)
    result["gap_status"] = states[reason]
    result["resolution_note"] = reason
    return result


def load_reviewed_knowledge(knowledge_root: Any) -> list[dict[str, Any]]:
    """Load explicitly reviewed knowledge records from the Layer-1 JSON corpus."""
    from pathlib import Path
    import json

    root = Path(knowledge_root)
    records: list[dict[str, Any]] = []
    if not root.exists():
        return records
    for path in sorted(root.rglob("*.json")):
        if path.name.endswith(".schema.json"):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            continue
        stack = [data]
        while stack:
            value = stack.pop()
            if isinstance(value, dict):
                if value.get("domain") and value.get("scope") and value.get("review_status") in {"reviewed", "verified"}:
                    record = dict(value)
                    record.setdefault("knowledge_id", str(path))
                    records.append(record)
                stack.extend(value.values())
            elif isinstance(value, list):
                stack.extend(value)
    return records
