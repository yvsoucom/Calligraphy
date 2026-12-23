"""Build explicit, evidence-aware analysis tasks for hierarchical CWSR authoring.

This module does not pretend to perform expert interpretation. It prepares
scope-specific evidence packets and required analysis stages for a human/AI
authoring agent. The agent must complete the analyses before treating the
result as a fully authored score.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from jsonschema import Draft202012Validator

try:
    from layer2_notation.notation_system.validation.taxonomy_loader import load_all_domain_taxonomies, load_taxonomy_manifest
except ImportError:
    from taxonomy_loader import load_all_domain_taxonomies, load_taxonomy_manifest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = REPO_ROOT / "layer2_notation" / "notation_system" / "schemas" / "cwsr-score-v1.2.1.schema.json"

def _canonical_contracts(
    score: dict[str, Any], *, allow_unresolved_stroke_plans: bool = False
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Validate the score structure and load every taxonomy partition.

    Hierarchical knowledge analysis runs before research fallback and therefore
    may receive a draft whose character stroke plans are not yet resolved. In
    that analysis-only mode, remove only the character.stroke_plan carrier from
    the copied validation schema so incomplete/partial candidates can be analyzed;
    every other v1.2.1 constraint remains active. The
    composer applies the strict, unmodified schema and semantic validator before
    it can save or return a successful notation instance.
    """
    if not SCHEMA_PATH.is_file():
        raise FileNotFoundError(f"Active CWSR v1.2.1 schema is missing: {SCHEMA_PATH}")
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    if allow_unresolved_stroke_plans:
        # Character nodes are factored into the canonical reusable $defs.character.
        # Keep stroke_plan legal but unconstrained in this analysis-only pass so
        # partial candidates can be inspected. The strict composer/save gate
        # validates the complete plan against the untouched canonical schema.
        character_schema = schema["$defs"]["character"]
        character_schema["required"] = [
            field for field in character_schema.get("required", [])
            if field != "stroke_plan"
        ]
        character_schema.setdefault("properties", {})["stroke_plan"] = {}
    Draft202012Validator(schema).validate(score)
    manifest = load_taxonomy_manifest()
    taxonomies = load_all_domain_taxonomies()
    if set(manifest.get("domains", {})) != set(taxonomies):
        raise ValueError("Loaded taxonomy domains do not match the canonical manifest")
    return manifest, taxonomies

# Compatibility export; authoritative values come from the taxonomy manifest.
DOMAINS = tuple(load_taxonomy_manifest()["domains"])


def _read_json(path: Path) -> Any | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None


def _contains_profile(value: Any, profile: str) -> bool:
    if isinstance(value, dict):
        return any(
            (key in {"script", "script_profile", "scripts"} and
             ((isinstance(child, str) and child.casefold() == profile) or
              (isinstance(child, list) and any(isinstance(x, str) and x.casefold() == profile for x in child))))
            or _contains_profile(child, profile)
            for key, child in value.items()
        )
    if isinstance(value, list):
        return any(_contains_profile(child, profile) for child in value)
    return False


def _relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path)


def _work_evidence(request: Any, knowledge_root: Path) -> list[dict[str, str]]:
    """Return source pointers, never unreviewed source claims."""
    source_root = knowledge_root / "sources" / "calligraphy"
    refs: list[dict[str, str]] = []
    if not source_root.exists():
        return refs

    query_terms = [
        str(value).casefold()
        for value in (getattr(request, "title", None),
                      getattr(request, "style", None),
                      getattr(request, "exemplar", None))
        if isinstance(value, str) and value.strip()
    ]
    profile = str(getattr(request, "script_profile", "")).casefold()
    for path in sorted(source_root.rglob("*.json")):
        if path.name.endswith(".schema.json"):
            continue
        data = _read_json(path)
        if data is None:
            continue
        serialized = json.dumps(data, ensure_ascii=False).casefold()
        reasons = []
        if profile and _contains_profile(data, profile):
            reasons.append("script_profile_reference")
        if any(term in serialized for term in query_terms):
            reasons.append("work_style_or_exemplar_candidate")
        refs.append({"source_ref": _relative(path, knowledge_root),
                     "match_reason": ";".join(reasons) or "knowledge_corpus_candidate"})
    # Stable deduplication. Matching only creates review candidates.
    unique = {}
    for item in refs:
        unique[item["source_ref"]] = item
    return list(unique.values())


