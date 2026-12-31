"""General-purpose CWSR v1.2.2 authoring pipeline.

This composer turns user-supplied text into a schema-pinned hierarchical score.
Exact local primary-feature sequences take priority. When only source-reported
stroke segmentation is available, Layer 2 retains stable identities and order
without copying execution geometry or inventing stroke labels. Unsupported
stroke classification and brush execution remain explicit. Exact-glyph IDS
snapshots are compared across attributed sources; the highest-trust applicable
description is selected as a candidate while conflicting, atomic and unparsed
source assertions are retained for review.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import argparse
import json
import os
import re
import textwrap
import unicodedata
from dataclasses import dataclass, field

try:
    from layer1_intelligence.notation_authoring.component_stroke_sequence_inference import infer_component_stroke_sequence
except ImportError:
    from component_stroke_sequence_inference import infer_component_stroke_sequence
from copy import deepcopy
from pathlib import Path
from typing import Any, Iterable

try:
    from layer1_intelligence.notation_authoring.component_decomposition import apply_reviewed_component_trees
    from layer1_intelligence.notation_authoring.cns11643_provider import CNS11643Provider, apply_cns11643_component_trees
    from layer1_intelligence.notation_authoring.multi_source_decomposition import apply_multi_source_decomposition
except ImportError:
    from component_decomposition import apply_reviewed_component_trees
    from cns11643_provider import CNS11643Provider, apply_cns11643_component_trees
    from multi_source_decomposition import apply_multi_source_decomposition

try:
    from layer1_intelligence.notation_authoring.hierarchical_knowledge_analysis import (
        build_hierarchical_analysis_plan, complete_hierarchical_analysis,
    )
    from layer1_intelligence.notation_authoring.taxonomy_annotation_mapper import apply_explicit_taxonomy_annotations
    from layer1_intelligence.notation_authoring.taxonomy_mapping_agent import (
        assess_taxonomy_candidates, select_ranked_applicable_findings,
    )
    from layer1_intelligence.notation_authoring.external_instance_evidence import apply_provisional_external_evidence
    from layer1_intelligence.knowledge.reviewed_calligraphy_evidence import (
        apply_reviewed_component_evidence, apply_reviewed_compound_stroke_evidence,
    )
    from layer1_intelligence.knowledge.knowledge_discovery import (
        assess_local_knowledge_coverage, build_web_search_queries,
        execute_web_discovery, load_reviewed_knowledge, retrieve_sqlite_knowledge,
        sqlite_claims_as_partial_knowledge,
    )
    from layer1_intelligence.knowledge.character_form_research import (
        execute_character_form_research,
    )
except ImportError:
    from hierarchical_knowledge_analysis import build_hierarchical_analysis_plan, complete_hierarchical_analysis
    from taxonomy_annotation_mapper import apply_explicit_taxonomy_annotations
    from taxonomy_mapping_agent import assess_taxonomy_candidates, select_ranked_applicable_findings
    from layer1_intelligence.notation_authoring.external_instance_evidence import apply_provisional_external_evidence
    from layer1_intelligence.knowledge.reviewed_calligraphy_evidence import (
        apply_reviewed_component_evidence, apply_reviewed_compound_stroke_evidence,
    )
    from layer1_intelligence.knowledge.knowledge_discovery import (
        assess_local_knowledge_coverage, build_web_search_queries,
        execute_web_discovery, load_reviewed_knowledge, retrieve_sqlite_knowledge,
        sqlite_claims_as_partial_knowledge,
    )
    from layer1_intelligence.knowledge.character_form_research import (
        execute_character_form_research,
    )

try:
    from layer2_notation.notation_system.validation.taxonomy_loader import (
        build_portable_concept_reference, load_all_domain_taxonomies, load_taxonomy_manifest,
    )
    from layer2_notation.notation_system.validation.score_semantic_validator import validate_score
    from layer2_notation.notation_system.validation.cwsr_schema_loader import build_score_validator
except ImportError:  # module execution from package root is preferred
    from taxonomy_loader import build_portable_concept_reference, load_all_domain_taxonomies, load_taxonomy_manifest
    from score_semantic_validator import validate_score
    from cwsr_schema_loader import build_score_validator

try:
    from layer1_intelligence.notation_authoring.character_knowledge_resolver import (
        resolve_character_knowledge, run_notation_agent_for_character_gaps,
    )
except ImportError:
    from character_knowledge_resolver import (
        resolve_character_knowledge, run_notation_agent_for_character_gaps,
    )

REPO_ROOT = Path(__file__).resolve().parents[2]
KNOWLEDGE_ROOT = REPO_ROOT / "layer1_intelligence" / "knowledge"
SCRIPT_PROFILES = {"kaishu", "xingshu", "caoshu", "lishu", "zhuanshu", "other"}
SCRIPT_NAMES = {"kaishu": {"kaishu", "楷书", "楷書"}, "xingshu": {"xingshu", "行书", "行書"}, "caoshu": {"caoshu", "草书", "草書"}, "lishu": {"lishu", "隶书", "隸書"}, "zhuanshu": {"zhuanshu", "篆书", "篆書"}, "other": {"other"}}
SCHEMA_ID = "cwsr.calligraphy_score"
SCHEMA_VERSION = "1.2.2"
SCHEMA_PATH = REPO_ROOT / "layer2_notation" / "notation_system" / "schemas" / "cwsr-score-v1.2.2.schema.json"
NEUTRAL_RHYTHM_PERFORMANCE_PROFILE_PATH = (
    REPO_ROOT / "layer1_intelligence" / "notation_authoring" / "profiles"
    / "cwsr_neutral_rhythm_performance_v1.0.0.json"
)



@dataclass
class AuthoringRequest:
    text: str
    script_profile: str = "kaishu"
    title: str | None = None
    scenario: str | None = None
    language: str | None = None
    style: str | None = None
    exemplar: str | None = None
    creator: str | None = None
    authoring_intent: str | None = None
    evidence_constraints: str | None = None
    composition_intent: str | None = None
    rhythm_intent: str | None = None
    performance_intent: str | None = None
    score_id: str | None = None
    score_version: str = "1.2.2-draft"
    composition: dict[str, Any] = field(default_factory=dict)
    rhythm: dict[str, Any] | None = None
    performance: dict[str, Any] | None = None
    page_work_relations: list[dict[str, Any]] = field(default_factory=list)
    line_work_relations: dict[int, list[dict[str, Any]]] = field(default_factory=dict)
    line_rhythm_relations: dict[int, list[dict[str, Any]]] = field(default_factory=dict)
    source_refs: list[str] = field(default_factory=list)
    text_source_refs: list[str] = field(default_factory=list)
    text_provenance: dict[str, Any] | None = None
    additional_provenance: list[dict[str, Any]] = field(default_factory=list)
    work_attributes: dict[str, Any] = field(default_factory=dict)
    knowledge_roots: list[str] = field(default_factory=list)
    # Layer-2 instance-specific plans keyed by character_id or glyph.
    stroke_plans: dict[str, dict[str, Any]] = field(default_factory=dict)
    # Exact component-glyph local stroke sequences, keyed by component glyph.
    component_stroke_sequences: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    # Sourced cross-component precedence edges; no spatial-order guess is implicit.
    component_order_constraints: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    # Claim-level reviewed external evidence for provisional instance composition.
    external_character_evidence: list[dict[str, Any]] = field(default_factory=list)
    # Explicit IDS trees keyed by character_id (preferred) or glyph; never inferred from candidates.
    component_trees: dict[str, dict[str, Any]] = field(default_factory=dict)
    # Recursively use reviewed exact-scope component records unless disabled.
    auto_decompose_components: bool = True
    # CNS11643 is a separately licensed external source; never load it implicitly into MIT score instances.
    use_cns11643: bool = False
    # Records whether optional request values were explicit, inferred, or defaulted.
    request_normalization: dict[str, str] = field(default_factory=dict)



def _load_reviewed_calligraphy_evidence(knowledge_root: Path) -> dict[str, Any]:
    """Load the curated exact-glyph component/compound evidence corpus."""
    path = (
        Path(knowledge_root) / "sources" / "calligraphy" / "reviewed"
        / "kaishu_component_stroke_evidence_v1.json"
    )
    if not path.is_file():
        return {"sources": [], "component_records": [], "compound_stroke_records": [],
                "source_available": False}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read reviewed calligraphy evidence corpus: {path}") from exc
    for key in ("component_records", "compound_stroke_records"):
        if not isinstance(data.get(key, []), list):
            raise ValueError(f"Reviewed calligraphy evidence field {key!r} must be a list")
    sources = data.get("sources", data.get("source_assessments", []))
    if not isinstance(sources, list):
        raise ValueError("Reviewed calligraphy evidence source_assessments must be a list")
    required_dimensions = {
        "institutional_authority", "claim_specificity", "method_transparency",
        "editorial_review", "independence_and_stability",
    }
    for source in sources:
        assessment = source.get("reliability_assessment", {}) if isinstance(source, dict) else {}
        dimensions = assessment.get("dimension_scores", {}) if isinstance(assessment, dict) else {}
        if (not isinstance(source, dict) or not source.get("source_id")
                or not isinstance(source.get("url"), str)
                or not source["url"].startswith(("https://", "http://"))
                or assessment.get("assessment_status") != "reviewed_source_suitability"
                or assessment.get("promotion_effect") != "none"
                or set(dimensions) != required_dimensions
                or any(not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 5
                       for value in dimensions.values())
                or not assessment.get("rationale") or not assessment.get("reviewer")):
            raise ValueError("Each reviewed evidence source requires a URL and complete, non-promoting source reliability assessment")
    return {
        "sources": sources,
        "component_records": data.get("component_records", []),
        "compound_stroke_records": data.get("compound_stroke_records", []),
        "source_available": True,
        "record_id": data.get("record_id"),
        "version": data.get("version"),
    }



GF0013_STANDARD_RELATIVE_PATH = (
    Path("sources") / "calligraphy" / "foundations"
    / "gf0013_2009_independent_character_standard.json"
)
GF0013_SOURCE_REF = "knowledge.standard.gf0013_2009.modern_common_independent_characters"


def _load_gf0013_independent_characters(knowledge_root: Path) -> dict[str, Any]:
    """Load and strictly validate the complete GF 0013—2009 positive list."""
    path = Path(knowledge_root) / GF0013_STANDARD_RELATIVE_PATH
    if not path.is_file():
        return {"available": False, "characters": set(), "source_ref": GF0013_SOURCE_REF}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read GF 0013—2009 knowledge record: {path}") from exc
    official = data.get("official_list", {})
    characters = official.get("characters")
    if (official.get("listed_character_count") != 256
            or not isinstance(characters, list)
            or len(characters) != 256
            or any(not isinstance(item, str) or len(item) != 1 for item in characters)
            or len(set(characters)) != 256):
        raise ValueError(
            "GF 0013—2009 list must contain exactly 256 unique single-code-point characters"
        )
    grouped = official.get("grouped_by_pinyin_initial")
    group_counts = official.get("group_counts")
    if not isinstance(grouped, dict) or not isinstance(group_counts, dict):
        raise ValueError("GF 0013—2009 list requires grouped pinyin data and group counts")
    grouped_chars = []
    for initial, glyphs in grouped.items():
        if not isinstance(glyphs, str) or len(glyphs) != group_counts.get(initial):
            raise ValueError(f"GF 0013—2009 pinyin group {initial!r} has an invalid count")
        grouped_chars.extend(glyphs)
    if len(grouped_chars) != 256 or set(grouped_chars) != set(characters):
        raise ValueError("GF 0013—2009 grouped index does not match the 256-character list")
    return {
        "available": True, "characters": set(characters),
        "source_ref": GF0013_SOURCE_REF, "record_id": data.get("record_id"),
        "standard_number": data.get("authority", {}).get("standard_number"),
    }


def _apply_character_form_classification(
    score: dict[str, Any], request: AuthoringRequest, knowledge_root: Path
) -> dict[str, Any]:
    """Assign a binary structural class to every occurrence and keep evidence separate."""
    standard = _load_gf0013_independent_characters(knowledge_root)
    simplified_scope = request.language in {"zh-Hans", "zh-CN"}
    counts = {
        "independent_verified_gf0013": 0,
        "compound_verified_reviewed_components": 0,
        "compound_provisional": 0,
        "occurrences": 0,
    }
    has_gf_provenance = False
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                glyph = character.get("glyph")
                if not isinstance(glyph, str) or len(glyph) != 1:
                    raise ValueError("Character-form classification requires one exact Unicode glyph")
                counts["occurrences"] += 1
                components = character.get("components", [])
                verified_components = [
                    item for item in components
                    if isinstance(item, dict)
                    and item.get("decomposition_status") == "verified_exact_glyph"
                    and isinstance(item.get("component_id"), str)
                    and item.get("component_id")
                ] if isinstance(components, list) else []
                component_ids = {item.get("component_id") for item in verified_components}
                component_refs = sorted({
                    ref for item in verified_components
                    for ref in item.get("source_refs", []) if isinstance(ref, str)
                })
                component_provenance = sorted({
                    ref for item in verified_components
                    for ref in item.get("provenance_refs", []) if isinstance(ref, str)
                })
                is_gf_member = (
                    standard["available"] and simplified_scope
                    and glyph in standard["characters"]
                )
                if is_gf_member:
                    character["character_form_type"] = "independent"
                    character["character_form_evidence"] = {
                        "evidence_status": "verified",
                        "review_required": False,
                        "evidence_kind": "positive_membership_gf0013_2009",
                        "exact_glyph": glyph,
                        "language_scope": request.language,
                        "standard_number": "GF 0013—2009",
                        "source_refs": [GF0013_SOURCE_REF],
                        "provenance_refs": ["prov-gf0013-2009"],
                        "rationale": "Exact modern simplified glyph is a positive member of the official 256-character independent-character list.",
                    }
                    # Independent characters may be analyzed as strokes only. Candidate or
                    # conflicting pictorial/IDS trees must not survive as character components.
                    character.pop("components", None)
                    character.pop("component_tree", None)
                    attrs = character.get("information", {}).get("attributes", {})
                    if isinstance(attrs, dict):
                        attrs.pop("character_component_structure", None)
                    counts["independent_verified_gf0013"] += 1
                    has_gf_provenance = True
                elif len(component_ids) >= 2 and component_refs:
                    character["character_form_type"] = "compound"
                    character["character_form_evidence"] = {
                        "evidence_status": "verified",
                        "review_required": False,
                        "evidence_kind": "reviewed_exact_glyph_component_structure",
                        "exact_glyph": glyph,
                        "language_scope": request.language or "unspecified",
                        "source_refs": component_refs,
                        "provenance_refs": component_provenance,
                        "rationale": "At least two distinct components are supported by reviewed exact-glyph structural evidence for the authored script scope.",
                    }
                    counts["compound_verified_reviewed_components"] += 1
                else:
                    character["character_form_type"] = "compound"
                    character["character_form_evidence"] = {
                        "evidence_status": "provisional",
                        "review_required": True,
                        "evidence_kind": "binary_fallback_compound_pending_exact_decomposition",
                        "exact_glyph": glyph,
                        "language_scope": request.language or "unspecified",
                        "source_refs": [],
                        "provenance_refs": [],
                        "rationale": (
                            "The project requires a binary 独体字/合体字 output. No applicable positive "
                            "independent-character authority or reviewed exact-glyph compound decomposition "
                            "was available. 'compound' is therefore a provisional routing label for further "
                            "research, not a verified structural claim. Search candidates remain unreviewed "
                            "and do not authorize attaching unsupported component parts."
                        ),
                    }
                    # Existing IDS/CNS material remains explicitly candidate-only;
                    # it cannot verify the compound label or component ownership.
                    counts["compound_provisional"] += 1
    if has_gf_provenance:
        provenance = score.setdefault("provenance", [])
        if not any(item.get("provenance_id") == "prov-gf0013-2009"
                   for item in provenance if isinstance(item, dict)):
            provenance.append({
                "provenance_id": "prov-gf0013-2009",
                "epistemic_status": "sourced",
                "source": "Ministry of Education of the PRC / National Language Commission",
                "description": "GF 0013—2009《现代常用独体字规范》, section 6, complete 256-character list; exact modern simplified-form positive membership.",
            })
    return counts


SCRIPT_COMPONENT_REGISTRY_FILES = {
    "kaishu": "character/work/script_catalogues/kaishu/kaishu_component_registry_v1.1.json",
    "xingshu": "character/work/script_catalogues/xingshu/xingshu_component_registry_v1.0.json",
    "caoshu": "character/work/script_catalogues/caoshu/caoshu_component_registry_v1.0.json",
    "lishu": "character/work/script_catalogues/lishu/lishu_component_registry_v1.0.json",
    "zhuanshu": "character/work/script_catalogues/zhuanshu/zhuanshu_component_registry_v1.0.json",
}


def _enforce_script_component_registry(
    score: dict[str, Any], script_profile: str, repo_root: Path
) -> dict[str, Any]:
    """Canonicalize or reject typed component parts against the selected Layer-2 registry.

    Registry membership establishes reusable component identity only. It does not
    establish that a component belongs to a particular character; that still
    requires the exact-glyph evidence carried by the component record.
    """
    filename = SCRIPT_COMPONENT_REGISTRY_FILES.get(script_profile)
    if filename is None:
        registry_path = None
        allowed_by_glyph: dict[str, list[str]] = {}
    else:
        registry_path = (
            Path(repo_root) / "layer2_notation" / "notation_system" / "taxonomy" / filename
        )
        try:
            registry = json.loads(registry_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError(
                f"Cannot load required {script_profile} Layer-2 component registry: {registry_path}"
            ) from exc
        entries = registry.get("components")
        if not isinstance(entries, list):
            raise ValueError(f"Invalid components list in Layer-2 registry: {registry_path}")
        allowed_by_glyph = {}
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            component_id = entry.get("id") or entry.get("component_id")
            glyph = entry.get("name") or entry.get("glyph")
            if isinstance(component_id, str) and component_id and isinstance(glyph, str) and glyph:
                allowed_by_glyph.setdefault(glyph, []).append(component_id)
        if not allowed_by_glyph:
            raise ValueError(f"Layer-2 component registry has no usable ID/glyph pairs: {registry_path}")

    report = {
        "script_profile": script_profile,
        "registry_path": str(registry_path.relative_to(repo_root)) if registry_path else None,
        "registry_glyph_count": len(allowed_by_glyph),
        "components_examined": 0,
        "components_retained": 0,
        "components_canonicalized": 0,
        "components_rejected": 0,
        "rejected": [],
        "policy": (
            "A typed component part must resolve to an exact ID/glyph pair in the "
            "selected script-specific Layer-2 registry. A unique registry identity "
            "may replace a provisional local ID; ambiguous or absent glyphs are rejected. "
            "Registry membership alone does not prove character-specific decomposition."
        ),
    }

    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                components = character.get("components", [])
                if not isinstance(components, list) or not components:
                    continue
                form_evidence = character.get("character_form_evidence", {})
                if (character.get("character_form_type") == "independent"
                        and isinstance(form_evidence, dict)
                        and form_evidence.get("evidence_status") == "verified"):
                    report["components_rejected"] += len(components)
                    report["rejected"].extend({
                        "character_id": character.get("character_id"),
                        "glyph": character.get("glyph"),
                        "component_glyph": item.get("glyph") if isinstance(item, dict) else None,
                        "reason": "verified_independent_character_has_no_compound_parts",
                    } for item in components)
                    character.pop("components", None)
                    character.pop("component_tree", None)
                    continue

                retained = []
                id_map: dict[str, str] = {}
                for item in components:
                    report["components_examined"] += 1
                    if not isinstance(item, dict):
                        report["components_rejected"] += 1
                        report["rejected"].append({
                            "character_id": character.get("character_id"),
                            "reason": "component_entry_not_object",
                        })
                        continue
                    old_id = item.get("component_id")
                    glyph = item.get("glyph")
                    candidate_ids = allowed_by_glyph.get(glyph, [])
                    if isinstance(old_id, str) and old_id in candidate_ids:
                        canonical_id = old_id
                    elif len(candidate_ids) == 1:
                        canonical_id = candidate_ids[0]
                    else:
                        report["components_rejected"] += 1
                        report["rejected"].append({
                            "character_id": character.get("character_id"),
                            "character_glyph": character.get("glyph"),
                            "component_id": old_id,
                            "component_glyph": glyph,
                            "reason": (
                                "component_glyph_not_in_script_registry"
                                if not candidate_ids else
                                "component_glyph_has_ambiguous_registry_identity"
                            ),
                        })
                        continue
                    if isinstance(old_id, str):
                        id_map[old_id] = canonical_id
                    if old_id != canonical_id:
                        report["components_canonicalized"] += 1
                        note = (
                            f"Component identity normalized to {canonical_id} from the "
                            "selected script-specific Layer-2 registry."
                        )
                        item["notes"] = (str(item.get("notes", "")).strip() + " " + note).strip()
                        item["component_id"] = canonical_id
                    retained.append(item)
                    report["components_retained"] += 1

                for item in retained:
                    parent = item.get("parent_component_id")
                    if isinstance(parent, str):
                        if parent in id_map:
                            item["parent_component_id"] = id_map[parent]
                        else:
                            item.pop("parent_component_id", None)
                    children = item.get("child_component_ids")
                    if isinstance(children, list):
                        item["child_component_ids"] = [
                            id_map[child] for child in children if child in id_map
                        ]
                        if not item["child_component_ids"]:
                            item.pop("child_component_ids", None)
                if retained:
                    character["components"] = retained
                else:
                    character.pop("components", None)
    return report


def _slug(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip()).strip("-").lower()
    return value or "authored-work"


def _taxonomy_pins() -> dict[str, Any]:
    manifest = load_taxonomy_manifest()
    domains = load_all_domain_taxonomies()
    return {
        "taxonomy_manifest_version": manifest["taxonomy_manifest_version"],
        "domains": {name: domains[name]["taxonomy_version"]
                    for name in ("WORK", "RHYTHM", "PERFORMANCE")},
    }


def _attach_portable_semantic_refs(score: dict[str, Any]) -> None:
    """Attach portable concept and structural-scope descriptions to score occurrences."""
    taxonomies = load_all_domain_taxonomies()
    concept_index: dict[str, tuple[str, dict[str, Any], str]] = {}
    for domain, payload in taxonomies.items():
        version = str(payload.get("taxonomy_version", ""))
        for concept in payload.get("concepts", []):
            if isinstance(concept, dict) and isinstance(concept.get("id"), str):
                concept_index[concept["id"]] = (domain, concept, version)
    scope_payload = taxonomies.get("WORK", {}).get("scope_axis", [])
    scope_index = {
        item.get("id"): item for item in scope_payload
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }

    def set_scope(node: dict[str, Any], scope_id: str) -> None:
        scope = scope_index.get(scope_id)
        if scope is not None:
            node.setdefault("scope_id", scope_id)
            node.setdefault("scope_class_ref", deepcopy(scope))

    def set_concept_reference(item: dict[str, Any], domain: str) -> None:
        concept_id = item.get("concept_id")
        resolved = concept_index.get(concept_id) if isinstance(concept_id, str) else None
        if resolved and resolved[0] == domain:
            _, concept, version = resolved
            item.setdefault(
                "concept_ref",
                build_portable_concept_reference(domain, concept, version),
            )

    work = score.get("work")
    if not isinstance(work, dict):
        return
    set_scope(work, "whole_work")
    for item in work.get("work_concept_annotations", []):
        if isinstance(item, dict):
            set_concept_reference(item, "WORK")
    for item in work.get("rhythm", {}).get("annotations", []):
        if isinstance(item, dict):
            set_concept_reference(item, "RHYTHM")
    for item in work.get("performance", {}).get("events", []):
        if isinstance(item, dict):
            set_concept_reference(item, "PERFORMANCE")

    for page in work.get("pages", []):
        if not isinstance(page, dict):
            continue
        set_scope(page, "page")
        for item in page.get("work_concept_annotations", []) + page.get("composition", []):
            if isinstance(item, dict):
                set_concept_reference(item, "WORK")
        for item in page.get("rhythm", {}).get("annotations", []):
            if isinstance(item, dict):
                set_concept_reference(item, "RHYTHM")
        for item in page.get("performance", {}).get("events", []):
            if isinstance(item, dict):
                set_concept_reference(item, "PERFORMANCE")
        for line in page.get("lines", []):
            if not isinstance(line, dict):
                continue
            set_scope(line, "line")
            for item in line.get("work_concept_annotations", []) + line.get("flow", []):
                if isinstance(item, dict):
                    set_concept_reference(item, "WORK")
            for item in line.get("rhythm", {}).get("annotations", []):
                if isinstance(item, dict):
                    set_concept_reference(item, "RHYTHM")
            for item in line.get("performance", {}).get("events", []):
                if isinstance(item, dict):
                    set_concept_reference(item, "PERFORMANCE")
            for character in line.get("characters", []):
                if not isinstance(character, dict):
                    continue
                set_scope(character, "character")
                for item in character.get("work_concept_annotations", []):
                    if isinstance(item, dict):
                        set_concept_reference(item, "WORK")
                for item in character.get("rhythm", {}).get("annotations", []):
                    if isinstance(item, dict):
                        set_concept_reference(item, "RHYTHM")
                for item in character.get("performance", {}).get("events", []):
                    if isinstance(item, dict):
                        set_concept_reference(item, "PERFORMANCE")
                plan = character.get("stroke_plan", {})
                if isinstance(plan, dict):
                    for stroke in plan.get("strokes", []):
                        if not isinstance(stroke, dict):
                            continue
                        set_scope(stroke, "stroke")
                        concept_id = stroke.get("stroke_type_concept_id")
                        resolved = concept_index.get(concept_id) if isinstance(concept_id, str) else None
                        if resolved and resolved[0] == "WORK":
                            _, concept, version = resolved
                            stroke.setdefault(
                                "stroke_type_concept_ref",
                                build_portable_concept_reference("WORK", concept, version),
                            )
                        for item in stroke.get("work_concept_annotations", []):
                            if isinstance(item, dict):
                                set_concept_reference(item, "WORK")
                        for item in stroke.get("rhythm", {}).get("annotations", []):
                            if isinstance(item, dict):
                                set_concept_reference(item, "RHYTHM")
                        for item in stroke.get("performance", {}).get("events", []):
                            if isinstance(item, dict):
                                set_concept_reference(item, "PERFORMANCE")


def parse_text(text: str) -> list[str]:
    """Split only on explicit line breaks; preserve punctuation and blank lines."""
    if not isinstance(text, str) or not text:
        raise ValueError("text must be a non-empty string")
    # Normalize platform line endings only. Do not trim, reflow, or remove punctuation.
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def _compose_node_recursively(
    spec: dict[str, Any],
    *,
    parent_id: str | None = None,
    depth: int = 0,
    traversal: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Compose one typed node and recursively compose its children depth-first.

    The helper is schema-neutral: node builders provide payloads and child keys;
    this function owns deterministic traversal, parent context and trace output.
    """
    if traversal is None:
        traversal = []
    node_type = spec["node_type"]
    node = dict(spec.get("payload", {}))
    id_field = spec["id_field"]
    node_id = node[id_field]
    traversal.append({
        "event": "enter", "node_type": node_type, "node_id": node_id,
        "parent_id": parent_id, "depth": depth,
    })
    child_specs = spec.get("children", [])
    child_key = spec.get("children_key")
    if child_specs:
        if not child_key:
            raise ValueError(f"Recursive node {node_id!r} has children but no children_key")
        node[child_key] = [
            _compose_node_recursively(
                child, parent_id=node_id, depth=depth + 1, traversal=traversal
            )
            for child in child_specs
        ]
    elif child_key:
        node[child_key] = []
    traversal.append({
        "event": "return", "node_type": node_type, "node_id": node_id,
        "parent_id": parent_id, "depth": depth,
    })
    return node


