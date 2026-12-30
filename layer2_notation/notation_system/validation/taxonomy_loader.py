"""Manifest-driven loader for modular CWSR taxonomies, including typed layout metadata.

Concept extension fields remain domain data: the JSON Schema governs their known
shape while the loader preserves evidence, review status and script applicability.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

TAXONOMY_ROOT = Path(__file__).resolve().parents[1] / "taxonomy"

def _read(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return value

def _inside_root(path_text: str) -> Path:
    path = (TAXONOMY_ROOT / path_text).resolve()
    root = TAXONOMY_ROOT.resolve()
    if path != root and root not in path.parents:
        raise ValueError(f"Path escapes taxonomy root: {path_text}")
    return path

def build_portable_concept_reference(
    domain: str, concept: dict[str, Any], taxonomy_version: str
) -> dict[str, Any]:
    """Build a self-describing reference without treating a local ID as meaning."""
    if domain not in {"WORK", "RHYTHM", "PERFORMANCE"}:
        raise ValueError(f"Unknown CWSR domain: {domain}")
    semantic_definition = concept.get("semantic_definition")
    ontology = concept.get("ontology")
    name = concept.get("name")
    if not isinstance(name, dict) or not isinstance(semantic_definition, dict) or not isinstance(ontology, dict):
        raise ValueError(f"Concept lacks portable semantic fields: {concept.get('id')}")
    return {
        "domain": domain,
        "concept_id": concept["id"],
        "taxonomy_version": taxonomy_version,
        "labels": name,
        "semantic_definition": semantic_definition,
        "ontology": ontology,
        "semantic_review_status": concept.get("semantic_review", {}).get("status", "UNRESOLVED"),
        "review_required": bool(concept.get("semantic_review", {}).get("review_required", True)),
    }


def load_taxonomy_manifest() -> dict[str, Any]:
    data = _read(TAXONOMY_ROOT / "taxonomy_manifest.json")
    if set(data.get("domains", {})) != {"WORK", "RHYTHM", "PERFORMANCE"}:
        raise ValueError("Manifest must declare exactly WORK, RHYTHM, PERFORMANCE")
    return data

def load_domain_taxonomy(domain: str) -> dict[str, Any]:
    top = load_taxonomy_manifest()
    if domain not in top["domains"]:
        raise ValueError(f"Unknown CWSR domain: {domain}")
    path = _inside_root(top["domains"][domain])
    manifest = _read(path)
    if manifest.get("taxonomy_system") != "CWSR" or manifest.get("domain") != domain:
        raise ValueError(f"Domain manifest identity mismatch: {domain}")
    scope_path = (path.parent / manifest["scope_axis_ref"]).resolve()
    if TAXONOMY_ROOT.resolve() not in scope_path.parents:
        raise ValueError("Scope resource escapes taxonomy root")
    scopes = _read(scope_path)["scope_axis"]
    concepts: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in manifest.get("concept_files", []):
        part_path = (path.parent / item["path"]).resolve()
        if path.parent.resolve() not in part_path.parents:
            raise ValueError(f"Concept partition escapes domain directory: {item['path']}")
        part = _read(part_path)
        if part.get("domain") != domain or part.get("role") != item["role"]:
            raise ValueError(f"Concept partition identity mismatch: {part_path}")
        records = part.get("concepts")
        if not isinstance(records, list) or len(records) != item["concept_count"]:
            raise ValueError(f"Concept count mismatch: {part_path}")
        for concept in records:
            cid = concept.get("id")
            if not isinstance(cid, str) or cid in seen:
                raise ValueError(f"Missing or duplicate concept ID: {cid}")
            if concept.get("domain") != domain or not cid.startswith(f"cwsr.{domain.lower()}."):
                raise ValueError(f"Concept domain/ID mismatch: {cid}")
            semantic_definition = concept.get("semantic_definition")
            ontology = concept.get("ontology")
            semantic_review = concept.get("semantic_review")
            if (not isinstance(semantic_definition, dict) or not semantic_definition
                    or any(not isinstance(v, str) or not v.strip() for v in semantic_definition.values())):
                raise ValueError(f"Concept has no valid portable semantic_definition: {cid}")
            if (not isinstance(ontology, dict) or ontology.get("kind") not in {
                    "class", "relation", "attribute", "process", "event", "role",
                    "artifact", "method", "model", "other", "unresolved"}
                    or not isinstance(ontology.get("subject_area"), dict)
                    or set(ontology.get("scope", [])) != set(concept.get("scope", []))):
                raise ValueError(f"Concept has invalid or mismatched ontology: {cid}")
            if (not isinstance(semantic_review, dict)
                    or not isinstance(semantic_review.get("review_required"), bool)
                    or semantic_review.get("status") not in {
                        "UNRESOLVED", "CANDIDATE", "PENDING_DOMAIN_REVIEW",
                        "REVIEWED", "APPROVED", "REJECTED"}):
                raise ValueError(f"Concept has invalid semantic review status: {cid}")
            for relation in concept.get("relations", []):
                predicate = relation.get("predicate") if isinstance(relation, dict) else None
                target = relation.get("target") if isinstance(relation, dict) else None
                if (not isinstance(predicate, dict) or not isinstance(predicate.get("term"), str)
                        or not isinstance(predicate.get("definition"), dict)
                        or not isinstance(target, dict) or not isinstance(target.get("labels"), dict)
                        or not isinstance(target.get("semantic_definition"), dict)):
                    raise ValueError(f"Concept has a non-portable or untyped semantic relation: {cid}")
            seen.add(cid)
            concepts.append(concept)
    if len(concepts) != manifest.get("concept_count"):
        raise ValueError(f"Domain concept count mismatch: {domain}")
    result = {k:v for k,v in manifest.items() if k not in {"concept_files","concept_count","scope_axis_ref"}}
    result["scope_axis"] = scopes
    result["concepts"] = concepts
    return result

def load_all_domain_taxonomies() -> dict[str, dict[str, Any]]:
    return {d:load_domain_taxonomy(d) for d in load_taxonomy_manifest()["domains"]}
