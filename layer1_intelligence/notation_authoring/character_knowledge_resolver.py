"""Exact-glyph knowledge retrieval under the repository's MIT distribution gate.

Only records with an explicit MIT, CC0 or Public-Domain license are eligible for
automatic enrichment of MIT-distributed score instances. Unknown, copyleft,
ShareAlike, attribution-only or otherwise separate-license sources remain
bibliographic leads and are not embedded. No stroke order, geometry or execution
is inferred.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

from dataclasses import asdict
import hashlib
import json
from pathlib import Path
from typing import Any, Iterable

PRIMARY_FEATURES = {
    "dian": "点",
    "heng": "横",
    "shu": "竖",
    "pie": "撇",
    "na": "捺",
    "ti": "提",
    "zhe": "折",
}
FEATURE_FAMILY_CONCEPTS = {
    "dian": "cwsr.work.stroke.family.dot",
    "heng": "cwsr.work.stroke.family.horizontal",
    "shu": "cwsr.work.stroke.family.vertical",
    "pie": "cwsr.work.stroke.family.left_falling",
    "na": "cwsr.work.stroke.family.right_falling",
    "ti": "cwsr.work.stroke.family.rising",
    "zhe": "cwsr.work.stroke.family.turning",
}
SCRIPT_ALIASES = {
    "kaishu": {"kaishu", "楷书", "楷書"},
    "xingshu": {"xingshu", "行书", "行書"},
    "caoshu": {"caoshu", "草书", "草書"},
    "lishu": {"lishu", "隶书", "隸書"},
    "zhuanshu": {"zhuanshu", "篆书", "篆書"},
}
SOURCE_REGISTRY_FILE = Path("sources/calligraphy/source_registry/sources.json")
DECOMPOSITION_REGISTRY_FILE = Path("sources/calligraphy/source_registry/decomposition_datasets.json")


def _walk_dicts(value: Any) -> Iterable[dict[str, Any]]:
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _walk_dicts(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk_dicts(child)


def _read_json(path: Path) -> Any | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None


def _load_canonical_character_record(glyph: str, repo_root: Path) -> dict[str, Any]:
    """Resolve exact Unicode identity from the canonical Layer-2 character corpus.

    Corpus identity is checked before any Layer-1 character-specific enrichment.
    A missing/unreadable index is distinct from a valid index with no exact glyph;
    callers must not interpret an unavailable corpus as proof of character absence.
    """
    corpus_root = Path(repo_root) / "layer2_notation" / "character_corpus"
    index_path = corpus_root / "indexes" / "index.json"
    index = _read_json(index_path)
    if not isinstance(index, dict) or not isinstance(index.get("entries"), list):
        return {"status": "canonical_corpus_unavailable", "reason": "canonical_index_missing_or_invalid"}

    unicode_id = f"U+{ord(glyph):04X}"
    entry = next((
        item for item in index["entries"]
        if isinstance(item, dict) and item.get("unicode") == unicode_id
    ), None)
    if entry is None:
        return {"status": "not_found", "unicode": unicode_id}
    relative_file = entry.get("file")
    if not isinstance(relative_file, str) or not relative_file:
        return {"status": "canonical_corpus_unavailable", "reason": "invalid_index_file_reference", "unicode": unicode_id}
    shard_path = corpus_root / relative_file
    try:
        shard_path.resolve().relative_to(corpus_root.resolve())
    except ValueError:
        return {"status": "canonical_corpus_unavailable", "reason": "index_file_reference_escapes_corpus", "unicode": unicode_id}
    shard = _read_json(shard_path)
    if not isinstance(shard, dict) or not isinstance(shard.get("records"), list):
        return {"status": "canonical_corpus_unavailable", "reason": "character_shard_missing_or_invalid", "unicode": unicode_id}

    entity_id = f"cwsr.character.{unicode_id}"
    record = next((
        item for item in shard["records"]
        if isinstance(item, dict)
        and isinstance(item.get("entity_semantics"), dict)
        and item["entity_semantics"].get("entity_id") == entity_id
    ), None)
    if record is None:
        return {"status": "canonical_corpus_unavailable", "reason": "index_record_not_found_in_shard", "unicode": unicode_id}

    semantics = record["entity_semantics"]
    decompositions = [
        decomposition
        for form in record.get("forms", []) if isinstance(form, dict)
        for decomposition in form.get("decompositions", []) if isinstance(decomposition, dict)
    ]
    return {
        "status": "found",
        "unicode": unicode_id,
        "entity_id": entity_id,
        "entity_status": semantics.get("status"),
        "epistemic_status": record.get("epistemic_status"),
        "identity_definition": semantics.get("identity_definition"),
        "names": semantics.get("names", []),
        "identity_evidence": semantics.get("evidence", []),
        "decomposition_candidates": [
            {
                "decomposition_id": item.get("decomposition_id"),
                "status": item.get("status"),
                "method": item.get("method"),
                "source_refs": item.get("source_refs", []),
                "limitations": item.get("limitations", []),
                "tree": item.get("tree"),
            }
            for item in decompositions
        ],
        "record_source": str(shard_path.relative_to(repo_root)),
    }


def _load_canonical_notation_character_instance(
    glyph: str, script_profile: str, repo_root: Path
) -> dict[str, Any]:
    """Load the reusable Layer-2 cwsr.character instance for an exact glyph."""
    path = (
        Path(repo_root) / "layer2_notation" / "notation_instance" / "instances"
        / "characters" / f"u{ord(glyph):04x}.json"
    )
    record = _read_json(path)
    if record is None:
        return {"status": "not_found"}
    identity = record.get("identity")
    if (
        record.get("schema_id") != "cwsr.character"
        or not isinstance(identity, dict)
        or identity.get("glyph") != glyph
    ):
        return {"status": "canonical_character_instance_unavailable", "reason": "invalid_or_mismatched_character_record"}
    profiles = record.get("script_profiles", [])
    if not isinstance(profiles, list) or script_profile not in profiles:
        return {"status": "not_found", "reason": "script_profile_not_available"}

    forms = [
        form for form in record.get("forms", [])
        if isinstance(form, dict)
        and form.get("glyph") == glyph
        and form.get("script_profile") == script_profile
    ]
    source_refs = record.get("source_refs", [])
    form_source_refs = [
        source for form in forms for source in form.get("source_refs", [])
        if isinstance(source, dict)
    ]
    decompositions = [
        decomposition
        for form in forms
        for decomposition in form.get("decompositions", [])
        if isinstance(decomposition, dict)
    ]
    return {
        "status": "found",
        "record_id": record.get("record_id"),
        "schema_version": record.get("schema_version"),
        "glyph": glyph,
        "script_profile": script_profile,
        "epistemic_status": record.get("epistemic_status"),
        "source_refs": source_refs,
        "form_count": len(forms),
        "decomposition_candidates": [
            {
                "decomposition_id": item.get("decomposition_id"),
                "status": item.get("status"),
                "analysis_model": item.get("analysis_model"),
                "method": item.get("method"),
                "source_refs": item.get("source_refs", []),
                "limitations": item.get("limitations", []),
                "source_components": (
                    item.get("tree", {}).get("metadata", {}).get("source_components", [])
                    if isinstance(item.get("tree"), dict) else []
                ),
            }
            for item in decompositions
        ],
        "form_source_refs": form_source_refs,
        "record_source": str(path.relative_to(repo_root)),
    }


def _script_matches(value: Any, requested: str) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    aliases = SCRIPT_ALIASES.get(requested, {requested})
    return value.casefold() in {item.casefold() for item in aliases}


def _source_metadata(knowledge_root: Path, source_id: str) -> dict[str, Any]:
    for registry_path in (SOURCE_REGISTRY_FILE, DECOMPOSITION_REGISTRY_FILE):
        data = _read_json(knowledge_root / registry_path) or {}
        for source in data.get("sources", []):
            if source.get("id") == source_id:
                return source
    return {"id": source_id, "title": source_id, "limitations": "Source metadata not found in the local registry."}


def _license_cleared_for_mit_distribution(record: dict[str, Any], source_meta: dict[str, Any]) -> bool:
    """Allow only explicit MIT, CC0 or Public-Domain data in MIT score instances."""
    declared = record.get("license") or source_meta.get("license") or ""
    if isinstance(declared, dict):
        declared = json.dumps(declared, ensure_ascii=False, sort_keys=True)
    text = str(declared).casefold()
    if "public domain" in text or "cc0" in text or "cc-zero" in text:
        return True
    if "mit" not in text:
        return False
    # Do not treat a code-only dual license, mixed dataset, or unresolved file-level
    # terms as an MIT data license.
    disqualifiers = ("gpl", "lgpl", "agpl", "cc by", "cc-by", "sharealike", "apl",
                     "unknown", "not asserted", "inspect and preserve", "select and preserve",
                     "separate terms", "data license")
    return not any(term in text for term in disqualifiers)


def _load_exact_glyph_records(
    glyph: str, script_profile: str, knowledge_root: Path
) -> list[tuple[Path, dict[str, Any]]]:
    """Return exact glyph-key matches; prose/string containment is not a record match."""
    records: list[tuple[Path, dict[str, Any]]] = []
    source_root = knowledge_root / "sources" / "calligraphy"
    search_roots = [source_root, knowledge_root / "records", knowledge_root / "foundations"]
    seen: set[tuple[str, str]] = set()
    for root in search_roots:
        if not root.exists():
            continue
        for path in sorted(root.rglob("*.json")):
            # Exact component/stroke mapping records are consumed by the dedicated
            # reviewed-evidence composer path, not as resolver sequence records.
            if path.name == "kaishu_component_stroke_evidence_v1.json":
                continue
            data = _read_json(path)
            if data is None or path.name.endswith(".schema.json"):
                continue
            for record in _walk_dicts(data):
                record_glyph = record.get("glyph") or record.get("character") or record.get("字")
                if record_glyph != glyph or not _script_matches(
                    record.get("script_profile") or record.get("script"), script_profile
                ):
                    continue
                source_id = str(record.get("source_id") or "")
                source_meta = _source_metadata(knowledge_root, source_id) if source_id else {}
                if not _license_cleared_for_mit_distribution(record, source_meta):
                    continue
                key = (str(path.resolve()), json.dumps(record, ensure_ascii=False, sort_keys=True))
                if key not in seen:
                    seen.add(key)
                    records.append((path, record))
    return records


def _load_taxonomy_context(script_profile: str, repo_root: Path) -> dict[str, Any]:
    from layer2_notation.notation_system.validation.taxonomy_loader import (
        load_all_domain_taxonomies, load_taxonomy_manifest,
    )

    manifest = load_taxonomy_manifest()
    domains = load_all_domain_taxonomies()
    work_index = {
        item.get("id"): item
        for item in domains["WORK"].get("concepts", [])
        if isinstance(item, dict)
    }
    family_checks = {}
    for feature, concept_id in FEATURE_FAMILY_CONCEPTS.items():
        concept = work_index.get(concept_id)
        family_checks[feature] = {
            "concept_id": concept_id,
            "exists": concept is not None,
            "stroke_scope": bool(concept and "stroke" in concept.get("scope", [])),
            "status": concept.get("status") if concept else "missing",
            "used_as_exact_stroke_type": False,
        }

    script_registry = {}
    if script_profile == "kaishu":
        registry_path = (
            repo_root / "layer2_notation" / "notation_system" / "taxonomy"
            / "stroke" / "work" / "stroke_types" / "kaishu.json"
        )
        registry = _read_json(registry_path) or {}
        concepts = registry.get("concepts", [])
        from layer2_notation.notation_system.validation.kaishu_taxonomy import (
            validate_stroke_registry,
        )
        script_registry = {
            "path": str(registry_path.relative_to(repo_root)),
            "script": registry.get("script"),
            "status": registry.get("status"),
            "stroke_type_count": len(concepts),
            "feature_names_present": sorted({
                item.get("name", {}).get("zh")
                for item in concepts
                if isinstance(item, dict)
                and isinstance(item.get("name"), dict)
                and item.get("name", {}).get("zh")
            }),
            "validation_errors": validate_stroke_registry(registry),
        }
    return {
        "taxonomy_manifest_version": manifest.get("taxonomy_manifest_version"),
        "work_stroke_family_checks": family_checks,
        "script_stroke_registry": script_registry,
        "policy": (
            "CWSR family concepts are checked for existence and stroke scope. "
            "PROPOSED concepts are reported but not emitted as canonical stroke types. "
            "A five-feature standard sequence is not promoted to detailed script-specific stroke subtypes."
        ),
    }


def _load_component_registry(script_profile: str, repo_root: Path) -> dict[str, Any]:
    """Load a script-specific candidate vocabulary, never a glyph decomposition."""
    registry_files = {
        "kaishu": "character/work/script_catalogues/kaishu/kaishu_component_registry_v1.1.json",
        "xingshu": "character/work/script_catalogues/xingshu/xingshu_component_registry_v1.0.json",
        "lishu": "character/work/script_catalogues/lishu/lishu_component_registry_v1.0.json",
        "caoshu": "character/work/script_catalogues/caoshu/caoshu_component_registry_v1.0.json",
        "zhuanshu": "character/work/script_catalogues/zhuanshu/zhuanshu_component_registry_v1.0.json",
    }
    filename = registry_files.get(script_profile)
    if not filename:
        return {"status": "not_available_for_script", "components": []}
    path = repo_root / "layer2_notation" / "notation_system" / "taxonomy" / filename
    data = _read_json(path) or {}
    components = data.get("components", [])
    validation_errors = None
    if script_profile == "kaishu":
        from layer2_notation.notation_system.validation.kaishu_taxonomy import validate_component_registry
        validation_errors = validate_component_registry(data)
    return {
        "status": data.get("status", "unavailable"),
        "validation_errors": validation_errors,
        "component_count": len(components),
        "component_names": sorted({
            str(item.get("name") or item.get("label") or item.get("glyph"))
            for item in components
            if isinstance(item, dict) and (item.get("name") or item.get("label") or item.get("glyph"))
        }),
        "contains_character_specific_decomposition": False,
        "decomposition_policy": "candidate_registry_only_exact_glyph_evidence_required",
        "path": str(path.relative_to(repo_root)),
    }


def _analyze_component_order_record(
    record: dict[str, Any], *, script_profile: str
) -> dict[str, Any]:
    """Analyze an exact-glyph decomposition with the evidence-aware rule resolver.

    The reusable component registry is never treated as a character decomposition.
    A decomposition record must carry its own components and ordering evidence.
    Results remain candidates until uniquely ordered, audited and accepted.
    """
    structure = record.get("components") or record.get("component_structure")
    if isinstance(structure, dict):
        components = structure.get("components")
    else:
        components = structure
    evidence = record.get("component_order_evidence")
    character_form = record.get("character_form")
    jurisdiction = record.get("jurisdiction")
    if not isinstance(components, list) or not components:
        return {
            "status": "no_character_specific_decomposition",
            "reason": "The exact-glyph record does not contain a component list.",
        }
    if not isinstance(evidence, list) or not evidence:
        return {
            "status": "decomposition_without_ordering_evidence",
            "reason": "Component membership alone does not establish component stroke order.",
        }
    if not isinstance(character_form, str) or not character_form.strip():
        return {
            "status": "missing_character_form",
            "reason": "Character-form scope is required before applying component-order rules.",
        }
    try:
        from layer1_intelligence.notation_authoring.compositional_resolver import (
            build_precedence_graph, is_usable_by_composer,
        )
        result = build_precedence_graph(
            components, evidence, script_profile=script_profile,
            character_form=character_form, jurisdiction=jurisdiction,
        )
        return {
            "status": (
                "accepted_unique_component_order"
                if is_usable_by_composer(result)
                else "component_order_requires_review_or_is_ambiguous"
            ),
            "resolution": result,
        }
    except (TypeError, ValueError, KeyError) as exc:
        return {"status": "invalid_component_order_record", "reason": str(exc)}


def _validate_sequence(record: dict[str, Any], taxonomy: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    count = record.get("stroke_count")
    codes = record.get("sequence_codes")
    features = record.get("primary_feature_sequence")
    names = record.get("primary_feature_names_zh")
    if not isinstance(count, int) or count < 1:
        errors.append("stroke_count must be a positive integer")
    if not isinstance(codes, list) or not isinstance(features, list):
        errors.append("sequence_codes and primary_feature_sequence must be arrays")
        return errors
    if count != len(codes) or count != len(features):
        errors.append("stroke_count must equal the lengths of sequence_codes and primary_feature_sequence")
    if names is not None and (not isinstance(names, list) or len(names) != len(features)):
        errors.append("primary_feature_names_zh must align with the primary feature sequence")
    code_to_feature = {1: "heng", 2: "shu", 3: "pie", 4: "dian", 5: "zhe"}
    for index, feature in enumerate(features):
        if isinstance(codes, list) and index < len(codes):
            if code_to_feature.get(codes[index]) != feature:
                errors.append(
                    f"sequence code/feature mismatch at index {index + 1}: "
                    f"{codes[index]!r} != {feature!r}"
                )
        if isinstance(names, list) and index < len(names):
            if names[index] != PRIMARY_FEATURES.get(feature):
                errors.append(
                    f"Chinese primary-feature name mismatch at index {index + 1}: "
                    f"{names[index]!r} != {PRIMARY_FEATURES.get(feature)!r}"
                )
        if feature not in PRIMARY_FEATURES:
            errors.append(f"unsupported primary feature at index {index + 1}: {feature!r}")
            continue
        check = taxonomy["work_stroke_family_checks"].get(feature, {})
        if not check.get("exists") or not check.get("stroke_scope"):
            errors.append(f"primary feature {feature!r} has no matching CWSR WORK stroke-family concept")
    if record.get("sequence_status") != "primary_feature_transcribed":
        errors.append(
            "sequence_status must be primary_feature_transcribed before a sequence can be promoted"
        )
    if record.get("full_stroke_subtype_status") not in {
        "pending_subtype_mapping", "complete"
    }:
        errors.append("full_stroke_subtype_status must be pending_subtype_mapping or complete")
    if not record.get("source_id") or not record.get("source_locator"):
        errors.append("character sequence record must identify source_id and source_locator")
    return errors


def _load_hanzi_writer_segmentation_record(glyph: str, knowledge_root: Path) -> tuple[Path, dict[str, Any]] | None:
    """Load exact-glyph source evidence; callers may use count/order, never its geometry."""
    path = knowledge_root / "sources" / "calligraphy" / "foundations" / "hanzi_writer_stroke_geometry_fallback.json"
    data = _read_json(path)
    if not isinstance(data, dict):
        return None
    for record in data.get("records", []):
        if (
            isinstance(record, dict)
            and record.get("glyph") == glyph
            and record.get("script_profile") == "kaishu"
            and isinstance(record.get("stroke_paths"), list)
            and record.get("stroke_paths")
            and isinstance(record.get("medians"), list)
            and len(record["medians"]) == len(record["stroke_paths"])
        ):
            return path, record
    return None


def _apply_source_stroke_segmentation(
    score: dict[str, Any],
    glyph: str,
    character_id: str,
    record: dict[str, Any],
    *,
    source_id: str,
    provenance_id: str,
    source_meta: dict[str, Any],
) -> None:
    """Attach source-supported stroke identity/order without copying geometry."""
    count = record.get("stroke_count")
    if not isinstance(count, int) or count < 1:
        raise ValueError(f"Invalid source stroke count for {glyph!r}")
    source_strokes = [
        {
            "stroke_id": f"{character_id}-stroke-{index}",
            "stroke_index": index,
            "stroke_type_concept_id": "cwsr.work.stroke.path_geometry",
            "rhythm": {},
            "performance": {},
            "information": {
                "epistemic_status": "sourced",
                "notes": (
                    "Source establishes this visible stroke unit and its order only. "
                    "The path geometry is intentionally not copied into Layer 2; this "
                    "record does not classify the Chinese stroke name/subtype or brush execution."
                ),
                "attributes": {
                    "source_stroke_index": index,
                    "classification_status": "not_supplied_by_source",
                },
                "source_refs": [source_id],
                "provenance_refs": [provenance_id],
            },
            "source_refs": [source_id],
        }
        for index in range(1, count + 1)
    ]
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                if character.get("character_id") != character_id:
                    continue
                if character.get("glyph") != glyph:
                    raise ValueError("Character ID/glyph mismatch while applying source segmentation")
                if character.get("stroke_plan"):
                    return
                information = character.setdefault("information", {})
                information["epistemic_status"] = "sourced"
                addition = (
                    "The source supports stroke-unit segmentation and source order only. "
                    "Its vector paths, coordinates and medians remain in the Layer-1 evidence "
                    "corpus and are not part of this Layer-2 score. Chinese stroke-name/subtype "
                    "classification and calligrapher-specific brush execution remain unresolved."
                )
                information["notes"] = (information.get("notes", "") + " " + addition).strip()
                attributes = information.setdefault("attributes", {})
                attributes["source_stroke_segmentation"] = {
                    "status": "source_supported_segmentation_only",
                    "stroke_count": count,
                    "sequence_basis": "ordered_source_stroke_array",
                    "source_id": source_id,
                    "source_locator": record.get("upstream_path"),
                    "source_record_url": record.get("upstream_record_url"),
                    "source_blob_sha": record.get("upstream_blob_sha"),
                    "character_form": record.get("character_form"),
                    "source_title": source_meta.get("title"),
                    "source_license": source_meta.get("license"),
                }
                character["stroke_plan"] = {
                    "plan_status": "complete",
                    "authoring": {"origin": "source_derived"},
                    "source_refs": [source_id],
                    "strokes": source_strokes,
                }
                information.setdefault("source_refs", [])
                if source_id not in information["source_refs"]:
                    information["source_refs"].append(source_id)
                information.setdefault("provenance_refs", [])
                if provenance_id not in information["provenance_refs"]:
                    information["provenance_refs"].append(provenance_id)
                return

def resolve_character_knowledge(
    score: dict[str, Any],
    request: Any,
    *,
    knowledge_root: Path,
    repo_root: Path,
) -> dict[str, Any]:
    """Enrich character nodes only with exact, internally consistent source records."""
    taxonomy = _load_taxonomy_context(request.script_profile, repo_root)
    component_registry = _load_component_registry(request.script_profile, repo_root)
    occurrences: list[dict[str, Any]] = []
    punctuation = set("，。！？；：、,.!?;:")
    unique_glyphs = list(dict.fromkeys(
        character.get("glyph", "")
        for page in score.get("work", {}).get("pages", [])
        for line in page.get("lines", [])
        for character in line.get("characters", [])
        if character.get("glyph")
        and not str(character.get("glyph")).isspace()
        and character.get("glyph") not in punctuation
    ))
    added_provenance: set[str] = set()

    canonical_corpus_status = "available"
    for glyph in unique_glyphs:
        # Canonical Layer-2 character identity is always resolved first. Layer-1
        # stroke-sequence claims remain a separate, source-scoped enrichment track;
        # they cannot replace or redefine the canonical character entity.
        canonical = _load_canonical_character_record(glyph, repo_root)
        canonical_instance = _load_canonical_notation_character_instance(
            glyph, request.script_profile, repo_root
        )
        if canonical.get("status") == "canonical_corpus_unavailable":
            canonical_corpus_status = "unavailable"
        matches = _load_exact_glyph_records(glyph, request.script_profile, knowledge_root)
        sequence_matches = [
            (path, record) for path, record in matches
            if isinstance(record.get("primary_feature_sequence"), list)
            or isinstance(record.get("sequence_codes"), list)
        ]
        structure_matches = [
            (path, record) for path, record in matches
            if any(key in record for key in ("components", "component_structure", "structure"))
        ]
        glyph_row: dict[str, Any] = {
            "glyph": glyph,
            "script_profile": request.script_profile,
            "canonical_layer2_character": canonical,
            "canonical_identity_status": canonical.get("status"),
            "canonical_notation_character_instance": canonical_instance,
            "canonical_notation_character_instance_status": canonical_instance.get("status"),
            "exact_record_match_count": len(matches),
            "sequence_record_count": len(sequence_matches),
            "component_record_count": len(structure_matches),
            "stroke_plan_added": False,
            "knowledge_status": "not_found",
            "taxonomy_validation": taxonomy,
            "component_registry": component_registry,
            "gaps": [],
            "source_records": [],
        }

        if canonical.get("status") == "found":
            identity_source_refs = list(dict.fromkeys(
                str(item.get("source_ref"))
                for item in canonical.get("identity_evidence", [])
                if isinstance(item, dict) and item.get("source_ref")
            ))
            canonical_summary = {
                "entity_id": canonical.get("entity_id"),
                "unicode": canonical.get("unicode"),
                "entity_status": canonical.get("entity_status"),
                "epistemic_status": canonical.get("epistemic_status"),
                "record_source": canonical.get("record_source"),
                "identity_source_refs": identity_source_refs,
                "decomposition_candidates": [
                    {
                        "decomposition_id": item.get("decomposition_id"),
                        "status": item.get("status"),
                        "source_refs": item.get("source_refs", []),
                        "limitations": item.get("limitations", []),
                    }
                    for item in canonical.get("decomposition_candidates", [])
                ],
            }
            for page in score.get("work", {}).get("pages", []):
                for line in page.get("lines", []):
                    for character in line.get("characters", []):
                        if character.get("glyph") != glyph:
                            continue
                        attributes = character.setdefault("information", {}).setdefault(
                            "attributes", {}
                        )
                        # Store an identity/evidence pointer, not a copied IDS tree.
                        attributes["canonical_layer2_character"] = canonical_summary
                        if canonical_instance.get("status") == "found":
                            attributes["canonical_layer2_character_instance"] = {
                                "record_id": canonical_instance.get("record_id"),
                                "schema_version": canonical_instance.get("schema_version"),
                                "glyph": canonical_instance.get("glyph"),
                                "script_profile": canonical_instance.get("script_profile"),
                                "epistemic_status": canonical_instance.get("epistemic_status"),
                                "record_source": canonical_instance.get("record_source"),
                                "source_refs": canonical_instance.get("source_refs", []),
                                "form_source_refs": canonical_instance.get("form_source_refs", []),
                                "decomposition_candidates": [
                                    {
                                        "decomposition_id": item.get("decomposition_id"),
                                        "status": item.get("status"),
                                        "source_refs": item.get("source_refs", []),
                                        "limitations": item.get("limitations", []),
                                        "source_components": item.get("source_components", []),
                                    }
                                    for item in canonical_instance.get("decomposition_candidates", [])
                                ],
                            }

        valid_sequences = []
        invalid_sequence_records = []
        for path, record in sequence_matches:
            errors = _validate_sequence(record, taxonomy)
            source_id = str(record.get("source_id") or "")
            source_meta = _source_metadata(knowledge_root, source_id) if source_id else {}
            glyph_row["source_records"].append({
                "path": str(path.relative_to(repo_root)) if path.is_relative_to(repo_root) else str(path),
                "source_id": source_id,
                "source_title": source_meta.get("title"),
                "source_url": source_meta.get("url"),
                "source_publisher": source_meta.get("publisher"),
                "source_standard": source_meta.get("standard"),
                "source_limitations": source_meta.get("limitations"),
                "source_locator": record.get("source_locator"),
                "character_form": record.get("character_form"),
                "jurisdiction": record.get("jurisdiction"),
                "sequence_status": record.get("sequence_status"),
                "full_stroke_subtype_status": record.get("full_stroke_subtype_status"),
                "confidence": record.get("confidence"),
                "validation_errors": errors,
            })
            if errors:
                invalid_sequence_records.append((path, record, errors))
            else:
                valid_sequences.append((path, record))

        # Never choose silently between two differing source sequences.
        distinct_sequences = {
            tuple(item[1].get("primary_feature_sequence", []))
            for item in valid_sequences
        }
        selected = valid_sequences[0] if len(valid_sequences) == 1 or len(distinct_sequences) == 1 else None
        if len(distinct_sequences) > 1:
            glyph_row["knowledge_status"] = "conflicting_sequences"
            glyph_row["gaps"].append("Multiple exact-glyph records contain conflicting primary-feature sequences.")
        elif selected:
            path, record = selected
            source_id = str(record["source_id"])
            source_meta = _source_metadata(knowledge_root, source_id)
            provenance_id = f"prov-knowledge-{source_id.replace(chr(95), chr(45))}"
            if provenance_id not in added_provenance:
                score.setdefault("provenance", []).append({
                    "provenance_id": provenance_id,
                    "epistemic_status": "sourced",
                    "source": source_meta.get("title") or source_id,
                    "description": (
                        f"Character-specific primary stroke-feature sequence transcribed from "
                        f"{source_meta.get('standard') or source_id}. This record does not provide "
                        "complete subordinate stroke subtypes or historical brush execution."
                    ),
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                })
                added_provenance.add(provenance_id)

            added_for_glyph = False
            for page in score.get("work", {}).get("pages", []):
                for line in page.get("lines", []):
                    for character in line.get("characters", []):
                        if character.get("glyph") != glyph:
                            continue
                        # Preserve any existing author-supplied stroke plan.
                        if character.get("stroke_plan"):
                            glyph_row["gaps"].append(
                                f"{character.get('character_id')}: existing stroke_plan retained; automatic enrichment skipped."
                            )
                            continue
                        strokes = []
                        names = record.get("primary_feature_names_zh") or [
                            PRIMARY_FEATURES[feature] for feature in record["primary_feature_sequence"]
                        ]
                        for index, (code, feature, name) in enumerate(zip(
                            record["sequence_codes"], record["primary_feature_sequence"], names
                        ), start=1):
                            strokes.append({
                                "stroke_id": f"{character['character_id']}-stroke-{index}",
                                "stroke_index": index,
                                "stroke_type_concept_id": FEATURE_FAMILY_CONCEPTS[feature],
                                "rhythm": {},
                                "performance": {},
                                "information": {
                                    "epistemic_status": "sourced",
                                    "notes": (
                                        "Source provides a primary stroke-feature category only; "
                                        "detailed Kaishu stroke subtype remains unresolved."
                                    ),
                                    "attributes": {
                                        "primary_feature_code": code,
                                        "primary_feature": feature,
                                        "primary_feature_name_zh": name,
                                        "sequence_status": record.get("sequence_status"),
                                        "full_stroke_subtype_status": record.get("full_stroke_subtype_status"),
                                        "source_locator": record.get("source_locator"),
                                        "unicode_codepoint": record.get("unicode_codepoint"),
                                        "jurisdiction": record.get("jurisdiction"),
                                        "character_form": record.get("character_form"),
                                        "confidence": record.get("confidence"),
                                    },
                                    "source_refs": [source_id],
                                    "provenance_refs": [provenance_id],
                                },
                                "source_refs": [source_id],
                            })
                        character["stroke_plan"] = {
                            "plan_status": "complete",
                            "detail_level": "full_stroke_type" if record.get("full_stroke_subtype_status") == "complete" else "primary_feature",
                            "authoring": {"origin": "source_derived"},
                            "source_refs": [source_id],
                            "strokes": strokes,
                        }
                        added_for_glyph = True
            glyph_row["stroke_plan_added"] = added_for_glyph
            glyph_row["knowledge_status"] = (
                "determinate_primary_feature_sequence"
                if record.get("full_stroke_subtype_status") != "complete"
                else "complete_source_sequence"
            )
            if record.get("full_stroke_subtype_status") != "complete":
                glyph_row["gaps"].append("Full script-specific stroke subtype mapping remains unresolved.")
        elif not sequence_matches:
            geometry_match = (
                _load_hanzi_writer_segmentation_record(glyph, knowledge_root)
                if request.script_profile == "kaishu" else None
            )
            if geometry_match:
                geometry_path, geometry_record = geometry_match
                source_id = "hanzi_writer_data_make_me_a_hanzi_arphic"
                provenance_id = "prov-knowledge-hanzi-writer-data-arphic"
                source_meta = _source_metadata(knowledge_root, source_id)
                if not any(
                    item.get("provenance_id") == provenance_id
                    for item in score.setdefault("provenance", [])
                    if isinstance(item, dict)
                ):
                    score["provenance"].append({
                        "provenance_id": provenance_id,
                        "epistemic_status": "sourced",
                        "source": source_meta.get("title") or source_id,
                        "description": (
                            "Source-reported stroke segmentation and order from Hanzi Writer Data 2.0.1, "
                            "derived from Make Me a Hanzi and Arphic font data. Original vector "
                            "paths and medians remain only in the Layer-1 evidence corpus and "
                            "are not copied into this Layer-2 score. The source does not provide "
                            "pedagogical stroke-name labels or calligrapher-specific brush execution."
                        ),
                        "sha256": hashlib.sha256(geometry_path.read_bytes()).hexdigest(),
                    })
                added_for_glyph = False
                for page in score.get("work", {}).get("pages", []):
                    for line in page.get("lines", []):
                        for character in line.get("characters", []):
                            if character.get("glyph") != glyph or character.get("stroke_plan"):
                                continue
                            _apply_source_stroke_segmentation(
                                score, glyph, character["character_id"], geometry_record,
                                source_id=source_id, provenance_id=provenance_id,
                                source_meta=source_meta,
                            )
                            added_for_glyph = True
                glyph_row["stroke_plan_added"] = added_for_glyph
                glyph_row["knowledge_status"] = "source_ordered_segmentation_only"
                glyph_row["source_records"].append({
                    "path": str(geometry_path.relative_to(repo_root)) if geometry_path.is_relative_to(repo_root) else str(geometry_path),
                    "source_id": source_id,
                    "source_title": source_meta.get("title"),
                    "source_url": source_meta.get("url"),
                    "source_locator": geometry_record.get("upstream_path"),
                    "source_record_url": geometry_record.get("upstream_record_url"),
                    "source_blob_sha": geometry_record.get("upstream_blob_sha"),
                    "character_form": geometry_record.get("character_form"),
                    "stroke_count": geometry_record.get("stroke_count"),
                    "license": source_meta.get("license"),
                    "sequence_basis": "ordered_source_stroke_array_without_geometry_copy",
                })
                glyph_row["gaps"].append(
                    "Source stroke segmentation/order is recorded without geometry or stroke-type classification; Chinese stroke-name/subtype labels and calligrapher-specific brush execution remain unresolved."
                )
            else:
                glyph_row["knowledge_status"] = "no_exact_character_sequence"
                glyph_row["gaps"].append("No exact-glyph character-specific stroke sequence record was found.")
        elif invalid_sequence_records:
            glyph_row["knowledge_status"] = "invalid_or_unmapped_sequence"
            glyph_row["gaps"].append("Exact-glyph sequence records failed structural or taxonomy validation.")

        if not structure_matches:
            glyph_row["component_structure_status"] = "no_character_specific_decomposition"
            glyph_row["gaps"].append(
                "No exact-glyph component decomposition record was found; the reusable component registry cannot establish character membership."
            )
        else:
            glyph_row["component_structure_status"] = "candidate_record_requires_review"
            glyph_row["component_order_analyses"] = [
                {
                    "record_path": str(path.relative_to(repo_root)) if path.is_relative_to(repo_root) else str(path),
                    **_analyze_component_order_record(record, script_profile=request.script_profile),
                }
                for path, record in structure_matches
            ]
            if not any(
                item.get("status") == "accepted_unique_component_order"
                for item in glyph_row["component_order_analyses"]
            ):
                glyph_row["gaps"].append(
                    "Character decomposition was found, but no unique audited and accepted component-derived stroke order is available."
                )

        occurrences.append(glyph_row)

    return {
        "resolver": "canonical_layer2_character_corpus_first_with_layer1_source_enrichment",
        "canonical_corpus_status": canonical_corpus_status,
        "canonical_corpus_path": "layer2_notation/character_corpus",
        "script_profile": request.script_profile,
        "unique_glyph_count": len(unique_glyphs),
        "stroke_plans_added": sum(1 for item in occurrences if item["stroke_plan_added"]),
        "occurrences": occurrences,
        "evidence_policy": (
            "Only exact structured glyph records are considered character-specific knowledge. "
            "A primary-feature sequence can create a typed stroke plan. When only a source segmentation "
            "is available, only stable stroke identities and order are retained; no source geometry, "
            "stroke type, component decomposition, pressure, speed, brush angle or trajectory is emitted. "
            "Conflicts and missing knowledge remain explicit."
        ),
    }


def run_notation_agent_for_character_gaps(
    character_knowledge: dict[str, Any],
    *,
    repository_root: Path,
    use_web: bool = False,
    read_limit: int = 5,
    agent: Any = None,
) -> dict[str, Any]:
    """Use the implemented Layer-1 NotationSystemAgent for unresolved character gaps.

    The default agent retrieves and records source evidence but has no default
    reasoning backend. Therefore results remain review-required and are never
    merged into the score automatically.
    """
    gaps = []
    for item in character_knowledge.get("occurrences", []):
        if item.get("gaps"):
            gaps.append({
                "glyph": item.get("glyph"),
                "script_profile": item.get("script_profile"),
                "gaps": list(item["gaps"]),
            })
    if not gaps:
        return {
            "status": "not_needed", "gap_count": 0, "sources": [], "claims": [],
            "unresolved_characters": [], "human_review_required": False,
        }

    instruction_lines = [
        "Research the following character-specific CWSR knowledge gaps. "
        "Prioritize official character-form and script-specific sources. "
        "Separate primary stroke features from full stroke subtypes and distinguish "
        "character component decomposition from a reusable component catalogue. "
        "Return only source-supported claims with exact source locators; do not infer "
        "stroke order, components, brush execution or historical performance from general rules."
    ]
    for item in gaps:
        instruction_lines.append(
            f"Character {item['glyph']} ({item['script_profile']}): " + "; ".join(item["gaps"])
        )
    instruction = "\n".join(instruction_lines)

    try:
        if agent is None:
            from layer1_intelligence.notation_system_develop.notation_system_agent import (
                AgentRequest, NotationSystemAgent,
            )
            agent = NotationSystemAgent()
        from layer1_intelligence.notation_system_develop.notation_system_agent import AgentRequest
        request = AgentRequest(
            instruction=instruction,
            task="research",
            use_web=use_web,
            repository_root=str(repository_root),
            catalog_path=str(repository_root / "layer1_intelligence" / "knowledge" / "catalogs" / "script_reference_catalog.json"),
            read_limit=max(1, min(int(read_limit), 20)),
            evidence_store=str(repository_root / "layer1_intelligence" / "notation_system_develop" / "research_data" / "evidence.jsonl"),
            claim_review_queue=str(repository_root / "layer1_intelligence" / "notation_system_develop" / "research_data" / "claim_review.jsonl"),
            trusted_source_registry=str(repository_root / "layer1_intelligence" / "notation_system_develop" / "research_data" / "trusted_sources.jsonl"),
        )
        result = agent.run(request)
        payload = asdict(result)
        payload["knowledge_gap_count"] = len(gaps)
        payload["unresolved_characters"] = gaps
        payload["human_review_required"] = True
        payload["human_action"] = (
            "Review the retrieved source text and claims for each listed character. "
            "If retrieval failed or evidence is insufficient/conflicting, manually correct "
            "the character knowledge or leave the score unresolved; do not guess."
        )
        payload["promotion_policy"] = (
            "Agent discoveries and extracted claims remain review-required. "
            "No agent output is automatically promoted into the CWSR score or verified corpus."
        )
        return payload
    except Exception as exc:
        return {
            "status": "agent_unavailable",
            "knowledge_gap_count": len(gaps),
            "unresolved_characters": gaps,
            "human_review_required": True,
            "human_action": (
                "Automatic research failed. Review the error and manually supply or correct "
                "the missing character evidence; unresolved fields remain unknown."
            ),
            "error": str(exc),
            "sources": [],
            "claims": [],
            "promotion_policy": "No evidence was promoted; unresolved character fields remain unknown.",
        }
