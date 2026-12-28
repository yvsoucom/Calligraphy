"""Policy-driven exact-glyph character-form research for the general CWSR composer.

Loads registered source URLs and licensing notes from Layer-1 knowledge, builds
separate simplified/traditional exact-glyph queries, and retains all web results
as unreviewed candidates. No search result is promoted to a verified claim.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from layer1_intelligence.knowledge.knowledge_discovery import execute_web_discovery

POLICY_RELATIVE_PATH = Path("sources/calligraphy/foundations/character_form_resolution_policy_v1.json")
REGISTRY_RELATIVE_PATH = Path("sources/calligraphy/source_registry/sources.json")
GF0013_RELATIVE_PATH = Path("sources/calligraphy/foundations/gf0013_2009_independent_character_standard.json")



def _persist_research_report(report: dict[str, Any], *, context: dict[str, Any]) -> dict[str, Any]:
    """Best-effort local persistence; storage failure never aborts authoring."""
    try:
        from layer1_intelligence.knowledge.knowledge_store import ingest_web_research_report
        return ingest_web_research_report(report, query_contexts=context.get("query_contexts", {}))
    except Exception as exc:
        return {"status": "storage_unavailable", "candidate_rows": 0, "error": str(exc)}


def _research_persistence_result(
    report: dict[str, Any], context: dict[str, Any], *, enabled: bool,
) -> dict[str, Any]:
    """Persist a discovery report only when the caller explicitly permits it."""
    if not enabled:
        return {
            "status": "disabled", "candidate_rows": 0,
            "reason": "Research-report persistence was disabled by the caller.",
        }
    return _persist_research_report(report, context=context)

INDEPENDENT_SOURCE_IDS = ("moe_gf0013_2009_independent_characters",)
COMPOUND_SOURCE_IDS = (
    "moe_modern_common_component_standard_2009",
    "moe_tw_dictionary_character_variants_ids",
    "cns11643_full_character_library",
)
SUPPLEMENTARY_SOURCE_IDS = (
    "chise_ids_database", "cjkvi_ids_dataset", "unicode_unihan_database",
)


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot load character-form research resource: {path}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"Character-form research resource must be a JSON object: {path}")
    return value


def load_character_form_resources(knowledge_root: Path) -> dict[str, Any]:
    """Load policy and registered source records; fail closed on missing references."""
    root = Path(knowledge_root)
    policy = _read_json(root / POLICY_RELATIVE_PATH)
    registry = _read_json(root / REGISTRY_RELATIVE_PATH)
    if policy.get("record_id") != "knowledge.policy.character_form_resolution.v1":
        raise ValueError("Unexpected character-form resolution policy record_id")
    source_rows = registry.get("sources")
    if not isinstance(source_rows, list):
        raise ValueError("Layer-1 source registry must contain a sources list")
    sources = {
        row.get("id"): row for row in source_rows
        if isinstance(row, dict) and isinstance(row.get("id"), str)
    }
    required = set(INDEPENDENT_SOURCE_IDS + COMPOUND_SOURCE_IDS + SUPPLEMENTARY_SOURCE_IDS)
    missing = sorted(required - set(sources))
    if missing:
        raise ValueError("Character-form policy references unregistered sources: " + ", ".join(missing))
    for source_id in required:
        url = sources[source_id].get("url")
        if not isinstance(url, str) or not url.startswith(("https://", "http://")):
            raise ValueError(f"Registered source {source_id!r} has no valid HTTP(S) URL")
    return {"policy": policy, "sources": sources}


def _gf0013_positive_set(knowledge_root: Path) -> set[str]:
    path = Path(knowledge_root) / GF0013_RELATIVE_PATH
    if not path.is_file():
        return set()
    data = _read_json(path)
    official = data.get("official_list", {})
    characters = official.get("characters")
    if (official.get("listed_character_count") != 256 or not isinstance(characters, list)
            or len(characters) != 256
            or any(not isinstance(glyph, str) or len(glyph) != 1 for glyph in characters)
            or len(set(characters)) != 256):
        raise ValueError("GF 0013—2009 positive list is malformed; expected 256 unique single glyphs")
    return set(characters)


def _source_domains(resources: dict[str, Any], source_ids: tuple[str, ...]) -> list[str]:
    from urllib.parse import urlparse
    domains = []
    for source_id in source_ids:
        host = urlparse(resources["sources"][source_id]["url"]).hostname
        if host and host not in domains:
            domains.append(host)
    return domains


def build_character_form_search_requests(
    score: dict[str, Any], *, language: str | None, script_profile: str,
    knowledge_root: Path,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Build separate exact-glyph queries for both Chinese form contexts.

    No simplified/traditional conversion is guessed. Each query preserves the
    input scalar and asks the search provider to find the exact form in the
    corresponding language/jurisdiction. A verified variant mapping may later
    add a different exact glyph as its own research target.
    """
    resources = load_character_form_resources(knowledge_root)
    positive_independent = _gf0013_positive_set(knowledge_root)
    glyphs: list[str] = []
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                glyph = character.get("glyph")
                if isinstance(glyph, str) and len(glyph) == 1 and glyph not in glyphs:
                    glyphs.append(glyph)

    requests: list[dict[str, Any]] = []
    contexts: dict[str, dict[str, Any]] = {}
    for glyph in glyphs:
        codepoint = f"U+{ord(glyph):04X}"
        # GF 0013 is a bounded PRC modern simplified-character positive list.
        gf_hit = language in {"zh-Hans", "zh-CN"} and glyph in positive_independent
        if gf_hit:
            continue
        targets = []
        if not gf_hit:
            targets.append((
                "simplified_zh_Hans_official",
                INDEPENDENT_SOURCE_IDS + (COMPOUND_SOURCE_IDS[0],),
                "simplified Chinese exact-glyph independent-character and component standards",
            ))
        targets.append((
            "traditional_zh_Hant_official",
            (COMPOUND_SOURCE_IDS[0], COMPOUND_SOURCE_IDS[1], COMPOUND_SOURCE_IDS[2]),
            "traditional Chinese exact-glyph official dictionary and component lookup",
        ))
        targets.append((
            "cross_script_ids_supplementary",
            SUPPLEMENTARY_SOURCE_IDS,
            "supplementary IDS and Unicode variant metadata cross-check",
        ))
        for form, source_ids, intent in targets:
            domains = _source_domains(resources, source_ids)
            site_clause = " OR ".join(f"site:{domain}" for domain in domains)
            query = (
                f'"{glyph}" {codepoint} {form.replace("_", " ")} '
                f'Chinese character independent character compound character '
                f'component decomposition IDS {intent} ({site_clause})'
            )
            task_id = f"character-form-{ord(glyph):04X}-{form}"
            requests.append({
                "task_id": task_id,
                "target_task_ids": [task_id],
                "scope": "character",
                "node_id": f"U+{ord(glyph):04X}",
                "domain": "WORK",
                "query": query,
            })
            contexts[task_id] = {
                "exact_glyph": glyph,
                "code_point": codepoint,
                "query_form": form,
                "query_intent": intent,
                "script_profile": script_profile,
                "registered_source_ids": list(source_ids),
                "registered_source_urls": {
                    source_id: resources["sources"][source_id]["url"] for source_id in source_ids
                },
                "registered_license_notes": {
                    source_id: resources["sources"][source_id].get("license")
                    for source_id in source_ids
                },
            }
    return requests, {
        "policy_record_id": resources["policy"]["record_id"],
        "source_registry_path": str(REGISTRY_RELATIVE_PATH),
        "positive_independent_list": {
            "source_id": "moe_gf0013_2009_independent_characters",
            "available": bool(positive_independent),
            "scope": "PRC modern common simplified Chinese forms only",
            "positive_glyph_count": len(positive_independent),
        },
        "unique_glyph_count": len(glyphs),
        "search_request_count": len(requests),
        "variant_mapping_policy": (
            "No counterpart glyph is guessed or converted. The same exact input scalar is "
            "searched in both language/jurisdiction contexts; any mapped counterpart must be "
            "supported by a registered Unicode/official variant record and then searched as "
            "a separate exact-glyph target."
        ),
        "query_contexts": contexts,
    }