def _trace_score_hierarchy(
    work: dict[str, Any],
) -> list[dict[str, Any]]:
    """Return a depth-first enter/return trace, including supported stroke-plan nodes."""
    events: list[dict[str, Any]] = []

    def visit(
        node_type: str,
        node: dict[str, Any],
        parent_id: str | None,
        depth: int,
    ) -> None:
        id_field = {
            "whole_work": "work_id", "page": "page_id", "line": "line_id",
            "character": "character_id", "stroke": "stroke_id",
        }[node_type]
        node_id = node.get(id_field, node_type)
        events.append({
            "event": "enter", "node_type": node_type, "node_id": node_id,
            "parent_id": parent_id, "depth": depth,
        })
        if node_type == "whole_work":
            children = [("page", item) for item in node.get("pages", [])]
        elif node_type == "page":
            children = [("line", item) for item in node.get("lines", [])]
        elif node_type == "line":
            children = [("character", item) for item in node.get("characters", [])]
        elif node_type == "character":
            plan_strokes = (node.get("stroke_plan") or {}).get("strokes", [])
            source_segmentation = (
                node.get("information", {}).get("attributes", {})
                .get("source_stroke_segmentation", {})
            )
            source_strokes = (
                source_segmentation.get("strokes", [])
                if isinstance(source_segmentation, dict) else []
            )
            children = [
                ("stroke", item) for item in (plan_strokes or source_strokes)
            ]
        else:
            children = []
        for child_type, child in children:
            visit(child_type, child, node_id, depth + 1)
        events.append({
            "event": "return", "node_type": node_type, "node_id": node_id,
            "parent_id": parent_id, "depth": depth,
        })

    visit("whole_work", work, None, 0)
    return events