def _glyph_evidence(glyph: str, knowledge_root: Path) -> list[dict[str, str]]:
    source_root = knowledge_root / "sources" / "calligraphy"
    refs = []
    if not source_root.exists():
        return refs
    for path in sorted(source_root.rglob("*.json")):
        if path.name.endswith(".schema.json"):
            continue
        data = _read_json(path)
        if data is None:
            continue
        serialized = json.dumps(data, ensure_ascii=False)
        if glyph in serialized:
            refs.append({"source_ref": _relative(path, knowledge_root),
                         "match_reason": "glyph_string_match_requires_scope_review"})
    return refs


def _build_glyph_evidence_index(knowledge_root: Path) -> dict[str, list[dict[str, str]]]:
    source_root = knowledge_root / "sources" / "calligraphy"
    index: dict[str, list[dict[str, str]]] = {}
    if not source_root.exists():
        return index
    for path in sorted(source_root.rglob("*.json")):
        if path.name.endswith(".schema.json"):
            continue
        data = _read_json(path)
        if data is None:
            continue
        serialized = json.dumps(data, ensure_ascii=False)
        ref = _relative(path, knowledge_root)
        for glyph in set(ch for ch in serialized if "一" <= ch <= "鿿"):
            index.setdefault(glyph, []).append({
                "source_ref": ref,
                "match_reason": "glyph_string_match_requires_scope_review",
            })
    return index


def build_hierarchical_analysis_plan(
    score: dict[str, Any],
    request: Any,
    *,
    knowledge_root: Path,
    include_optional_strokes: bool = False,
) -> dict[str, Any]:
    """Create one analysis task per actual work/page/line/character and optional stroke."""
    manifest, taxonomies = _canonical_contracts(
        score, allow_unresolved_stroke_plans=True
    )
    domains = tuple(manifest["domains"])
    domain_guidance = {d: str(taxonomies[d].get("description") or taxonomies[d].get("title") or f"Apply canonical {d} knowledge at this scope.") for d in domains}
    work = score.get("work", {})
    global_refs = _work_evidence(request, knowledge_root)
    glyph_evidence_index = _build_glyph_evidence_index(knowledge_root)
    tasks: list[dict[str, Any]] = []
    node_refs: dict[str, list[str]] = {}

    def add_task(node: dict[str, Any], scope: str, node_id: str,
                 parent_ids: list[str], local_refs: list[dict[str, str]],
                 summary: str | None = None) -> None:
        task_id = f"analyze-{scope}-{node_id}"
        inherited = []
        for parent_id in parent_ids:
            inherited.extend(
                {
                    "source_ref": source_ref,
                    "match_reason": f"inherited_parent_context:{parent_id}",
                }
                for source_ref in node_refs.get(parent_id, [])
            )
        refs = global_refs + inherited + local_refs
        deduped = {item["source_ref"]: item for item in refs}
        source_refs = sorted(deduped)
        node_refs[node_id] = source_refs
        tasks.append({
            "task_id": task_id,
            "scope": scope,
            "node_id": node_id,
            "parent_context_ids": list(parent_ids),
            "required_domains": list(domains),
            "domain_guidance": dict(domain_guidance),
            "source_candidates": [deduped[key] for key in source_refs],
            "analysis_status": "pending",
            "output_targets": {
                "WORK": "work_concept_annotations / scope-specific WORK fields",
                "RHYTHM": "rhythm.annotations and rhythm.relations",
                "PERFORMANCE": "performance.events",
                "cross_level": "explicit relations and parent/child consistency",
                "epistemic": "information.epistemic_status, source_refs, provenance_refs",
            },
            "scope_content": summary,
            "instruction": (
                "Analyze this node in its parent context. Separate inherited constraints, "
                "local findings, cross-level relations, and derived observations. "
                "For each domain, record supported findings and explicitly mark unknown, "
                "not-applicable, or unevidenced properties. Source candidates are leads, "
                "not verified facts. Do not fabricate brushwork, timing, geometry, or gestures."
            ),
        })

    work_id = work.get("work_id", "work")
    add_task(work, "whole_artwork", work_id, [], global_refs,
             work.get("text") or work.get("title"))

    for page in work.get("pages", []):
        page_id = page.get("page_id", "page")
        add_task(page, "page", page_id, [work_id], [], None)
        for line in page.get("lines", []):
            line_id = line.get("line_id", "line")
            add_task(line, "line", line_id, [work_id, page_id], [],
                     line.get("text"))
            for character in line.get("characters", []):
                character_id = character.get("character_id", "character")
                glyph = character.get("glyph", "")
                local = glyph_evidence_index.get(glyph, []) if glyph else []
                add_task(character, "character", character_id,
                         [work_id, page_id, line_id], local, glyph)
                plan = character.get("stroke_plan", {})
                if include_optional_strokes and isinstance(plan, dict):
                    for stroke in plan.get("strokes", []):
                        stroke_id = stroke.get("stroke_id", "stroke")
                        add_task(stroke, "stroke", stroke_id,
                                 [work_id, page_id, line_id, character_id],
                                 local, f"{glyph} / {stroke_id}")

    return {
        "workflow": "whole_artwork_to_page_to_line_to_character_optional_stroke",
        "required_domains": list(domains),
        "taxonomy_manifest_version": manifest.get("taxonomy_manifest_version"),
        "task_count": len(tasks),
        "completed_task_count": 0,
        "analysis_complete": False,
        "knowledge_root": str(knowledge_root),
        "evidence_policy": (
            "Retrieved source candidates are not verified evidence until their "
            "scope, authority, applicability, and provenance are reviewed."
        ),
        "tasks": tasks,
    }