def execute_character_form_research(
    score: dict[str, Any], *, language: str | None, script_profile: str,
    knowledge_root: Path, enabled: bool = True, read_limit: int = 5,
    provider: Any = None, reader: Any = None,
    persist_report: bool = True,
) -> dict[str, Any]:
    """Search exact glyphs automatically; keep candidates unreviewed and rights-aware.

    Web research is optional. When disabled, it must not require source-registry
    files. When enabled but local policy/registry data is unavailable, report a
    structured gap and let the composer continue without promoting any evidence.
    """
    if not enabled:
        return {
            "policy_record_id": None,
            "source_registry_path": str(REGISTRY_RELATIVE_PATH),
            "positive_independent_list": {
                "source_id": "moe_gf0013_2009_independent_characters",
                "available": False,
                "scope": "PRC modern common simplified Chinese forms only",
                "positive_glyph_count": 0,
            },
            "unique_glyph_count": 0,
            "search_request_count": 0,
            "query_contexts": {},
            "discovery_status": "disabled",
            "candidates": [],
            "candidate_count": 0,
            "inspected_sources": [],
            "search_errors": [],
            "promotion": "blocked_until_claim_level_review",
        }
    try:
        requests, context = build_character_form_search_requests(
            score, language=language, script_profile=script_profile,
            knowledge_root=knowledge_root,
        )
    except (OSError, UnicodeError, ValueError) as exc:
        return {
            "policy_record_id": None,
            "source_registry_path": str(REGISTRY_RELATIVE_PATH),
            "positive_independent_list": {
                "source_id": "moe_gf0013_2009_independent_characters",
                "available": False,
                "scope": "PRC modern common simplified Chinese forms only",
                "positive_glyph_count": 0,
            },
            "unique_glyph_count": 0,
            "search_request_count": 0,
            "query_contexts": {},
            "discovery_status": "search_unavailable",
            "candidates": [],
            "candidate_count": 0,
            "inspected_sources": [],
            "search_errors": [{
                "error": str(exc),
                "stage": "load_registered_character_form_research_resources",
            }],
            "promotion": "blocked_until_claim_level_review",
            "evidence_policy": (
                "No source policy or registry could be loaded; no web candidate "
                "or character-form claim was created or promoted."
            ),
        }
    if not requests:
        return {
            **context, "discovery_status": "not_required",
            "candidates": [], "candidate_count": 0,
            "inspected_sources": [], "search_errors": [],
            "promotion": "blocked_until_claim_level_review",
        }
    # No credential is a normal optional-research condition, not a composer
    # failure. Avoid one predictable failed HTTP-provider call per glyph.
    # Injected providers remain usable in tests and offline integrations.
    if provider is None and not os.environ.get("BRAVE_SEARCH_API_KEY", "").strip():
        report = {
            **context,
            "discovery_status": "search_unavailable",
            "candidates": [],
            "candidate_count": 0,
            "inspected_sources": [],
            "search_errors": [{
                "stage": "provider_configuration",
                "error": "BRAVE_SEARCH_API_KEY is not configured; optional web research was skipped.",
            }],
            "promotion": "blocked_until_claim_level_review",
            "evidence_policy": (
                "Web research was skipped because no search credential is configured. "
                "The composer continues with local reviewed knowledge; no web candidate "
                "or character-form claim was created or promoted."
            ),
        }
        report["database_persistence"] = _research_persistence_result(
            report, context, enabled=persist_report,
        )
        return report
    try:
        result = execute_web_discovery(
            requests, provider=provider, reader=reader, read_limit=read_limit,
        )
    except Exception as exc:
        report = {
            **context, "discovery_status": "search_unavailable",
            "candidates": [], "candidate_count": 0,
            "inspected_sources": [], "search_errors": [{"error": str(exc)}],
            "promotion": "blocked_until_claim_level_review",
        }
        report["database_persistence"] = _research_persistence_result(
            report, context, enabled=persist_report,
        )
        return report
    for candidate in result.get("candidates", []):
        task_id = candidate.get("task_id")
        candidate["character_form_query_context"] = context["query_contexts"].get(task_id, {})
    errors = result.get("errors", [])
    status = result.get("discovery_status", "completed")
    if errors and not result.get("candidates"):
        status = "search_unavailable"
    report = {
        **context,
        "discovery_status": status,
        "candidates": result.get("candidates", []),
        "candidate_count": result.get("candidate_count", 0),
        "inspected_sources": result.get("inspected_sources", []),
        "inspection_errors": result.get("inspection_errors", []),
        "search_errors": errors,
        "search_request_count": result.get("search_request_count", len(requests)),
        "promotion": "blocked_until_claim_level_review",
        "rights_policy": (
            "Source URLs and license/access notes come from the Layer-1 registry. "
            "Unknown or restricted rights do not authorize copying or redistribution."
        ),
        "evidence_policy": (
            "Search results and retrieved excerpts are unreviewed leads only. "
            "They cannot change character_form_type, verify decomposition, or add component parts."
        ),
    }
    report["database_persistence"] = _research_persistence_result(
        report, context, enabled=persist_report,
    )
    return report
