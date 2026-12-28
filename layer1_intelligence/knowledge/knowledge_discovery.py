"""Local-first knowledge-gap detection and provenance-aware web discovery.

This module separates retrieval, discovery, review, and promotion. It has no
built-in network client: callers inject a search provider so web access,
credentials, rate limits, and source policies remain configurable.
Search hits are candidates, never verified knowledge.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from pathlib import Path
import sqlite3
from typing import Any, Callable, Iterable
from urllib.parse import urlparse

DOMAINS = ("WORK", "RHYTHM", "PERFORMANCE")


def _norm(value: Any) -> str:
    return str(value or "").strip().casefold()


def retrieve_sqlite_knowledge(
    database_path: str | Path, *, glyphs: Iterable[str], script_profile: str,
) -> dict[str, Any]:
    """Read exact-glyph Layer-1 knowledge from the shared SQLite database.

    The connection is read-only. Reviewed claims/decompositions are reported
    separately from provisional/unreviewed records. Nothing is automatically
    applied to a score or exported to Layer 2.
    """
    target = Path(database_path)
    requested_glyphs = sorted({g for g in glyphs if isinstance(g, str) and len(g) == 1})
    base = {
        "database_path": str(target), "script_profile": script_profile,
        "requested_glyphs": requested_glyphs, "reviewed_claims": [],
        "unreviewed_claims": [], "approved_decompositions": [],
        "candidate_decompositions": [], "character_form_assessments": [],
        "retrieval_mode": "read_only", "promotion_performed": False,
        "score_mutation_performed": False,
    }
    if not target.is_file():
        return {**base, "status": "database_unavailable",
                "warning": "Shared Layer-1 SQLite database does not exist at the configured path."}
    if not requested_glyphs:
        return {**base, "status": "no_character_glyphs", "warning": None}
    try:
        db = sqlite3.connect(target.resolve().as_uri() + "?mode=ro", uri=True, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            integrity = db.execute("PRAGMA quick_check").fetchone()[0]
            if integrity != "ok":
                return {**base, "status": "database_integrity_error", "warning": str(integrity)}
            marks = ",".join("?" for _ in requested_glyphs)
            params = tuple(requested_glyphs)
            claims = db.execute(
                f"""SELECT claim_id,subject_type,subject_id,predicate,claim_text,status,
                           created_by,created_at,updated_at FROM claims
                    WHERE subject_type='character' AND subject_id IN ({marks})
                    ORDER BY subject_id,claim_id""", params,
            ).fetchall()
            claim_rows = []
            for row in claims:
                item = dict(row)
                item["evidence"] = [dict(e) for e in db.execute(
                    """SELECT ce.relation,ce.evidence_text,ce.locator,ce.source_id,
                              ce.document_id,COALESCE(ce.source_id,sd.source_id) AS evidence_source_id,
                              s.title AS source_title,s.url AS source_url
                       FROM claim_evidence ce
                       LEFT JOIN source_documents sd ON sd.document_id=ce.document_id
                       LEFT JOIN sources s ON s.source_id=COALESCE(ce.source_id,sd.source_id)
                       WHERE ce.claim_id=? ORDER BY ce.evidence_id""",
                    (row["claim_id"],),
                ).fetchall()]
                claim_rows.append(item)
            decompositions = db.execute(
                f"""SELECT decomposition_id,glyph,script_profile,status,method,notes,
                           parts_json,source_ids_json,created_by,created_at,reviewed_by,
                           reviewed_at,review_rationale FROM character_decompositions
                    WHERE glyph IN ({marks}) AND script_profile=?
                    ORDER BY glyph,decomposition_id""", (*params, script_profile),
            ).fetchall()
            import json
            decomposition_rows = []
            for row in decompositions:
                item = dict(row)
                legacy_parts = json.loads(item.pop("parts_json"))
                normalized_parts = db.execute(
                    """SELECT part_id,parent_part_id,sequence,node_type,
                              component_glyph AS glyph,operator_glyph,role,position,
                              component_entity_id,component_form_id,source_registry_entry_id,
                              taxonomy_concept_id,raw_token,metadata_json
                       FROM character_decomposition_parts
                       WHERE decomposition_id=? ORDER BY part_id""",
                    (row["decomposition_id"],),
                ).fetchall()
                item["parts"] = [dict(part) for part in normalized_parts] if normalized_parts else legacy_parts
                item["source_ids"] = json.loads(item.pop("source_ids_json"))
                item["evidence"] = [dict(e) for e in db.execute(
                    """SELECT de.relation,de.evidence_text,de.locator,de.source_id,
                              s.title AS source_title,s.url AS source_url
                       FROM decomposition_evidence de JOIN sources s ON s.source_id=de.source_id
                       WHERE de.decomposition_id=? ORDER BY de.evidence_id""",
                    (row["decomposition_id"],),
                ).fetchall()]
                decomposition_rows.append(item)
            forms = db.execute(
                f"""SELECT assessment_id,glyph,character_form_type,evidence_status,
                           review_required,rationale,source_ids_json,reviewer,created_at
                    FROM character_form_assessments WHERE glyph IN ({marks})
                    ORDER BY glyph,assessment_id""", params,
            ).fetchall()
            form_rows = [dict(row) for row in forms]
            for item in form_rows:
                item["source_ids"] = json.loads(item.pop("source_ids_json"))
        finally:
            db.close()
        reviewed_claims = [x for x in claim_rows if x["status"] == "approved"]
        unreviewed_claims = [x for x in claim_rows if x["status"] != "approved"]
        approved_decompositions = [x for x in decomposition_rows if x["status"] == "approved"]
        candidate_decompositions = [x for x in decomposition_rows if x["status"] != "approved"]
        return {
            **base, "status": "retrieved", "reviewed_claims": reviewed_claims,
            "unreviewed_claims": unreviewed_claims,
            "approved_decompositions": approved_decompositions,
            "candidate_decompositions": candidate_decompositions,
            "character_form_assessments": form_rows,
            "counts": {"reviewed_claims": len(reviewed_claims),
                       "unreviewed_claims": len(unreviewed_claims),
                       "approved_decompositions": len(approved_decompositions),
                       "candidate_decompositions": len(candidate_decompositions),
                       "character_form_assessments": len(form_rows)},
            "warning": "SQLite retrieval is context only; no candidate is verified and no record is automatically applied to the score.",
        }
    except (sqlite3.Error, OSError, ValueError) as exc:
        return {**base, "status": "database_read_error", "warning": str(exc)}


def sqlite_claims_as_partial_knowledge(
    sqlite_report: dict[str, Any], analysis_plan: dict[str, Any],
) -> list[dict[str, Any]]:
    """Map approved, evidence-backed SQLite claims to partial exact-node context.

    A single approved claim is not assumed to complete a WORK/RHYTHM/PERFORMANCE
    task. These records therefore contribute partial evidence only and cannot
    close a coverage gap or be applied to the score automatically.
    """
    tasks_by_glyph: dict[str, list[str]] = {}
    for task in analysis_plan.get("tasks", []):
        glyph = task.get("scope_content")
        if task.get("scope") == "character" and isinstance(glyph, str) and len(glyph) == 1:
            tasks_by_glyph.setdefault(glyph, []).append(str(task.get("node_id") or ""))
    records = []
    for claim in sqlite_report.get("reviewed_claims", []):
        glyph = claim.get("subject_id")
        domain = str(claim.get("predicate") or "").partition(":")[0].upper()
        if domain not in DOMAINS or glyph not in tasks_by_glyph:
            continue
        evidence = [e for e in claim.get("evidence", []) if e.get("relation") == "supports"]
        source_ids = list(dict.fromkeys(
            str(e.get("evidence_source_id") or e.get("source_id"))
            for e in evidence if e.get("evidence_source_id") or e.get("source_id")
        ))
        if not source_ids:
            continue
        records.append({
            "knowledge_id": f"sqlite-claim-{claim.get('claim_id')}",
            "record_id": f"sqlite-claim-{claim.get('claim_id')}",
            "claim": claim.get("claim_text"), "domain": domain,
            "scope": "character",
            "applies_to": [x for x in tasks_by_glyph[glyph] if x],
            "source_ids": source_ids, "evidence_claims": evidence,
            "review_status": "reviewed", "coverage_complete": False,
            "coverage_level": "claim_level_partial", "exact_glyph": glyph,
            "script_profile": sqlite_report.get("script_profile"),
            "origin": "shared_layer1_sqlite",
        })
    return records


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
            context_only = []
            partial_evidence = []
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
                knowledge_id = record.get("knowledge_id") or record.get("record_id") or "unnamed"
                if _norm(record.get("coverage_level")) == "framework_only":
                    context_only.append(knowledge_id)
                elif record.get("coverage_complete", True) is True:
                    matches.append(knowledge_id)
                else:
                    partial_evidence.append(knowledge_id)
            row = {
                "task_id": task.get("task_id"), "scope": task.get("scope"),
                "node_id": task.get("node_id"), "domain": domain,
                "scope_content": task.get("scope_content"),
                "local_knowledge_ids": matches,
                "local_context_only_ids": context_only,
                "local_partial_evidence_ids": partial_evidence,
            }
            if matches:
                covered.append(row)
            else:
                row["gap_status"] = "gap_detected"
                gaps.append(row)
    return {
        "coverage_policy": "Only reviewed/verified records with matching domain and scope and coverage_complete=true count as task coverage. Framework-only and partial records remain context.",
        "task_domain_count": len(covered) + len(gaps),
        "covered_count": len(covered), "gap_count": len(gaps),
        "covered": covered, "gaps": gaps,
    }


def build_web_search_queries(
    gaps: Iterable[dict[str, Any]], *, title: str | None = None,
    script_profile: str | None = None, style: str | None = None,
    exemplar: str | None = None,
) -> list[dict[str, Any]]:
    """Build grouped scope/domain queries while retaining all target tasks.

    One query is generated per scope/domain/context, with distinct glyph or line
    summaries aggregated into that query. This avoids one network request per
    character while preserving the target task IDs for downstream evidence use.
    """
    grouped: dict[tuple[str, str, str], dict[str, Any]] = {}
    for gap in gaps:
        scope = str(gap.get("scope") or "")
        domain = str(gap.get("domain") or "")
        terms = [str(x or "").strip() for x in (
            title, script_profile, style, exemplar,
            scope.replace("_", " "), domain,
        ) if str(x or "").strip()]
        if domain == "WORK":
            terms += ["calligraphy structure composition script primary source"]
        elif domain == "RHYTHM":
            terms += ["calligraphy rhythm continuity pace scholarly analysis"]
        elif domain == "PERFORMANCE":
            terms += ["calligraphy brush gesture performance historical evidence"]
        base_query = " ".join(terms)
        key = (scope, domain, base_query)
        if key not in grouped:
            grouped[key] = {
                "task_id": str(gap.get("task_id", "")),
                "target_task_ids": [],
                "scope": scope,
                "node_id": str(gap.get("node_id") or ""),
                "domain": domain,
                "scope_contents": [],
                "query": base_query,
            }
        item = grouped[key]
        task_id = str(gap.get("task_id", ""))
        if task_id:
            item["target_task_ids"].append(task_id)
        content = str(gap.get("scope_content") or "").strip()
        if content and content not in item["scope_contents"]:
            item["scope_contents"].append(content)
    result = list(grouped.values())
    for item in result:
        item["target_task_ids"] = list(dict.fromkeys(item["target_task_ids"]))
        if item["scope_contents"]:
            item["query"] += " " + " ".join(item["scope_contents"])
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
                    "target_task_ids": request.get("target_task_ids", [request.get("task_id", "")]),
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



def assess_source_reliability(
    source: dict[str, Any], *, dimension_scores: dict[str, int],
    rationale: str, reviewer: str, purpose: str,
    assessed_at: str | None = None,
) -> dict[str, Any]:
    """Create a transparent source-suitability assessment, never a claim verdict.

    Five dimensions are scored 1-5. The aggregate is descriptive only and must
    not change claim review/verification status or authorize corpus promotion.
    """
    required = {
        "institutional_authority", "claim_specificity", "method_transparency",
        "editorial_review", "independence_and_stability",
    }
    if not isinstance(source, dict) or not _canonical_url(source.get("url")):
        raise ValueError("A source assessment requires a canonical HTTP(S) source URL")
    if set(dimension_scores) != required:
        raise ValueError(f"dimension_scores must contain exactly {sorted(required)}")
    if any(not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 5
           for value in dimension_scores.values()):
        raise ValueError("Each source-assessment dimension must be an integer from 1 to 5")
    if not all(isinstance(value, str) and value.strip()
               for value in (rationale, reviewer, purpose)):
        raise ValueError("rationale, reviewer, and purpose are required")
    return {
        "assessment_status": "reviewed_source_suitability",
        "source_url": source["url"],
        "purpose": purpose,
        "scale": {"minimum": 1, "maximum": 5},
        "dimension_scores": dict(dimension_scores),
        "overall_score": round(sum(dimension_scores.values()) / len(required), 2),
        "rationale": rationale.strip(),
        "reviewer": reviewer.strip(),
        "assessed_at": assessed_at or datetime.now(timezone.utc).isoformat(),
        "promotion_effect": "none",
        "limitation": (
            "This rates source suitability for the stated purpose, not the truth of any "
            "individual claim. Claim-level evidence review and exact-scope verification remain mandatory."
        ),
    }



def attach_source_assessment(
    candidate: dict[str, Any], assessment: dict[str, Any]
) -> dict[str, Any]:
    """Attach a source-suitability rating without changing claim review state."""
    source = candidate.get("source", {})
    if not isinstance(source, dict) or not _canonical_url(source.get("url")):
        raise ValueError("Candidate must contain a canonical source URL")
    if assessment.get("source_url") != source.get("url"):
        raise ValueError("Source assessment URL must exactly match the candidate source URL")
    if assessment.get("assessment_status") != "reviewed_source_suitability":
        raise ValueError("Only a reviewed source-suitability assessment can be attached")
    if assessment.get("promotion_effect") != "none":
        raise ValueError("Source ratings must have no automatic claim-promotion effect")
    record = dict(candidate)
    record["source"] = dict(source)
    record["source"]["reliability_assessment"] = dict(assessment)
    # Intentionally preserve discovered_unreviewed / unverified status.
    return record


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



def execute_web_discovery(
    search_requests: Iterable[dict[str, Any]],
    *,
    provider: Any = None,
    reader: Any = None,
    read_limit: int = 5,
) -> dict[str, Any]:
    """Execute configured public-web discovery and bounded source inspection.

    Defaults reuse Layer-1's existing Brave Search and safe HTTP reader. The
    BRAVE_SEARCH_API_KEY environment variable is required unless a provider is
    injected. Retrieved page text remains unreviewed; this function never
    extracts or verifies factual claims and never downloads source files.
    """
    from layer1_intelligence.notation_system_develop.source_adapters import (
        BraveWebSearch, HttpDocumentReader,
    )

    provider = provider or BraveWebSearch()
    reader = reader or HttpDocumentReader()
    requests = list(search_requests)
    raw_hits = []

    def search_adapter(query: str):
        matches = [item for item in requests if item["query"] == query]
        sources = provider.search(query)
        rows = []
        for source in sources:
            rows.append({
                "title": source.title,
                "url": source.uri,
                "creator": source.metadata.get("creator", ""),
                "institution": source.publisher,
                "persistent_id": source.metadata.get("persistent_id", ""),
                "publication_date": source.metadata.get("publication_date", ""),
                "locator": source.evidence_scope,
                "language": source.metadata.get("language", ""),
                "provider": source.metadata.get("provider", "configured Layer-1 provider"),
                "snippet": source.evidence_scope,
                "license": source.license,
                "rights_status": source.metadata.get("rights_status", "unknown"),
                "terms_url": source.metadata.get("terms_url", ""),
                "_source_record": source,
                "_target_task_ids": [task_id for match in matches
                                     for task_id in match.get("target_task_ids", [match.get("task_id", "")])],
            })
        raw_hits.extend(rows)
        return rows

    normalized = collect_web_candidates(requests, search_adapter)
    inspected, inspection_errors = [], []
    for row in raw_hits[:max(0, int(read_limit))]:
        source = row["_source_record"]
        try:
            body = reader.read(source)
            inspected.append({
                "candidate_id": next((item["candidate_id"] for item in normalized["candidates"]
                                      if item["source"]["url"] == source.uri), None),
                "target_task_ids": row["_target_task_ids"],
                "source_url": source.uri,
                "source_title": source.title,
                "retrieval_status": "retrieved_unreviewed",
                "content_type": "public_html_or_text",
                "text_excerpt": " ".join(body.split()[:20]),
                "text_word_count": len(body.split()),
                "text_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
                "text_truncated": len(body.split()) > 20,
                "review_status": "needs_claim_level_review",
                "warning": "Retrieved text is unreviewed source material, not an accepted factual claim.",
            })
        except Exception as exc:
            inspection_errors.append({"url": source.uri, "error": str(exc)})
    for candidate in normalized["candidates"]:
        candidate.pop("_source_record", None)
    normalized["inspected_sources"] = inspected
    normalized["inspection_errors"] = inspection_errors
    normalized["search_request_count"] = len(requests)
    normalized["inspected_source_count"] = len(inspected)
    normalized["policy"] = (
        "Search results and retrieved page text are discovery material only. "
        "No claims are extracted, verified, or promoted automatically. "
        "Source downloads are disabled; rights and reuse permissions require separate review."
    )
    return normalized