def _text_information(request: AuthoringRequest, notes: str) -> dict[str, Any]:
    """Build evidence-aware information for text copied from a source or authored by a user."""
    info: dict[str, Any] = {
        "epistemic_status": "sourced" if request.text_source_refs else "authored",
        "notes": notes,
    }
    if request.text_source_refs:
        info["source_refs"] = list(request.text_source_refs)
        provenance_id = (
            request.text_provenance.get("provenance_id")
            if isinstance(request.text_provenance, dict) else None
        )
        if provenance_id:
            info["provenance_refs"] = [provenance_id]
    return info


def _classify_text_unit(glyph: str) -> str:
    """Classify one source code point without treating punctuation as a character.

    CWSR v1.2.2 stores the typed sequence in the extensible line information
    attributes; only character units receive character/stroke-plan nodes.
    """
    if not isinstance(glyph, str) or len(glyph) != 1:
        raise ValueError("A text unit must be exactly one Unicode code point")
    if glyph.isspace() or unicodedata.category(glyph).startswith("Z"):
        return "separator"
    category = unicodedata.category(glyph)
    if category.startswith("P"):
        return "punctuation"
    if category.startswith("S") or category.startswith("C"):
        raise ValueError(
            f"Unsupported non-character symbol {glyph!r} (Unicode category {category}); "
            "use a supported calligraphic character, punctuation mark, or separator"
        )
    return "character"


def _calligraphic_glyphs(text: str) -> set[str]:
    return {glyph for glyph in text if _classify_text_unit(glyph) == "character"}