def complete_hierarchical_analysis(analysis_plan: dict[str, Any], reviewed_knowledge: list[dict[str, Any]]) -> dict[str, Any]:
    """Resolve only explicit complete reviewed evidence to exact score nodes."""
    findings: list[dict[str, Any]] = []
    completed = 0
    for task in analysis_plan.get("tasks", []):
        task_findings = []
        domain_status = {}
        for domain in task.get("required_domains", []):
            matches = []
            for record in reviewed_knowledge:
                if str(record.get("domain", "")).upper() != str(domain).upper():
                    continue
                if str(record.get("scope", "")).casefold() != str(task.get("scope", "")).casefold():
                    continue
                if record.get("review_status") not in {"reviewed", "verified"} or record.get("coverage_complete") is not True:
                    continue
                if record.get("coverage_level") == "framework_only" or record.get("rights", {}).get("status") == "blocked":
                    continue
                if task.get("node_id") not in record.get("applies_to", []):
                    continue
                claim, source_ids = record.get("claim"), record.get("source_ids", [])
                if not isinstance(claim, str) or not claim.strip() or not isinstance(source_ids, list):
                    continue
                refs = [x for x in source_ids if isinstance(x, str) and x]
                if not refs:
                    continue
                matches.append({
                    "finding_id": str(record.get("knowledge_id") or record.get("record_id") or "reviewed-finding"),
                    "task_id": task.get("task_id"), "node_id": task.get("node_id"),
                    "scope": task.get("scope"), "domain": domain, "claim": claim.strip(),
                    "source_refs": refs, "evidence_claims": record.get("evidence_claims", []),
                    "evidence_kind": record.get("evidence_kind"),
                    "verification_status": record.get("verification_status", "reviewed_not_independently_verified"),
                    "limitations": record.get("limitations"), "rights": record.get("rights", {}),
                    "source_assessments": record.get("source_assessments", []),
                    "script": record.get("script", ""),
                    "tradition_or_style": record.get("tradition_or_style", record.get("style", "")),
                    "historical_period": record.get("historical_period", ""),
                    "applicability": record.get("applicability", {}),
                    "contradiction_status": record.get("contradiction_status", "not_assessed"),
                    "review_status": record.get("review_status"),
                    "taxonomy_annotation": record.get("taxonomy_annotation") if isinstance(record.get("taxonomy_annotation"), dict) else None,
                    "taxonomy_mapping_review": record.get("taxonomy_mapping_review") if isinstance(record.get("taxonomy_mapping_review"), dict) else None,
                })
            task_findings.extend(matches)
            domain_status[domain] = "complete" if matches else "gap"
        task["findings"], task["domain_status"] = task_findings, domain_status
        task["analysis_status"] = "complete" if domain_status and all(v == "complete" for v in domain_status.values()) else "partial" if any(v == "complete" for v in domain_status.values()) else "pending"
        findings.extend(task_findings)
        if task["analysis_status"] == "complete":
            completed += 1
    total = len(analysis_plan.get("tasks", []))
    return {**analysis_plan, "findings": findings, "finding_count": len(findings),
            "completed_task_count": completed, "task_count": total,
            "analysis_complete": bool(total) and completed == total,
            "analysis_status": "complete" if total and completed == total else "partial" if findings else "pending"}