def _build_recursive_work_tree(
    request: AuthoringRequest,
    lines: list[str],
    work_id: str,
    work_slug: str,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """Build work/page/line/character nodes through one generic recursive composer.

    composition.page_line_counts is an optional explicit partition, e.g. [2, 3].
    It must account for every source line exactly once and never changes text.
    """
    requested_counts = request.composition.get("page_line_counts")
    if requested_counts is None:
        page_line_counts = [len(lines)]
    else:
        if (not isinstance(requested_counts, list) or not requested_counts
                or any(type(value) is not int or value < 1 for value in requested_counts)):
            raise ValueError("composition.page_line_counts must be a non-empty list of positive integers")
        if sum(requested_counts) != len(lines):
            raise ValueError(
                "composition.page_line_counts must sum to the number of source lines "
                f"({len(lines)}); received {sum(requested_counts)}"
            )
        page_line_counts = list(requested_counts)

    page_attributes = {
        key: request.composition[key]
        for key in ("orientation", "density") if key in request.composition
    }
    page_specs: list[dict[str, Any]] = []
    line_specs_flat: list[dict[str, Any]] = []
    line_cursor = 0
    global_line_index = 0
    for page_index, line_count in enumerate(page_line_counts, start=1):
        page_id = f"page-{page_index}"
        line_specs: list[dict[str, Any]] = []
        for _ in range(line_count):
            line_text = lines[line_cursor]
            line_cursor += 1
            global_line_index += 1
            line_id = f"line-{global_line_index}"
            character_specs = []
            text_units = []
            character_index = 0
            for source_index, glyph in enumerate(line_text):
                unit_type = _classify_text_unit(glyph)
                unit = {"source_index": source_index, "text": glyph, "unit_type": unit_type}
                if unit_type == "character":
                    character_index += 1
                    character_id = f"{line_id}-char-{character_index}"
                    unit["character_id"] = character_id
                    character_specs.append({
                        "node_type": "character", "id_field": "character_id",
                        "payload": {
                            "character_id": character_id, "character_index": character_index,
                            "glyph": glyph,
                            "information": _text_information(
                                request,
                                "Text unit copied from the declared transcription source; glyph identity is not a visual segmentation claim."
                                if request.text_source_refs else
                                "Text unit copied from user-supplied content; glyph identity is not a stroke transcription.",
                            ),
                        },
                    })
                text_units.append(unit)
            line_information = _text_information(
                request,
                "Editorial transcription line; not a claim about the source witness's physical column or line layout."
                if request.text_source_refs else
                "Line text preserves the explicit authoring request.",
            )
            line_information.setdefault("attributes", {})["cwsr_text_units"] = text_units
            line_spec = {
                "node_type": "line", "id_field": "line_id",
                "payload": {
                    "line_id": line_id, "line_index": global_line_index,
                    "text": line_text, "information": line_information,
                },
                "children_key": "characters", "children": character_specs,
            }
            line_specs.append(line_spec)
            line_specs_flat.append(line_spec)
        page_payload: dict[str, Any] = {
            "page_id": page_id, "page_index": page_index,
        }
        if page_attributes or request.text_source_refs:
            page_payload["information"] = _text_information(
                request,
                "Editorial transcription page; not a claim about the source witness's physical page or leaf layout."
                if request.text_source_refs else "Page attributes are authored constraints.",
            )
            if page_attributes:
                page_payload["information"]["attributes"] = dict(page_attributes)
        page_specs.append({
            "node_type": "page", "id_field": "page_id",
            "payload": page_payload, "children_key": "lines",
            "children": line_specs,
        })

    work_payload = {
        "work_id": work_id,
        "title": request.title or work_slug,
        "text": request.text,
        "information": {
            **_text_information(
                request,
                "Text structure preserves the declared transcription's editorial line breaks; these do not encode physical source layout."
                if request.text_source_refs else
                "Text structure preserves user-provided line breaks and punctuation.",
            ),
            "attributes": {
                **deepcopy(request.work_attributes),
                **{
                    key: value for key, value in (
                        ("requested_style", request.style),
                        ("requested_exemplar", request.exemplar),
                        ("authoring_scenario", request.scenario),
                        ("authoring_intent", request.authoring_intent),
                        ("evidence_constraints", request.evidence_constraints),
                        ("requested_composition_intent", request.composition_intent),
                        ("requested_rhythm_intent", request.rhythm_intent),
                        ("requested_performance_intent", request.performance_intent),
                    ) if value is not None
                },
            },
        },
    }
    traversal: list[dict[str, Any]] = []
    work = _compose_node_recursively({
        "node_type": "whole_work", "id_field": "work_id",
        "payload": work_payload, "children_key": "pages",
        "children": page_specs,
    }, traversal=traversal)
    return work, traversal, line_specs_flat


def _walk_records(value: Any, path: str = "$") -> Iterable[tuple[str, dict[str, Any]]]:
    if isinstance(value, dict):
        yield path, value
        for key, child in value.items():
            yield from _walk_records(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _walk_records(child, f"{path}[{index}]")


def retrieve_knowledge(
    request: AuthoringRequest,
    knowledge_root: Path | None = None,
) -> dict[str, Any]:
    """Find potentially relevant Layer-1 JSON records without treating them as truth.

    The retrieval report is deliberately conservative: matching metadata creates
    a review candidate, not a verified character/stroke transcription.
    """
    root = knowledge_root or KNOWLEDGE_ROOT
    roots = [Path(p) if Path(p).is_absolute() else REPO_ROOT / p
             for p in request.knowledge_roots] or [root]
    candidates: list[dict[str, Any]] = []
    script_references: list[dict[str, Any]] = []
    style_references: list[dict[str, Any]] = []
    errors: list[str] = []
    glyphs = _calligraphic_glyphs(request.text)
    for base in roots:
        if not base.exists():
            errors.append(f"Knowledge location unavailable: {base}")
            continue
        # The reference catalog is style/script-level evidence, not character transcription.
        catalog_path = base / "script_reference_catalog.json"
        if catalog_path.exists():
            try:
                catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
                script_data = catalog.get("scripts", {}).get(request.script_profile, {})
                for item in script_data.get("reference_works", []):
                    reference = {
                        "title": item.get("title"),
                        "artist": item.get("artist"),
                        "institution": item.get("institution"),
                        "url": item.get("url"),
                        "evidence_scope": item.get("evidence_scope"),
                        "validation_status": item.get("validation_status"),
                        "knowledge_level": "script_or_style_reference",
                    }
                    script_references.append(reference)
                    if request.style and isinstance(item.get("artist"), str) and request.style.casefold() in item["artist"].casefold():
                        style_references.append(reference)
            except (OSError, UnicodeError, json.JSONDecodeError):
                errors.append(f"Could not read script reference catalog: {catalog_path}")
        for path in sorted(base.rglob("*.json")):
            # The reviewed component/stroke corpus has its own exact-scope loader;
            # do not re-list its claims as generic unreviewed discovery candidates.
            if path.name == "kaishu_component_stroke_evidence_v1.json":
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError):
                continue
            for node_path, record in _walk_records(data):
                glyph = record.get("glyph") or record.get("character") or record.get("字")
                if not isinstance(glyph, str) or glyph not in glyphs:
                    continue
                script = record.get("script_profile") or record.get("script")
                if isinstance(script, str):
                    script = script.lower()
                    if script not in SCRIPT_NAMES[request.script_profile]:
                        continue
                style = record.get("style") or record.get("calligrapher") or record.get("exemplar")
                if request.style and isinstance(style, str):
                    if request.style.casefold() not in style.casefold():
                        continue
                candidates.append({
                    "glyph": glyph,
                    "record_path": str(path.relative_to(REPO_ROOT)) if path.is_relative_to(REPO_ROOT) else str(path),
                    "record_pointer": node_path,
                    "script_match": script == request.script_profile if isinstance(script, str) else None,
                    "style_match": bool(request.style and isinstance(style, str) and request.style.casefold() in style.casefold()),
                    "epistemic_status": record.get("epistemic_status") or record.get("status") or "unclassified",
                    "review_required": True,
                    "stroke_plan_imported": False,
                })
    return {
        "candidate_count": len(candidates),
        "script_reference_count": len(script_references),
        "script_references": script_references,
        "style_reference_count": len(style_references),
        "style_references": style_references,
        "matched_glyphs": sorted({item["glyph"] for item in candidates}),
        "unmatched_glyphs": sorted(glyphs - {item["glyph"] for item in candidates}),
        "candidates": candidates,
        "warnings": errors + (["Retrieved records are review candidates; no stroke plan is imported automatically."]
                              if candidates else ["No matching Layer-1 character records found; character-level score only."])
                    + (["Script/style references support context only; they do not validate character-specific stroke order."]
                       if script_references else ["No script-level reference catalog entry found for this profile."]),
    }


def _validate_request(request: AuthoringRequest) -> None:
    if request.script_profile not in SCRIPT_PROFILES:
        raise ValueError(
            f"Unsupported script_profile {request.script_profile!r}; "
            f"choose one of {sorted(SCRIPT_PROFILES)}"
        )
    if request.scenario is not None and (
        not isinstance(request.scenario, str) or not request.scenario.strip()
    ):
        raise ValueError("scenario, when supplied, must be a non-empty descriptive string")
    if not isinstance(request.text, str) or not request.text.strip():
        raise ValueError("text must not be empty")
    if request.rhythm is not None and not isinstance(request.rhythm, dict):
        raise ValueError("rhythm must be an authored CWSR rhythm object")
    if request.performance is not None and not isinstance(request.performance, dict):
        raise ValueError("performance must be an authored CWSR performance object")
    if not isinstance(request.composition, dict):
        raise ValueError("composition must be an object containing optional layout/spatial annotations")
    if not isinstance(request.component_trees, dict):
        raise ValueError("component_trees must map character occurrences or glyphs to explicit IDS trees")
    for key, tree in request.component_trees.items():
        if not isinstance(key, str) or not key or not isinstance(tree, dict):
            raise ValueError("component_trees entries require non-empty string keys and object values")
    if not isinstance(request.auto_decompose_components, bool):
        raise ValueError("auto_decompose_components must be a boolean")


def apply_human_stroke_plan(
    score: dict[str, Any],
    character_id: str,
    stroke_plan: dict[str, Any],
    *,
    author: str,
    calligrapher: str | None = None,
    revision: str = "1",
    rationale: str | None = None,
) -> dict[str, Any]:
    """Apply a human-authored/edited stroke sequence to one Layer-2 occurrence."""
    if not isinstance(author, str) or not author.strip():
        raise ValueError("Human stroke-plan author must be explicitly identified")
    if not isinstance(stroke_plan, dict) or stroke_plan.get("plan_status") != "complete":
        raise ValueError("Human stroke plan must declare plan_status='complete'")
    strokes = stroke_plan.get("strokes")
    if not isinstance(strokes, list) or not strokes:
        raise ValueError("Human stroke plan requires a non-empty determinate stroke sequence")
    characters = [
        character
        for page in score.get("work", {}).get("pages", [])
        for line in page.get("lines", [])
        for character in line.get("characters", [])
    ]
    character = next((item for item in characters if item.get("character_id") == character_id), None)
    if character is None:
        raise ValueError(f"Unknown character occurrence {character_id!r}")
    previous = character.get("stroke_plan")
    plan = deepcopy(stroke_plan)
    normalized = []
    for index, item in enumerate(plan["strokes"], start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Stroke {index} must be an object")
        if item.get("stroke_index", index) != index:
            raise ValueError(f"Stroke sequence must use contiguous stroke_index values; expected {index}")
        if not isinstance(item.get("stroke_type_concept_id"), str) or not item.get("stroke_type_concept_id"):
            raise ValueError(f"Stroke {index} requires a canonical WORK stroke_type_concept_id")
        if not isinstance(item.get("rhythm"), dict) or not isinstance(item.get("performance"), dict):
            raise ValueError(f"Stroke {index} requires explicit RHYTHM and PERFORMANCE objects")
        item["stroke_index"] = index
        original_id = item.get("stroke_id")
        item["stroke_id"] = f"{character_id}-stroke-{index}"
        if original_id and original_id != item["stroke_id"]:
            item.setdefault("information", {}).setdefault("attributes", {})["template_stroke_id"] = original_id
        item.setdefault("information", {})["epistemic_status"] = "authored"
        normalized.append(item)
    plan["strokes"] = normalized
    plan["plan_status"] = "complete"
    authoring = {
        "origin": "human_edited" if isinstance(previous, dict) else "human_authored",
        "author": author.strip(),
        "revision": str(revision),
    }
    if calligrapher:
        authoring["calligrapher"] = calligrapher
    if rationale:
        authoring["rationale"] = rationale
    if isinstance(previous, dict) and previous.get("source_refs"):
        authoring["supersedes_source_refs"] = list(previous["source_refs"])
    plan["authoring"] = authoring
    provenance_id = "prov-human-stroke-plan-" + re.sub(r"[^a-zA-Z0-9_-]+", "-", character_id).strip("-")
    provenance = score.setdefault("provenance", [])
    if not any(item.get("provenance_id") == provenance_id for item in provenance if isinstance(item, dict)):
        provenance.append({
            "provenance_id": provenance_id,
            "epistemic_status": "authored",
            "source": author.strip(),
            "description": f"Human-authored Layer-2 stroke plan for {character.get('glyph', '')}; revision {revision}.",
        })
    for item in plan["strokes"]:
        refs = item.setdefault("information", {}).setdefault("provenance_refs", [])
        if provenance_id not in refs:
            refs.append(provenance_id)
    character["stroke_plan"] = plan
    return score


def save_score_instance(score: dict[str, Any], output_path: Path, *, allow_proposed: bool = True) -> Path:
    """Persist a Layer-2 score only after schema and semantic validation."""
    _annotate_stroke_component_membership(score)
    if str(score.get("schema_version", SCHEMA_VERSION)) == "1.2.2":
        _attach_portable_semantic_refs(score)
    schema_validator = build_score_validator(str(score.get("schema_version", SCHEMA_VERSION)))
    schema_errors = list(schema_validator.iter_errors(score))
    if schema_errors:
        details = [f"{list(error.absolute_path)}: {error.message}" for error in schema_errors]
        raise ValueError("Cannot save invalid CWSR score instance: " + "; ".join(details))
    semantic_errors = validate_score(score, allow_proposed=allow_proposed, require_component_membership=True)
    if semantic_errors:
        raise ValueError("Cannot save semantically invalid CWSR score instance: " + "; ".join(semantic_errors))
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(score, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output_path



def _apply_sqlite_candidate_decompositions(
    score: dict[str, Any], sqlite_report: dict[str, Any], request: AuthoringRequest,
    knowledge_root: Path,
) -> dict[str, Any]:
    """Attach exact-glyph Layer-1 SQLite decompositions as visibly provisional parts.

    SQLite remains read-only. Candidate status, evidence, reviewer metadata and
    limitations are retained; no candidate is promoted or used to assign strokes.
    """
    report = {
        "database_status": sqlite_report.get("status"),
        "candidate_records_examined": 0,
        "candidate_occurrences_attached": 0,
        "candidate_glyphs": [],
        "components_attached": 0,
        "independent_glyphs_skipped": [],
        "explicit_occurrences_preferred": [],
        "policy": (
            "Exact glyph and script-profile match; non-rejected, non-approved database "
            "decompositions are attached as candidate parts before file-based candidates. "
            "Human-supplied component trees take precedence. Candidate parts never "
            "establish stroke ownership or verified character form."
        ),
    }
    if sqlite_report.get("status") != "retrieved":
        report["status"] = "sqlite_candidates_unavailable"
        return report

    standard = _load_gf0013_independent_characters(knowledge_root)
    simplified_scope = request.language in {"zh-Hans", "zh-CN"}
    candidates_by_glyph: dict[str, list[dict[str, Any]]] = {}
    for record in sqlite_report.get("candidate_decompositions", []):
        if not isinstance(record, dict):
            continue
        # Rejected records are retained in the DB for audit but are not candidates
        # for authoring. Only explicit candidate/review-needed states are eligible.
        if record.get("status") not in {"candidate", "needs_review"}:
            continue
        if record.get("script_profile") != request.script_profile:
            continue
        glyph = record.get("glyph")
        if not isinstance(glyph, str) or len(glyph) != 1:
            continue
        report["candidate_records_examined"] += 1
        candidates_by_glyph.setdefault(glyph, []).append(record)

    provenance = score.setdefault("provenance", [])
    attached_glyphs: set[str] = set()
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                glyph = character.get("glyph")
                records = candidates_by_glyph.get(glyph, [])
                if not records:
                    continue
                if standard["available"] and simplified_scope and glyph in standard["characters"]:
                    report["independent_glyphs_skipped"].append(glyph)
                    continue
                character_id = character.get("character_id", "character")
                if (character_id in request.component_trees or glyph in request.component_trees):
                    report["explicit_occurrences_preferred"].append(character_id)
                    continue

                attributes = character.setdefault("information", {}).setdefault("attributes", {})
                candidate_sets = []
                typed_components = []
                for record in records:
                    decomposition_id = record.get("decomposition_id")
                    provenance_id = f"prov-layer1-sqlite-decomposition-{decomposition_id}"
                    source_ids = list(dict.fromkeys(
                        item for item in record.get("source_ids", []) if isinstance(item, str) and item
                    ))
                    evidence = [
                        deepcopy(item) for item in record.get("evidence", [])
                        if isinstance(item, dict)
                    ]
                    provenance_description = (
                        f"SQLite decomposition candidate {decomposition_id} for exact glyph {glyph!r}, "
                        f"script {request.script_profile}; status={record.get('status')}; "
                        f"method={record.get('method')}; source IDs={source_ids}; "
                        f"reviewer={record.get('reviewed_by')!r}; reviewed_at={record.get('reviewed_at')!r}; "
                        f"review rationale={record.get('review_rationale')!r}. "
                        "Attached provisionally; review is not approval."
                    )
                    if not any(
                        isinstance(item, dict) and item.get("provenance_id") == provenance_id
                        for item in provenance
                    ):
                        provenance.append({
                            "provenance_id": provenance_id,
                            "epistemic_status": "sourced",
                            "source": "Layer-1 SQLite knowledge database",
                            "description": provenance_description,
                        })
                    parts = record.get("parts", [])
                    if not isinstance(parts, list) or not parts:
                        continue
                    part_ids: dict[int, str] = {}
                    for part in parts:
                        if not isinstance(part, dict):
                            continue
                        sequence = part.get("sequence")
                        if isinstance(sequence, int) and not isinstance(sequence, bool):
                            part_ids[sequence] = (
                                f"{character_id}:sqlite-decomposition:{decomposition_id}:part:{sequence}"
                            )
                    local_components = []
                    for part in parts:
                        if not isinstance(part, dict):
                            continue
                        sequence = part.get("sequence")
                        part_glyph = part.get("glyph")
                        if (not isinstance(sequence, int) or isinstance(sequence, bool)
                                or not isinstance(part_glyph, str) or len(part_glyph) != 1):
                            continue
                        component_id = part_ids[sequence]
                        child_ids = [
                            part_ids[child.get("sequence")]
                            for child in parts
                            if isinstance(child, dict)
                            and child.get("parent_sequence") == sequence
                            and child.get("sequence") in part_ids
                        ]
                        typed = {
                            "component_id": component_id,
                            "glyph": part_glyph,
                            "role": part.get("role") or "structural_component",
                            "decomposition_status": "candidate",
                            "origin": "sourced",
                            "source_refs": source_ids,
                            "provenance_refs": [provenance_id],
                            "notes": (
                                f"Layer-1 SQLite candidate decomposition {decomposition_id}, part {sequence}; "
                                "provisional only, requires human review. No stroke ownership is inferred."
                            ),
                        }
                        parent_sequence = part.get("parent_sequence")
                        if parent_sequence in part_ids:
                            typed["parent_component_id"] = part_ids[parent_sequence]
                        if child_ids:
                            typed["child_component_ids"] = child_ids
                        if isinstance(part.get("position"), str) and part["position"]:
                            typed["position"] = part["position"]
                        local_components.append(typed)
                    typed_components.extend(local_components)
                    candidate_sets.append({
                        "decomposition_id": decomposition_id,
                        "status": record.get("status"),
                        "method": record.get("method"),
                        "notes": record.get("notes"),
                        "parts": deepcopy(parts),
                        "source_ids": source_ids,
                        "evidence": evidence,
                        "created_by": record.get("created_by"),
                        "created_at": record.get("created_at"),
                        "reviewed_by": record.get("reviewed_by"),
                        "reviewed_at": record.get("reviewed_at"),
                        "review_rationale": record.get("review_rationale"),
                        "provenance_refs": [provenance_id],
                        "review_required": True,
                        "epistemic_status": "SOURCED_CANDIDATE",
                        "limitations": [
                            "Database candidate is not a reviewed or approved character decomposition.",
                            "Candidate component parts do not establish calligraphic component membership of strokes.",
                            "No component-local stroke order, geometry, or brush execution is inferred.",
                        ],
                    })
                if not typed_components:
                    continue
                # Preserve competing DB records as separate candidate sets in the
                # metadata. The typed parts remain individually marked candidate.
                character["components"] = typed_components
                attributes["character_component_structure"] = {
                    "status": "SQLITE_DECOMPOSITION_CANDIDATE",
                    "epistemic_status": "SOURCED_CANDIDATE",
                    "review_required": True,
                    "script_profile": request.script_profile,
                    "candidate_decompositions": candidate_sets,
                    "provenance_refs": list(dict.fromkeys(
                        ref for item in candidate_sets for ref in item["provenance_refs"]
                    )),
                    "limitations": [
                        "Database candidates are displayed for review, not promoted to verified structure.",
                        "Multiple candidate records are alternatives, not a merged decomposition.",
                        "No stroke ownership, component-local stroke order, geometry, or brush execution is inferred.",
                    ],
                }
                report["candidate_occurrences_attached"] += 1
                report["components_attached"] += len(typed_components)
                attached_glyphs.add(glyph)

    report["candidate_glyphs"] = sorted(attached_glyphs)
    report["status"] = "attached" if report["candidate_occurrences_attached"] else "no_applicable_candidates"
    return report


def _attach_character_component_candidates(
    score: dict[str, Any], knowledge_root: Path
) -> dict[str, Any]:
    """Attach sourced decomposition candidates without promoting them to fact."""
    source_path = (
        Path(knowledge_root) / "sources" / "calligraphy" / "foundations"
        / "character_decomposition_cjk_decomp_mit_2026.json"
    )
    if not source_path.is_file():
        return {"source_available": False, "candidate_occurrences": 0, "candidate_glyphs": []}
    try:
        dataset = json.loads(source_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read character decomposition knowledge: {source_path}") from exc
    records = dataset.get("records")
    if not isinstance(records, list):
        raise ValueError("Character decomposition knowledge must contain a records list")
    by_glyph = {
        item.get("glyph"): item for item in records
        if isinstance(item, dict) and isinstance(item.get("glyph"), str)
    }
    provenance_id = "prov-character-decomposition-cjk-decomp-mit-2026"
    provenance = score.setdefault("provenance", [])
    if not any(
        isinstance(item, dict) and item.get("provenance_id") == provenance_id
        for item in provenance
    ):
        source = dataset.get("source", {})
        provenance.append({
            "provenance_id": provenance_id,
            "epistemic_status": "sourced",
            "source": source.get("repository", "curated Layer-1 knowledge record"),
            "description": (
                f"{source.get('title', 'Character decomposition data')} by "
                f"{source.get('original_compiler', 'the upstream compiler')}; revision "
                f"{source.get('source_revision', 'unspecified')}; selected license "
                f"{source.get('license', 'unspecified')}. Pictorial decomposition only; "
                "upstream quality review remains required."
            ),
        })
    occurrences = 0
    glyphs = set()
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                record = by_glyph.get(character.get("glyph"))
                if not record:
                    continue
                # A matching SQLite candidate is the preferred database-first
                # decomposition; do not replace its typed parts with file candidates.
                if character.get("components"):
                    continue
                attributes = character.setdefault("information", {}).setdefault("attributes", {})
                # Also expose the recursive candidate through the typed v1.2.2
                # character.components contract. These remain candidates, not verified
                # calligraphic segmentation.
                typed_components = []
                source_refs = [provenance_id]
                def flatten_component(node: Any, component_id: str, parent_id: str | None,
                                      role: str, position: str | None = None) -> None:
                    if isinstance(node, dict):
                        glyph_value = node.get("glyph", "")
                        children = node.get("components", [])
                    else:
                        glyph_value = str(node)
                        children = []
                    child_ids = [f"{component_id}:{index}" for index in range(1, len(children) + 1)]
                    typed = {
                        "component_id": component_id,
                        "glyph": glyph_value,
                        "role": role,
                        "decomposition_status": "candidate",
                        "origin": "sourced",
                        "source_refs": [dataset.get("source", {}).get("repository", "cjk-decomp")],
                        "provenance_refs": [provenance_id],
                        "notes": "Pictorial decomposition candidate; requires exact-glyph and calligraphic review.",
                    }
                    if parent_id:
                        typed["parent_component_id"] = parent_id
                    if child_ids:
                        typed["child_component_ids"] = child_ids
                    if position:
                        typed["position"] = position
                    typed_components.append(typed)
                    for child_index, child in enumerate(children):
                        flatten_component(child, child_ids[child_index], component_id,
                                          "structural_component")
                for component_index, component_node in enumerate(record.get("components", []), 1):
                    flatten_component(component_node, f"{character['character_id']}:component:{component_index}",
                                      None, "structural_component")
                if typed_components:
                    character["components"] = typed_components
                attributes["character_component_structure"] = {
                    "status": "SOURCE_DECOMPOSITION_CANDIDATE",
                    "epistemic_status": record.get("epistemic_status", "SOURCED_CANDIDATE"),
                    "review_required": True,
                    "operator": record.get("operator"),
                    "components": deepcopy(record.get("components", [])),
                    "source_line": record.get("source_line"),
                    "source_record_id": dataset.get("record_id"),
                    "source_revision": dataset.get("source", {}).get("source_revision"),
                    "source_license": dataset.get("source", {}).get("license"),
                    "provenance_refs": [provenance_id],
                    "limitations": [
                        "Pictorial decomposition candidate, not verified calligraphic component segmentation.",
                        "Does not imply component stroke order or compound stroke composition.",
                    ],
                }
                occurrences += 1
                glyphs.add(character["glyph"])
    return {
        "source_available": True,
        "candidate_occurrences": occurrences,
        "candidate_glyphs": sorted(glyphs),
        "source_record_count": len(records),
        "review_required": True,
    }


def _apply_explicit_component_trees(
    score: dict[str, Any], request: AuthoringRequest
) -> dict[str, Any]:
    """Attach only caller-supplied, provenance-bearing IDS trees to exact occurrences.

    Character-occurrence keys take precedence over glyph keys. Node IDs are
    namespaced per occurrence so a reusable glyph template cannot create
    score-local duplicate IDs. No candidate decomposition is promoted here.
    """
    if not request.component_trees:
        return {"provided_templates": 0, "attached_occurrences": 0, "unmatched_keys": []}
    attached = 0
    matched_keys: set[str] = set()
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                character_id = character.get("character_id")
                glyph = character.get("glyph")
                key = character_id if character_id in request.component_trees else glyph
                if key not in request.component_trees:
                    continue
                tree = deepcopy(request.component_trees[key])
                if tree.get("script_profile") != request.script_profile:
                    raise ValueError(
                        f"component tree for {key!r} has script_profile {tree.get('script_profile')!r}; "
                        f"expected {request.script_profile!r}"
                    )
                root = tree.get("root")
                if not isinstance(root, dict) or root.get("glyph") != glyph:
                    raise ValueError(
                        f"component tree for {key!r} must have root.glyph equal to occurrence glyph {glyph!r}"
                    )
                def namespace_node(node: dict[str, Any], parent_path: str = "root") -> None:
                    old_id = node.get("node_id")
                    if not isinstance(old_id, str) or not old_id:
                        raise ValueError(f"component tree for {key!r} has a node without node_id")
                    node["node_id"] = f"{character_id}:component-tree:{parent_path}:{old_id}"
                    for index, child in enumerate(node.get("children", []), start=1):
                        if not isinstance(child, dict):
                            raise ValueError(f"component tree for {key!r} contains a non-object child")
                        namespace_node(child, f"{parent_path}.{index}")
                namespace_node(root)
                character["component_tree"] = tree
                matched_keys.add(key)
                attached += 1
    return {
        "provided_templates": len(request.component_trees),
        "attached_occurrences": attached,
        "unmatched_keys": sorted(set(request.component_trees) - matched_keys),
        "id_policy": "node IDs are deterministically namespaced by character occurrence",
        "inference_policy": "explicit request input only; no tree is inferred from pictorial candidates or stroke data",
    }


def _annotate_compound_stroke_structures(score: dict[str, Any]) -> dict[str, int]:
    """Expose authored compound constituent grouping without guessing segments."""
    concepts = {
        item.get("id"): item
        for item in load_all_domain_taxonomies().get("WORK", {}).get("concepts", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }
    compound_count = 0
    unresolved_count = 0
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                plan = character.get("stroke_plan", {})
                for stroke in plan.get("strokes", []) if isinstance(plan, dict) else []:
                    concept_id = stroke.get("stroke_type_concept_id")
                    concept = concepts.get(concept_id, {})
                    is_compound = (
                        concept.get("type_kind") == "COMPOUND"
                        or (isinstance(concept_id, str) and concept_id.endswith(".compound"))
                        or concept.get("family") == "compound"
                    )
                    if not is_compound:
                        continue
                    compound_count += 1
                    components = stroke.get("component_stroke_ids")
                    authoring = plan.get("authoring", {}) if isinstance(plan, dict) else {}
                    if isinstance(components, list) and components:
                        structure = {
                            "status": "CONSTITUENT_SEQUENCE_AUTHORED",
                            "constituent_stroke_ids": list(components),
                            "sequence_order": "explicit_order",
                            "review_required": True,
                            "authoring_origin": authoring.get("origin", "unspecified"),
                            "source_refs": stroke.get("information", {}).get("source_refs", []),
                        }
                    else:
                        unresolved_count += 1
                        structure = {
                            "status": "UNRESOLVED_CONSTITUENT_SEQUENCE",
                            "constituent_stroke_ids": [],
                            "sequence_order": "unknown",
                            "review_required": True,
                            "reason": (
                                "Compound taxonomy identity is present, but no explicit "
                                "ordered constituent stroke IDs were supplied. The composer "
                                "does not infer segmentation from the compound name."
                            ),
                        }
                    stroke["compound_stroke_structure"] = structure
    return {
        "compound_stroke_records": compound_count,
        "compound_stroke_records_without_constituent_sequence": unresolved_count,
    }

def _annotate_stroke_component_membership(score: dict[str, Any]) -> dict[str, int]:
    """Record explicit stroke/component membership and both sequence scopes.

    Missing membership remains unresolved; candidate character decomposition is
    never used to assign a stroke to a component.
    """
    assigned = 0
    unresolved = 0
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                plan = character.get("stroke_plan", {})
                strokes = plan.get("strokes", []) if isinstance(plan, dict) else []
                components = character.get("components", [])
                known_component_ids = {
                    item.get("component_id") for item in components
                    if isinstance(item, dict) and isinstance(item.get("component_id"), str)
                }
                candidate_components = any(
                    isinstance(item, dict) and item.get("decomposition_status") != "verified_exact_glyph"
                    for item in components
                )
                reviewed_membership_by_stroke = {}
                if components and not candidate_components:
                    candidate_mapping = {}
                    duplicate_ref = False
                    for component in components:
                        for local_index, stroke_ref in enumerate(component.get("stroke_refs", []), start=1):
                            if stroke_ref in candidate_mapping:
                                duplicate_ref = True
                                break
                            candidate_mapping[stroke_ref] = (
                                component.get("component_id"), local_index,
                                list(component.get("source_refs", [])),
                                list(component.get("provenance_refs", [])),
                            )
                        if duplicate_ref:
                            break
                    expected_stroke_ids = {stroke.get("stroke_id") for stroke in strokes}
                    if not duplicate_ref and set(candidate_mapping) == expected_stroke_ids:
                        reviewed_membership_by_stroke = candidate_mapping
                for stroke in strokes:
                    character_index = stroke.get("character_sequence_index", stroke.get("stroke_index"))
                    supplied_membership = stroke.get("component_membership", {})
                    derived = reviewed_membership_by_stroke.get(stroke.get("stroke_id"))
                    component_id = stroke.get("component_id") or (
                        supplied_membership.get("component_id")
                        if isinstance(supplied_membership, dict) else None
                    ) or (derived[0] if derived else None)
                    component_index = stroke.get("component_sequence_index") or (
                        supplied_membership.get("component_sequence_index")
                        if isinstance(supplied_membership, dict) else None
                    ) or (derived[1] if derived else None)
                    if (not candidate_components and isinstance(component_id, str)
                            and component_id in known_component_ids
                            and isinstance(component_index, int)
                            and not isinstance(component_index, bool) and component_index >= 1):
                        assigned += 1
                        membership = {
                            "status": "ASSIGNED",
                            "component_id": component_id,
                            "component_sequence_index": component_index,
                            "character_sequence_index": character_index,
                            "review_required": candidate_components or stroke.get("component_membership_review_required", False),
                            "source_refs": list(stroke.get("source_refs", [])) or (derived[2] if derived else []),
                            "provenance_refs": derived[3] if derived else [],
                        }
                    else:
                        unresolved += 1
                        membership = {
                            "status": "UNRESOLVED",
                            "component_id": None,
                            "component_sequence_index": None,
                            "character_sequence_index": character_index,
                            "review_required": True,
                            "reason": "No explicit evidence-backed component assignment was supplied; the composer does not infer membership from glyph decomposition.",
                        }
                    stroke["character_sequence_index"] = character_index
                    stroke["component_membership"] = membership
                    if component_index is not None:
                        stroke["component_sequence_index"] = component_index
    return {"strokes_with_component_assignment": assigned,
            "strokes_with_unresolved_component_membership": unresolved}


def _apply_request_stroke_plans(score: dict[str, Any], request: AuthoringRequest) -> None:
    known_keys = set()
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                character_id, glyph = character.get("character_id"), character.get("glyph")
                plan = request.stroke_plans.get(character_id)
                key = character_id if plan is not None else glyph
                if plan is None:
                    plan = request.stroke_plans.get(glyph)
                if plan is None:
                    continue
                known_keys.add(key)
                authoring = plan.get("authoring", {}) if isinstance(plan, dict) else {}
                author = authoring.get("author") or request.creator
                if not author:
                    raise ValueError(f"Human stroke plan for {character_id} requires authoring.author or request.creator")
                apply_human_stroke_plan(
                    score, character_id, plan, author=author,
                    calligrapher=authoring.get("calligrapher"),
                    revision=authoring.get("revision", "1"),
                    rationale=authoring.get("rationale"),
                )
    unknown = set(request.stroke_plans) - known_keys
    if unknown:
        punctuation = sorted(
            key for key in unknown
            if isinstance(key, str) and len(key) == 1
            and _classify_text_unit(key) == "punctuation"
        )
        if punctuation:
            raise ValueError(
                "stroke_plans must target calligraphic character glyphs or character_id values; "
                f"punctuation is a typed text unit, not a character stroke plan: {punctuation}"
            )
        raise ValueError(f"stroke_plans contains unknown glyph/character_id keys: {sorted(unknown)}")


def _apply_component_stroke_sequence_inference(score: dict[str, Any], request: AuthoringRequest) -> dict[str, Any]:
    """Infer only a unique whole-character order from verified component sequences."""
    report = {"examined": 0, "inferred": 0, "ambiguous": [], "unresolved": []}
    if not request.component_stroke_sequences:
        return report
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                if isinstance(character.get("stroke_plan"), dict):
                    continue
                tree = character.get("component_tree")
                if not isinstance(tree, dict):
                    continue
                report["examined"] += 1
                result = infer_component_stroke_sequence(
                    tree, request.component_stroke_sequences,
                    request.component_order_constraints.get(character["character_id"],
                        request.component_order_constraints.get(character["glyph"], [])),
                )
                if result.get("status") != "unique":
                    target = report["ambiguous"] if result.get("status") == "ambiguous" else report["unresolved"]
                    target.append({"character_id": character["character_id"],
                                   "glyph": character["glyph"], **result})
                    continue
                provenance_id = "prov-component-sequence-" + re.sub(
                    r"[^a-zA-Z0-9_-]+", "-", character["character_id"]
                ).strip("-")
                if not any(item.get("provenance_id") == provenance_id
                           for item in score.setdefault("provenance", [])
                           if isinstance(item, dict)):
                    score["provenance"].append({
                        "provenance_id": provenance_id, "epistemic_status": "sourced",
                        "source": ", ".join(result.get("source_refs", [])) or "component-local sequence inputs",
                        "description": "Whole-character sequence uniquely resolved by topological merge of verified component-local stroke chains and sourced cross-component precedence constraints.",
                    })
                strokes = []
                for index, item in enumerate(result["ordered_strokes"], 1):
                    stroke = deepcopy(item["stroke"])
                    stroke["stroke_index"] = index
                    stroke["stroke_id"] = f"{character['character_id']}-stroke-{index}"
                    stroke["character_sequence_index"] = index
                    stroke["component_sequence_index"] = item["component_sequence_index"]
                    info = stroke.setdefault("information", {})
                    info.setdefault("epistemic_status", "inferred")
                    attrs = info.setdefault("attributes", {})
                    attrs["component_sequence_source"] = {
                        "component_glyph": item["component_glyph"],
                        "component_sequence_index": item["component_sequence_index"],
                        "ordering_method": result["ordering_method"],
                    }
                    refs = info.setdefault("provenance_refs", [])
                    if provenance_id not in refs:
                        refs.append(provenance_id)
                    strokes.append(stroke)
                character["stroke_plan"] = {
                    "plan_status": "complete", "strokes": strokes,
                    "source_refs": sorted(set(result.get("source_refs", [])) |
                                          {ref for item in result["ordered_strokes"]
                                           for ref in item["stroke"].get("source_refs", [])}),
                    "authoring": {"origin": "source_derived",
                                  "rationale": result["ordering_method"]},
                }
                report["inferred"] += 1
    return report


def _require_determinate_stroke_plans(score: dict[str, Any]) -> None:
    unresolved = []
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                plan = character.get("stroke_plan")
                strokes = plan.get("strokes") if isinstance(plan, dict) else None
                if not isinstance(strokes, list) or not strokes or plan.get("plan_status") != "complete":
                    segmentation = (
                        character.get("information", {}).get("attributes", {})
                        .get("source_stroke_segmentation")
                    )
                    source_strokes = segmentation.get("strokes") if isinstance(segmentation, dict) else None
                    valid_source_segmentation = (
                        isinstance(segmentation, dict)
                        and segmentation.get("status") == "source_supported_segmentation_only"
                        and isinstance(source_strokes, list)
                        and bool(source_strokes)
                        and segmentation.get("stroke_count") == len(source_strokes)
                        and all(
                            item.get("stroke_index") == index
                            and item.get("stroke_id") == f"{character.get('character_id')}-stroke-{index}"
                            for index, item in enumerate(source_strokes, start=1)
                        )
                    )
                    if valid_source_segmentation:
                        continue
                    unresolved.append(f"{character.get('character_id')} ({character.get('glyph')})")
                    continue
                for index, stroke in enumerate(strokes, start=1):
                    if (stroke.get("stroke_index") != index
                            or not stroke.get("stroke_type_concept_id")
                            or not isinstance(stroke.get("rhythm"), dict)
                            or not isinstance(stroke.get("performance"), dict)):
                        unresolved.append(f"{character.get('character_id')} ({character.get('glyph')}): stroke {index}")
                        break
    if unresolved:
        raise ValueError(
            "Cannot generate a CWSR notation instance: determinate stroke type and sequence, "
            "or an exact source-supported segmentation-only record, is required for each character. "
            "Resolve through reviewed Layer-1 knowledge or an explicit human-authored Layer-2 "
            "stroke plan. Unresolved: " + ", ".join(unresolved)
        )


def _apply_hierarchical_findings(score: dict[str, Any], analysis: dict[str, Any]) -> dict[str, Any]:
    """Attach reviewed findings and provenance to their exact CWSR hierarchy nodes."""
    nodes: dict[str, dict[str, Any]] = {}

    def visit(node: dict[str, Any], id_key: str, child_key: str | None = None) -> None:
        if isinstance(node.get(id_key), str):
            nodes[node[id_key]] = node
        if child_key:
            next_keys = {"pages": ("page_id", "lines"), "lines": ("line_id", "characters"),
                         "characters": ("character_id", None)}
            for child in node.get(child_key, []):
                if isinstance(child, dict) and child_key in next_keys:
                    visit(child, *next_keys[child_key])
        if id_key == "character_id":
            plan = node.get("stroke_plan", {})
            for stroke in plan.get("strokes", []) if isinstance(plan, dict) else []:
                if isinstance(stroke, dict) and isinstance(stroke.get("stroke_id"), str):
                    nodes[stroke["stroke_id"]] = stroke

    visit(score["work"], "work_id", "pages")
    provenance = score.setdefault("provenance", [])
    known = {item.get("provenance_id") for item in provenance if isinstance(item, dict)}
    applied = []
    for finding in analysis.get("findings", []):
        node = nodes.get(finding.get("node_id"))
        if node is None:
            continue
        finding_id = str(finding.get("finding_id") or "finding")
        safe_id = re.sub(r"[^a-zA-Z0-9_-]+", "-", finding_id).strip("-")[:48] or "finding"
        provenance_id = f"prov-knowledge-{safe_id}"
        if provenance_id not in known:
            provenance.append({
                "provenance_id": provenance_id, "epistemic_status": "sourced",
                "source": ", ".join(finding.get("source_refs", [])),
                "description": finding.get("claim", ""),
            })
            known.add(provenance_id)
        information = node.setdefault("information", {})
        attributes = information.setdefault("attributes", {})
        entries = attributes.setdefault("hierarchical_knowledge_findings", [])
        entry = {
            "finding_id": finding_id, "domain": finding.get("domain"),
            "claim": finding.get("claim"),
            "verification_status": finding.get("verification_status"),
            "limitations": finding.get("limitations"),
            "evidence_kind": finding.get("evidence_kind"),
            "rights": finding.get("rights"),
        }
        if entry not in entries:
            entries.append(entry)
        information["source_refs"] = list(dict.fromkeys(
            information.get("source_refs", []) + finding.get("source_refs", [])
        ))
        information["provenance_refs"] = list(dict.fromkeys(
            information.get("provenance_refs", []) + [provenance_id]
        ))
        applied.append({"finding_id": finding_id, "node_id": finding.get("node_id"),
                        "scope": finding.get("scope"), "domain": finding.get("domain"),
                        "provenance_id": provenance_id})
    provenance_by_finding = {
        item["finding_id"]: item["provenance_id"] for item in applied
    }
    taxonomy_application = apply_explicit_taxonomy_annotations(
        score, analysis.get("findings", []),
        provenance_by_finding=provenance_by_finding,
    )
    return {
        "applied_count": len(applied),
        "applied_findings": applied,
        "taxonomy_annotations": taxonomy_application,
    }

def _apply_layout_profile(score: dict[str, Any], request: AuthoringRequest) -> None:
    """Apply configurable defaults without overwriting explicit author values."""
    profile_path = REPO_ROOT / "layer1_intelligence" / "notation_authoring" / "layout_profiles" / "traditional_calligraphy_v1.json"
    profile = {}
    if profile_path.exists():
        try:
            profile = json.loads(profile_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            profile = {}
    overrides = request.composition if isinstance(request.composition, dict) else {}

    def assign(node: dict[str, Any], key: str, value: Any, origin: str) -> None:
        if key not in node and value is not None:
            node[key] = {**deepcopy(value), "origin": origin}

    work = score.get("work", {})
    assign(work, "layout", overrides.get("layout", profile.get("work_layout")), "explicit" if "layout" in overrides else "composer_default")
    for page in work.get("pages", []):
        page_value = overrides.get("page_layout", profile.get("page_layout"))
        assign(page, "layout", page_value, "explicit" if "page_layout" in overrides else "composer_default")
        for line in page.get("lines", []):
            line_value = overrides.get("line_layout", profile.get("line_layout"))
            assign(line, "layout", line_value, "explicit" if "line_layout" in overrides else "composer_default")
            for character in line.get("characters", []):
                by_glyph = overrides.get("character_sizes", {})
                explicit_size = by_glyph.get(character.get("glyph")) if isinstance(by_glyph, dict) else None
                default_size = profile.get("character_size", {"mode": "uniform", "relative_scale": 1.0})
                value = explicit_size if isinstance(explicit_size, dict) else default_size
                assign(character, "size", value, "explicit" if isinstance(explicit_size, dict) else "composer_default")



def _apply_spatial_annotations(score: dict[str, Any], request: AuthoringRequest) -> None:
    """Apply optional human-authored grids and relative geometry from composition input.

    Supported keys: grid, character_geometry (keyed by character_id or glyph),
    and stroke_geometry (keyed by stroke_id or '<glyph>:<stroke_index>').
    No spatial data is invented when these keys are omitted.
    """
    options = request.composition if isinstance(request.composition, dict) else {}
    grid = options.get("grid")
    character_geometry = options.get("character_geometry", {})
    stroke_geometry = options.get("stroke_geometry", {})
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                if isinstance(grid, dict):
                    layout = character.get("layout")
                    if not isinstance(layout, dict):
                        layout = {"origin": "explicit"}
                        character["layout"] = layout
                    if "grid" not in layout:
                        layout["grid"] = deepcopy(grid)
                        layout.setdefault("origin", "explicit")
                if isinstance(character_geometry, dict):
                    geometry = character_geometry.get(character.get("character_id"))
                    if geometry is None:
                        geometry = character_geometry.get(character.get("glyph"))
                    if isinstance(geometry, dict) and "geometry" not in character:
                        character["geometry"] = deepcopy(geometry)
                plan = character.get("stroke_plan", {})
                for stroke in plan.get("strokes", []) if isinstance(plan, dict) else []:
                    if isinstance(stroke_geometry, dict):
                        geometry = stroke_geometry.get(stroke.get("stroke_id"))
                        if geometry is None:
                            geometry = stroke_geometry.get(
                                f"{character.get('glyph')}:{stroke.get('stroke_index')}"
                            )
                        if isinstance(geometry, dict) and "geometry" not in stroke:
                            stroke["geometry"] = deepcopy(geometry)


def compose_score(
    request: AuthoringRequest,
    *,
    allow_proposed: bool = True,
    knowledge_root: Path | None = None,
    research_agent: Any = None,
    use_web_research: bool = True,
    research_read_limit: int = 5,
    taxonomy_mapping_agent: Any = None,
    external_character_evidence: list[dict[str, Any]] | None = None,
    cns11643_online: bool = False,
    knowledge_database_path: Path | None = None,
    persist_research_reports: bool = True,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Compose and validate one generic CWSR v1.2.2 score plus coverage report."""
    _validate_request(request)
    lines = parse_text(request.text)
    work_slug = _slug(request.title or request.text[:32])
    work_id = f"work-{work_slug}"
    work, recursive_traversal, _line_specs = _build_recursive_work_tree(
        request, lines, work_id, work_slug
    )
    pages = work["pages"]
    all_lines = [line for page in pages for line in page["lines"]]
    # Pairwise relations are accepted only as explicit author input. Legacy
    # page-level relations target page 1; line indexes remain global across pages.
    if request.page_work_relations:
        pages[0]["work_relations"] = request.page_work_relations
    for line_index, relations in request.line_work_relations.items():
        index = int(line_index)
        if index < 1 or index > len(all_lines):
            raise ValueError(f"line_work_relations references unknown line index {index}")
        all_lines[index - 1]["work_relations"] = relations
    for line_index, relations in request.line_rhythm_relations.items():
        index = int(line_index)
        if index < 1 or index > len(all_lines):
            raise ValueError(f"line_rhythm_relations references unknown line index {index}")
        all_lines[index - 1].setdefault("rhythm", {})["relations"] = relations
    metadata: dict[str, Any] = {
        "title": request.title or work_slug,
        "script_profile": request.script_profile,
        "description": "General-purpose authored CWSR score. Script selection is an authoring constraint, not evidence of a particular calligrapher or historical execution.",
    }
    if request.language:
        metadata["language"] = request.language
    if request.creator:
        metadata["creator"] = request.creator
    if request.source_refs:
        metadata["source_refs"] = list(request.source_refs)
    if request.style:
        metadata["description"] += f" Requested style: {request.style}."
    if request.exemplar:
        metadata["description"] += f" Requested exemplar: {request.exemplar}."
    if request.scenario:
        metadata["description"] += f" Authoring scenario: {request.scenario}."
    if request.authoring_intent:
        metadata["description"] += f" Authoring intent: {request.authoring_intent}"
    if request.evidence_constraints:
        metadata["description"] += f" Evidence constraints: {request.evidence_constraints}"
    if request.composition:
        # Composition is authored intent. It is stored only if the caller supplies
        # canonical WORK annotations in the v1.2.2 annotation shape.
        annotations = request.composition.get("annotations", [])
        if annotations:
            pages[0]["composition"] = annotations
        for key in ("notes",):
            if key in request.composition:
                pages[0].setdefault("information", {})[key] = request.composition[key]
    score = {
        "$comment": "Copyright (c) 2025-2026 Lican Huang. SPDX-License-Identifier: MIT. See the LICENSE file in the project root for details.",
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "score_id": request.score_id or f"cwsr-{work_slug}-{request.script_profile}-{_slug(request.scenario) if request.scenario else 'general'}-v1-2-2",
        "score_version": request.score_version,
        "taxonomy_versions": _taxonomy_pins(),
        "metadata": metadata,
        "work": work,
        "provenance": [
            deepcopy(request.text_provenance) if isinstance(request.text_provenance, dict) else {
                "provenance_id": "prov-user-authored-text",
                "epistemic_status": "authored",
                "source": "user-supplied authoring request",
                "description": "Text and selected authoring constraints supplied explicitly for this score.",
            },
            *deepcopy(request.additional_provenance),
        ],
    }
    _apply_neutral_rhythm_performance_defaults(score, request)
    _apply_scenario_profile(score, request)
    _apply_layout_profile(score, request)
    effective_knowledge_root = knowledge_root or KNOWLEDGE_ROOT
    # JSON files and registries are canonical. SQLite is never consulted
    # implicitly; an explicit path is a legacy local-cache opt-in only.
    if knowledge_database_path is None:
        sqlite_knowledge = {
            "status": "disabled_noncanonical",
            "candidate_decompositions": [],
            "source_records": [],
            "reason": "SQLite is noncanonical and no explicit legacy cache path was supplied.",
        }
        sqlite_component_coverage = {
            "status": "disabled_noncanonical",
            "candidate_records_examined": 0,
            "candidate_occurrences_attached": 0,
            "candidate_glyphs": [],
            "components_attached": 0,
            "policy": "SQLite is noncanonical and is not queried unless an explicit legacy cache path is supplied.",
        }
    else:
        sqlite_knowledge = retrieve_sqlite_knowledge(
            knowledge_database_path, glyphs=_calligraphic_glyphs(request.text),
            script_profile=request.script_profile,
        )
        sqlite_component_coverage = _apply_sqlite_candidate_decompositions(
            score, sqlite_knowledge, request, effective_knowledge_root,
        )
    # Then resolve exact local file-based character records. Where only a
    # source-ordered segmentation record exists, only stroke identities/order
    # are retained; execution geometry remains in the Layer-1 evidence corpus.
    character_knowledge = resolve_character_knowledge(
        score,
        request,
        knowledge_root=effective_knowledge_root,
        repo_root=REPO_ROOT,
    )
    _apply_request_stroke_plans(score, request)
    component_structure_coverage = _attach_character_component_candidates(
        score, effective_knowledge_root
    )
    reviewed_evidence = _load_reviewed_calligraphy_evidence(effective_knowledge_root)
    target_character_form = (
        "modern standardized simplified Chinese character"
        if request.language in {"zh-Hans", "zh-CN"} else
        "modern standardized traditional Chinese character"
        if request.language in {"zh-Hant", "zh-TW", "zh-HK"} else None
    )
    reviewed_component_coverage = apply_reviewed_component_evidence(
        score, reviewed_evidence["component_records"], reviewed_evidence["sources"],
        script_profile=request.script_profile,
        character_form=target_character_form,
    )
    component_tree_coverage = _apply_explicit_component_trees(score, request)
    component_tree_coverage["reviewed_auto_decomposition"] = apply_reviewed_component_trees(
        score, reviewed_evidence["component_records"],
        script_profile=request.script_profile, character_form=target_character_form,
        enabled=request.auto_decompose_components,
    )
    # Multi-source IDS comparison checks every exact-glyph occurrence, including
    # those with pre-existing reviewed trees. It never overwrites explicit/reviewed
    # trees; for other glyphs it selects the highest-rated applicable IDS candidate,
    # retaining conflicting, atomic and unparsed assertions without assigning
    # calligraphic stroke ownership or character-form class.
    component_tree_coverage["multi_source_ids"] = apply_multi_source_decomposition(
        score, effective_knowledge_root, script_profile=request.script_profile,
        language=request.language, enabled=request.auto_decompose_components,
    )
    # Exact reviewed local records remain higher-specificity overrides. CNS11643
    # fills remaining occurrences with standard-glyph IDS candidates only.
    cns_provider = CNS11643Provider(online=cns11643_online)
    component_tree_coverage["cns11643"] = apply_cns11643_component_trees(
        score, script_profile=request.script_profile, provider=cns_provider,
        enabled=request.auto_decompose_components and request.use_cns11643,
    )
    component_sequence_inference = _apply_component_stroke_sequence_inference(score, request)
    _apply_spatial_annotations(score, request)
    if request.rhythm is None:
        _materialize_default_rhythm_events(score)
    coverage_external_evidence = apply_provisional_external_evidence(
        score,
        external_character_evidence if external_character_evidence is not None
        else request.external_character_evidence,
        script_profile=request.script_profile,
    )
    # Run the compound-stroke audit after all stroke-plan enrichment. Component
    # evidence and compound constituent evidence remain independent tracks.
    compound_structure_coverage = _annotate_compound_stroke_structures(score)
    reviewed_compound_coverage = apply_reviewed_compound_stroke_evidence(
        score, reviewed_evidence["compound_stroke_records"], reviewed_evidence["sources"],
        script_profile=request.script_profile,
        character_form=target_character_form,
    )
    character_form_coverage = _apply_character_form_classification(
        score, request, effective_knowledge_root
    )
    # Enforce script-specific Layer-2 component identity after character-form
    # classification and before stroke membership is materialized. Verified
    # independent characters therefore cannot regain compound parts.
    component_registry_coverage = _enforce_script_component_registry(
        score, request.script_profile, REPO_ROOT
    )
    # External evidence may add or replace stroke plans; annotate membership
    # only after all plan-authoring stages have completed.
    component_membership_coverage = _annotate_stroke_component_membership(score)
    coverage = retrieve_knowledge(request, knowledge_root)
    coverage["character_component_structure"] = component_structure_coverage
    coverage["reviewed_component_evidence"] = reviewed_component_coverage
    coverage["component_trees"] = component_tree_coverage
    coverage["compound_stroke_structure"] = compound_structure_coverage
    coverage["reviewed_compound_stroke_evidence"] = reviewed_compound_coverage
    coverage["component_membership"] = component_membership_coverage
    coverage["character_form_classification"] = character_form_coverage
    coverage["script_component_registry"] = component_registry_coverage
    coverage["component_stroke_sequence_inference"] = component_sequence_inference
    coverage["sqlite_knowledge"] = sqlite_knowledge
    coverage["sqlite_component_decompositions"] = sqlite_component_coverage
    coverage["knowledge_retrieval_order"] = [
        "shared_layer1_sqlite_database",
        "local_layer1_file_records",
        "reviewed_knowledge_gap_analysis",
        "external_web_research_for_remaining_gaps",
    ]
    coverage["character_knowledge"] = character_knowledge
    coverage["external_instance_evidence"] = coverage_external_evidence
    recursive_traversal = _trace_score_hierarchy(score["work"])
    coverage["recursive_composition"] = {
        "strategy": "depth_first_recursive",
        "canonical_hierarchy": ["whole_work", "page", "line", "character", "stroke"],
        "page_line_counts": [len(page.get("lines", [])) for page in pages],
        "node_events": recursive_traversal,
        "node_count": sum(event["event"] == "enter" for event in recursive_traversal),
        "traversal_order": "source_order_depth_first_with_parent_return",
        "stroke_nodes_included": any(
            event["node_type"] == "stroke" and event["event"] == "enter"
            for event in recursive_traversal
        ),
    }
    analysis_plan = build_hierarchical_analysis_plan(
        score, request, knowledge_root=effective_knowledge_root,
        include_optional_strokes=True,
    )
    character_knowledge_by_glyph = {
        item["glyph"]: item
        for item in character_knowledge.get("occurrences", [])
    }
    for task in analysis_plan.get("tasks", []):
        if task.get("scope") == "character":
            glyph_knowledge = character_knowledge_by_glyph.get(
                task.get("scope_content"), {}
            )
            task["character_knowledge"] = {
                "knowledge_status": glyph_knowledge.get("knowledge_status"),
                "stroke_plan_added": glyph_knowledge.get("stroke_plan_added", False),
                "source_records": glyph_knowledge.get("source_records", []),
                "gaps": glyph_knowledge.get("gaps", []),
            }
    reviewed_records = load_reviewed_knowledge(effective_knowledge_root)
    sqlite_partial_records = sqlite_claims_as_partial_knowledge(sqlite_knowledge, analysis_plan)
    reviewed_records.extend(sqlite_partial_records)
    coverage["sqlite_partial_evidence"] = {
        "record_count": len(sqlite_partial_records),
        "coverage_effect": "partial_evidence_only; cannot close a task gap or be applied to the score",
    }
    coverage["local_knowledge_coverage"] = assess_local_knowledge_coverage(
        analysis_plan, reviewed_records
    )
    coverage["analysis_plan"] = complete_hierarchical_analysis(analysis_plan, reviewed_records)
    mapping_reviews = []
    if taxonomy_mapping_agent is not None:
        for finding in coverage["analysis_plan"].get("findings", []):
            if isinstance(finding.get("taxonomy_annotation"), dict):
                continue
            mapping_reviews.append(assess_taxonomy_candidates(
                finding, taxonomy_mapping_agent,
            ))
    coverage["taxonomy_mapping_reviews"] = mapping_reviews
    finding_selection = select_ranked_applicable_findings(
        coverage["analysis_plan"].get("findings", [])
    )
    coverage["accepted_finding_selection"] = {
        "selected_count": len(finding_selection["selected_findings"]),
        "selected_finding_ids": [x.get("finding_id") for x in finding_selection["selected_findings"]],
        "selected_evidence_rankings": finding_selection["selected_evidence_rankings"],
        "unresolved_groups": finding_selection["unresolved_groups"],
        "policy": finding_selection["selection_policy"],
    }
    coverage["taxonomy_mapping_policy"] = (
        "Source evidence is ranked claim-by-claim within declared authority scope. Taxonomy "
        "recommendations require semantic fit, direct evidence support and all five audit stages. "
        "The composer never accepts recommendations. Only reviewed/verified findings with an "
        "explicitly accepted taxonomy annotation are eligible; highest-ranked applicable findings "
        "are selected, while equal-ranked conflicts remain unresolved."
    )
    application_analysis = {
        **coverage["analysis_plan"],
        "findings": finding_selection["selected_findings"],
    }
    coverage["knowledge_findings_application"] = _apply_hierarchical_findings(
        score, application_analysis
    )
    coverage["web_discovery_requests"] = build_web_search_queries(
        coverage["local_knowledge_coverage"]["gaps"],
        title=request.title or work_slug,
        script_profile=request.script_profile,
        style=request.style,
        exemplar=request.exemplar,
    )
    coverage["web_discovery_policy"] = (
        "Requests are generated only for task/domain gaps not covered by reviewed "
        "Layer-1 knowledge. An external search provider must collect candidates; "
        "candidates require claim-level review before use or corpus promotion."
    )
    # Only after SQLite retrieval and local gap analysis, run character-form
    # web research for exact glyphs whose WORK/character knowledge is still open.
    gap_glyphs = {
        str(item.get("scope_content"))
        for item in coverage["local_knowledge_coverage"]["gaps"]
        if item.get("scope") == "character" and item.get("domain") == "WORK"
        and isinstance(item.get("scope_content"), str)
        and len(item.get("scope_content")) == 1
    }
    research_score = deepcopy(score)
    for research_page in research_score.get("work", {}).get("pages", []):
        for research_line in research_page.get("lines", []):
            research_line["characters"] = [
                character for character in research_line.get("characters", [])
                if character.get("glyph") in gap_glyphs
            ]
    if gap_glyphs:
        character_form_web_research = execute_character_form_research(
            research_score, language=request.language,
            script_profile=request.script_profile,
            knowledge_root=effective_knowledge_root, enabled=use_web_research,
            read_limit=research_read_limit,
            persist_report=persist_research_reports,
        )
    else:
        character_form_web_research = {
            "discovery_status": "not_required",
            "reason": "No uncovered exact-glyph WORK/character tasks remain after local knowledge analysis.",
            "unique_glyph_count": 0, "search_request_count": 0,
            "candidates": [], "candidate_count": 0,
        }
    coverage["character_form_web_research"] = character_form_web_research
    if research_agent is not None:
        coverage["character_agent_research"] = run_notation_agent_for_character_gaps(
            character_knowledge,
            repository_root=REPO_ROOT,
            use_web=use_web_research,
            read_limit=research_read_limit,
            agent=research_agent,
        )
    _require_determinate_stroke_plans(score)
    stroke_plan_count = sum(
        1
        for page in score.get("work", {}).get("pages", [])
        for line in page.get("lines", [])
        for character in line.get("characters", [])
        if character.get("stroke_plan")
    )
    coverage["$comment"] = (
        "Copyright (c) 2025-2026 Lican Huang. "
        "SPDX-License-Identifier: MIT. "
        "See the LICENSE file in the project root for details."
    )
    coverage.update({
        "request_normalization": {
            "script_profile": request.request_normalization.get("script_profile", "explicit"),
            "scenario": request.request_normalization.get(
                "scenario", "explicit" if request.scenario else "omitted"
            ),
            "optional_fields": "omitted whole-work RHYTHM/PERFORMANCE sections use the versioned neutral profile; other omitted fields remain unspecified",
            "rhythm": request.request_normalization.get("rhythm", "omitted"),
            "performance": request.request_normalization.get("performance", "omitted"),
            "authored_intent_sections": {
                "composition": bool(request.composition_intent),
                "rhythm": bool(request.rhythm_intent),
                "performance": bool(request.performance_intent),
            },
        },
        "script_profile": request.script_profile,
        "scenario": request.scenario,
        "style": request.style,
        "exemplar": request.exemplar,
        "score_level": "stroke",
        "stroke_plans_composed": stroke_plan_count,
        "character_component_structure": component_structure_coverage,
        "compound_stroke_structure": compound_structure_coverage,
        "stroke_instances_composed": sum(
            len(character.get("stroke_plan", {}).get("strokes", []))
            for page in score["work"]["pages"]
            for line in page["lines"]
            for character in line["characters"]
        ),
        "source_segmented_characters": sum(
            1
            for page in score["work"]["pages"]
            for line in page["lines"]
            for character in line["characters"]
            if isinstance(
                character.get("information", {}).get("attributes", {}).get("source_stroke_segmentation"),
                dict,
            )
        ),
        "source_segmented_stroke_units": sum(
            character.get("information", {}).get("attributes", {})
            .get("source_stroke_segmentation", {}).get("stroke_count", 0)
            for page in score["work"]["pages"]
            for line in page["lines"]
            for character in line["characters"]
        ),
        "reason": (
            "Every character occurrence has a determinate ordered stroke plan. Source-segmented "
            "units retain their stable identity and order without copying path coordinates or "
            "claiming a Chinese stroke-name/subtype. Source-derived primary-feature plans may "
            "still disclose unresolved subordinate subtype detail; human-authored or human-edited "
            "plans remain instance-specific and provenance-backed."
        ),
    })
    # Append Composer-default provenance after knowledge provenance so the
    # established ordering of user-authored and reviewed knowledge records stays stable.
    section_origins = (
        score.get("work", {}).get("information", {}).get("attributes", {})
        .get("rhythm_performance_authoring", {})
    )
    defaulted_sections = [
        name for name, details in section_origins.items()
        if isinstance(details, dict) and details.get("origin") == "composer_default"
    ]
    if defaulted_sections:
        provenance_id = section_origins[defaulted_sections[0]]["provenance_id"]
        provenance = score.setdefault("provenance", [])
        if not any(
            isinstance(item, dict) and item.get("provenance_id") == provenance_id
            for item in provenance
        ):
            profile_id = section_origins[defaulted_sections[0]]["profile_id"]
            profile_version = section_origins[defaulted_sections[0]]["profile_version"]
            provenance.append({
                "provenance_id": provenance_id,
                "epistemic_status": "authored",
                "source": str(NEUTRAL_RHYTHM_PERFORMANCE_PROFILE_PATH.relative_to(REPO_ROOT)),
                "description": (
                    f"Neutral Composer defaults profile {profile_id} version "
                    f"{profile_version}; applied only to omitted whole-work sections: "
                    + ", ".join(defaulted_sections)
                    + ". Empty objects add no events, annotations, timing, choreography, "
                    "or physical execution values."
                ),
            })
    _attach_portable_semantic_refs(score)
    schema_validator = build_score_validator(str(score.get("schema_version", SCHEMA_VERSION)))
    schema_errors = sorted(
        schema_validator.iter_errors(score),
        key=lambda error: str(list(error.absolute_path)),
    )
    if schema_errors:
        details = [f"{list(error.absolute_path)}: {error.message}" for error in schema_errors]
        raise ValueError("Composed score failed CWSR JSON Schema validation:\n- " + "\n- ".join(details))
    errors = validate_score(score, allow_proposed=allow_proposed, require_component_membership=True)
    if errors:
        raise ValueError("Composed score failed CWSR semantic validation:\n- " + "\n- ".join(errors))
    return score, coverage



def _apply_neutral_rhythm_performance_defaults(
    score: dict[str, Any], request: AuthoringRequest
) -> None:
    """Materialize neutral whole-work defaults only for omitted RHYTHM/PERFORMANCE.

    Typed neutral defaults are copied into the Layer-2 score. Relative stroke
    units and structural gaps are materialized after explicit stroke plans exist.
    Explicit request objects, including {}, take priority. Profile/origin metadata
    remains in WORK information attributes.
    """
    try:
        profile = json.loads(
            NEUTRAL_RHYTHM_PERFORMANCE_PROFILE_PATH.read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(
            "Unable to load the versioned neutral RHYTHM/PERFORMANCE profile"
        ) from exc

    profile_id = profile.get("profile_id")
    profile_version = profile.get("profile_version")
    defaults = profile.get("defaults")
    if (not isinstance(profile_id, str) or not profile_id
            or not isinstance(profile_version, str) or not profile_version
            or not isinstance(defaults, dict)):
        raise ValueError("Neutral RHYTHM/PERFORMANCE profile is malformed")

    work = score.setdefault("work", {})
    information = work.setdefault("information", {})
    attributes = information.setdefault("attributes", {})
    section_origins: dict[str, dict[str, str]] = {}
    defaulted_sections: list[str] = []

    for section in ("rhythm", "performance"):
        supplied = getattr(request, section)
        if supplied is None:
            value = defaults.get(section)
            if not isinstance(value, dict):
                raise ValueError(f"Neutral profile must define an object for {section}")
            score[section] = deepcopy(value)
            origin = "composer_default"
            defaulted_sections.append(section)
        else:
            if not isinstance(supplied, dict):
                raise ValueError(f"{section} must be an authored CWSR object")
            score[section] = deepcopy(supplied)
            origin = "explicit"
        section_origins[section] = {"origin": origin}
        if origin == "composer_default":
            safe_version = re.sub(r"[^a-zA-Z0-9]+", "-", profile_version).strip("-")
            section_origins[section].update({
                "profile_id": profile_id,
                "profile_version": profile_version,
                "provenance_id": f"prov-cwsr-neutral-rhythm-performance-{safe_version}",
            })

    attributes["rhythm_performance_authoring"] = section_origins
    request.request_normalization["rhythm"] = section_origins["rhythm"]["origin"]
    request.request_normalization["performance"] = section_origins["performance"]["origin"]



def _materialize_default_rhythm_events(score: dict[str, Any]) -> None:
    """Add relative stroke-unit and structural-gap events to the Layer-2 score.

    Stroke classification is conservative: only canonical WORK stroke-family
    concepts are treated as simple; compound units require explicit component IDs.
    """
    rhythm = score.setdefault("rhythm", {})
    if not isinstance(rhythm, dict):
        raise ValueError("Default RHYTHM section must be an object")
    events = rhythm.setdefault("events", [])
    if not isinstance(events, list):
        raise ValueError("RHYTHM events must be a list")
    taxonomies = load_all_domain_taxonomies()
    work_concepts = {
        item.get("id"): item
        for item in taxonomies.get("WORK", {}).get("concepts", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }

    pages = score.get("work", {}).get("pages", [])
    for page in pages:
        lines = page.get("lines", [])
        for line in lines:
            characters = line.get("characters", [])
            for character in characters:
                plan = character.get("stroke_plan", {})
                for stroke in plan.get("strokes", []) if isinstance(plan, dict) else []:
                    stroke_id = stroke.get("stroke_id")
                    concept_id = stroke.get("stroke_type_concept_id")
                    concept = work_concepts.get(concept_id, {})
                    name = concept.get("name", {})
                    english_name = name.get("en", "") if isinstance(name, dict) else ""
                    is_compound = (
                        isinstance(concept_id, str) and concept_id.endswith(".compound")
                    ) or "compound" in str(english_name).lower()
                    components = stroke.get("component_stroke_ids")
                    if is_compound:
                        if isinstance(components, list) and components:
                            count = len(components)
                            derivation = "explicit_compound_components"
                        else:
                            count = None
                            derivation = "unresolved"
                    elif concept.get("family") == "stroke_family":
                        count = 1
                        derivation = "simple_stroke"
                    else:
                        count = None
                        derivation = "unresolved"
                    event = {
                        "event_id": f"rhythm-stroke-units-{stroke_id}",
                        "event_type": "stroke_units",
                        "scope": "stroke",
                        "target_id": stroke_id,
                        "unit_count": count,
                        "derivation": derivation,
                    }
                    if isinstance(components, list) and components:
                        event["component_stroke_ids"] = list(components)
                    events.append(event)

    for page_index, page in enumerate(pages):
        lines = page.get("lines", [])
        for line in lines:
            characters = line.get("characters", [])
            for left, right in zip(characters, characters[1:]):
                events.append({
                    "event_id": f"rhythm-gap-character-{left['character_id']}-{right['character_id']}",
                    "event_type": "gap", "scope": "character_gap",
                    "gap_type": "character", "from_id": left["character_id"],
                    "to_id": right["character_id"], "unit_count": 1,
                    "derivation": "structural_gap",
                })
        for left, right in zip(lines, lines[1:]):
            events.append({
                "event_id": f"rhythm-gap-line-{left['line_id']}-{right['line_id']}",
                "event_type": "gap", "scope": "line_gap",
                "gap_type": "line", "from_id": left["line_id"],
                "to_id": right["line_id"], "unit_count": 2,
                "derivation": "structural_gap",
            })
    for left, right in zip(pages, pages[1:]):
        events.append({
            "event_id": f"rhythm-gap-page-{left['page_id']}-{right['page_id']}",
            "event_type": "gap", "scope": "page_gap",
            "gap_type": "page", "from_id": left["page_id"],
            "to_id": right["page_id"], "unit_count": 4,
            "derivation": "structural_gap",
        })
    for sequence_index, event in enumerate(events, start=1):
        event["sequence_index"] = sequence_index



def _apply_scenario_profile(score: dict[str, Any], request: AuthoringRequest) -> None:
    """Record an explicitly named mode; never invent RHYTHM/PERFORMANCE content.

    Work-specific annotations and events must come from the request or reviewed
    evidence. The composer owns generic parsing, hierarchy, retrieval and checks,
    not hidden artistic templates.
    """
    if request.scenario:
        score["work"].setdefault("information", {}).setdefault(
            "attributes", {}
        )["authoring_scenario"] = request.scenario


def parse_request_text(raw: str) -> AuthoringRequest:
    """Parse a short human brief followed by an optional ---TEXT--- separator.

    A plain text file is valid: its entire content is the work text. Optional
    prose before the separator may include concise labelled details such as
    Title:, Creator:, Language:, Script:, Style:, Exemplar:, or Mode:.
    No field other than the work text is required. Kaishu is the documented
    default script; scenario/mode, style, and performance intent are not guessed.
    """
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("Request text must contain work text")

    normalized = raw.replace("\r\n", "\n").replace("\r", "\n")
    marker = re.search(r"(?m)^\s*---TEXT---\s*$", normalized)
    if marker:
        preamble = normalized[:marker.start()].strip()
        work_text = normalized[marker.end():].strip("\n")
    else:
        preamble = ""
        work_text = normalized.strip("\n")
    if not work_text.strip():
        raise ValueError("Request text is missing the work text after ---TEXT---")

    values: dict[str, str] = {}
    prose_lines: list[str] = []
    sections: dict[str, list[str]] = {
        "authoring_intent": [], "composition_intent": [],
        "rhythm_intent": [], "performance_intent": [],
        "evidence_constraints": [],
    }
    section_labels = {
        "authoring intent": "authoring_intent",
        "composition": "composition_intent",
        "layout": "composition_intent",
        "rhythm": "rhythm_intent",
        "performance": "performance_intent",
        "evidence limits": "evidence_constraints",
        "evidence constraints": "evidence_constraints",
    }
    labels = {
        "title": "title", "creator": "creator", "language": "language",
        "script": "script_profile", "script_profile": "script_profile",
        "style": "style", "exemplar": "exemplar", "mode": "scenario",
        "score id": "score_id", "score_id": "score_id",
        "score version": "score_version", "score_version": "score_version",
    }
    active_section: str | None = None
    for line in preamble.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" in stripped:
            key, value = stripped.split(":", 1)
            normalized_key = key.strip().casefold()
            section = section_labels.get(normalized_key)
            if section:
                active_section = section
                if value.strip():
                    sections[section].append(value.strip())
                continue
            target = labels.get(normalized_key)
            if target:
                active_section = None
                if target in values:
                    raise ValueError(f"Duplicate request detail {key.strip()!r}")
                if value.strip():
                    values[target] = value.strip()
                continue
        if active_section:
            sections[active_section].append(stripped)
        else:
            prose_lines.append(stripped)

    script_aliases = {
        alias: profile
        for profile, aliases in SCRIPT_NAMES.items()
        for alias in aliases
    }
    explicit_script = values.get("script_profile")
    if explicit_script:
        normalized_script = explicit_script.casefold()
        script_profile = next(
            (profile for alias, profile in script_aliases.items()
             if normalized_script == alias.casefold()),
            None,
        )
        if script_profile is None:
            raise ValueError(
                f"Unrecognized Script value {explicit_script!r}; use Kaishu, Xingshu, Caoshu, Lishu, Zhuanshu, or other"
            )
        script_source = "explicit"
    else:
        matches = {
            profile for alias, profile in script_aliases.items()
            if re.search(re.escape(alias), preamble, flags=re.IGNORECASE)
        }
        if len(matches) > 1:
            raise ValueError(
                "The request mentions more than one script; specify one Script: value"
            )
        script_profile = next(iter(matches)) if matches else "kaishu"
        script_source = "inferred_from_brief" if matches else "default:kaishu"

    scenario = values.get("scenario")
    intent_parts = prose_lines + sections["authoring_intent"]
    intent = "\n".join(intent_parts).strip() or None
    request = AuthoringRequest(
        text=work_text,
        script_profile=script_profile,
        title=values.get("title"),
        creator=values.get("creator"),
        score_id=values.get("score_id"),
        score_version=values.get("score_version", "1.2.2-draft"),
        language=values.get("language"),
        style=values.get("style"),
        exemplar=values.get("exemplar"),
        scenario=scenario,
        authoring_intent=intent,
        evidence_constraints="\n".join(sections["evidence_constraints"]).strip() or None,
        composition_intent="\n".join(sections["composition_intent"]).strip() or None,
        rhythm_intent="\n".join(sections["rhythm_intent"]).strip() or None,
        performance_intent="\n".join(sections["performance_intent"]).strip() or None,
        request_normalization={
            "script_profile": script_source,
            "scenario": "explicit" if scenario else "omitted",
        },
    )
    _validate_request(request)
    return request


def load_text_request(path: Path) -> AuthoringRequest:
    """Read a UTF-8 human request file using the same parser as compose()."""
    return parse_request_text(Path(path).read_text(encoding="utf-8"))

def load_request(path: Path) -> AuthoringRequest:
    """Load the legacy structured JSON request format."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Request JSON must be an object")
    allowed = set(AuthoringRequest.__dataclass_fields__)
    unknown = set(data) - allowed
    if unknown:
        raise ValueError(f"Unknown request fields: {sorted(unknown)}")
    return AuthoringRequest(**data)


def compose(
    text: str,
    *,
    allow_proposed: bool = True,
    **kwargs: Any,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Public natural-language entry point; files and in-memory briefs use this API."""
    request = parse_request_text(text)
    return compose_score(request, allow_proposed=allow_proposed, **kwargs)

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compose a general CWSR v1.2.2 score from user text, script and optional style.")
    parser.add_argument("--request", type=Path, required=True, help="JSON or human-readable text authoring request")
    parser.add_argument("--output", type=Path, required=True, help="Output score JSON")
    parser.add_argument("--coverage-report", type=Path, help="Optional knowledge coverage JSON")
    parser.add_argument("--approved-only", action="store_true", help="Reject PROPOSED taxonomy concepts")
    parser.add_argument("--cns11643-online", action="store_true",
                        help="Query the official CNS11643 Unicode lookup online; otherwise use the local cache only")
    parser.add_argument("--web-search", action="store_true",
                        help="Execute targeted public-web discovery for local knowledge gaps (requires BRAVE_SEARCH_API_KEY)")
    parser.add_argument("--web-read-limit", type=int, default=5,
                        help="Maximum number of discovered source pages to inspect (default: 5)")
    parser.add_argument(
        "--no-agent-research", action="store_true",
        help="Disable the automatic Layer-1 NotationSystemAgent fallback for unresolved character knowledge",
    )
    args = parser.parse_args(argv)
    compose_kwargs = {
        "allow_proposed": not args.approved_only,
        "research_agent": research_agent,
        "use_web_research": use_agent_web,
        "research_read_limit": max(1, min(args.web_read_limit, 20)),
        "cns11643_online": args.cns11643_online,
    }
    if args.request.suffix.lower() == ".txt":
        score, coverage = compose(
            args.request.read_text(encoding="utf-8"), **compose_kwargs
        )
    else:
        score, coverage = compose_score(
            load_request(args.request), **compose_kwargs
        )
    if args.web_search:
        # Character-specific gaps are handled by NotationSystemAgent above;
        # the lower-level discovery bridge handles the remaining scope/domain gaps.
        remaining_requests = [
            item for item in coverage.get("web_discovery_requests", [])
            if not (
                not args.no_agent_research
                and item.get("scope") == "character"
                and item.get("domain") == "WORK"
            )
        ]
        coverage["web_discovery"] = execute_web_discovery(
            remaining_requests,
            read_limit=max(0, min(args.web_read_limit, 20)),
        )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(score, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    analysis_path = args.coverage_report or args.output.with_name(args.output.stem + ".analysis.json")
    analysis_path.parent.mkdir(parents=True, exist_ok=True)
    analysis_path.write_text(json.dumps(coverage, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}; analysis plan={analysis_path}; completed analysis tasks={coverage['analysis_plan']['completed_task_count']}/{coverage['analysis_plan']['task_count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
