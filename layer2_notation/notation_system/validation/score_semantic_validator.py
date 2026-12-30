"""Semantic validation for CWSR v1.2.1 and v1.2.2 scores.

The manifest-loaded modular taxonomy is authoritative. This module does not
create aliases, repair IDs, or infer missing concepts.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

try:
    from .taxonomy_loader import build_portable_concept_reference, load_all_domain_taxonomies, load_taxonomy_manifest, TAXONOMY_ROOT
except ImportError:  # direct script execution from this directory
    from taxonomy_loader import build_portable_concept_reference, load_all_domain_taxonomies, load_taxonomy_manifest, TAXONOMY_ROOT


APPROVED_STATUSES = {"SOURCE_SUPPORTED", "EXPERT_REVIEWED", "VALIDATED"}
ALL_STATUSES = APPROVED_STATUSES | {"PROPOSED", "REJECTED"}
SCOPE_BY_NODE = {
    "work": "whole_work",
    "page": "page",
    "line": "line",
    "character": "character",
    "stroke": "stroke",
}


def _walk(value: Any, path: str = "$"):
    if isinstance(value, dict):
        yield path, value
        for key, child in value.items():
            yield from _walk(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _walk(child, f"{path}[{index}]")


def validate_score(
    score: dict[str, Any],
    *,
    allow_proposed: bool = False,
    taxonomy: dict[str, dict[str, Any]] | None = None,
    manifest: dict[str, Any] | None = None,
    require_component_membership: bool = False,
) -> list[str]:
    """Return semantic errors; an empty list means semantic checks passed.

    Set allow_proposed=True only for explicitly labelled research/draft review.
    REJECTED concepts are errors in every mode.
    """
    errors: list[str] = []
    if score.get("schema_id") != "cwsr.calligraphy_score":
        errors.append("$.schema_id: must be cwsr.calligraphy_score")
    if score.get("schema_version") not in {"1.2.1", "1.2.2"}:
        errors.append("$.schema_version: must be a supported version (1.2.1 or 1.2.2)")
    taxonomy = taxonomy if taxonomy is not None else load_all_domain_taxonomies()
    manifest = manifest if manifest is not None else load_taxonomy_manifest()
    scope_definitions = {
        item.get("id"): item
        for item in taxonomy.get("WORK", {}).get("scope_axis", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }

    pins = score.get("taxonomy_versions")
    if not isinstance(pins, dict):
        errors.append("$.taxonomy_versions: required taxonomy pins are missing")
    else:
        if pins.get("taxonomy_manifest_version") != manifest.get("taxonomy_manifest_version"):
            errors.append("$.taxonomy_versions.taxonomy_manifest_version: does not match loaded manifest")
        domain_pins = pins.get("domains", {})
        if not isinstance(domain_pins, dict):
            errors.append("$.taxonomy_versions.domains: must be an object")
            domain_pins = {}
        for domain in ("WORK", "RHYTHM", "PERFORMANCE"):
            expected = taxonomy.get(domain, {}).get("taxonomy_version")
            if domain_pins.get(domain) != expected:
                errors.append(f"$.taxonomy_versions.domains.{domain}: expected {expected!r}")
        digest = pins.get("manifest_sha256")
        if digest:
            raw = (TAXONOMY_ROOT / "taxonomy_manifest.json").read_bytes()
            actual = hashlib.sha256(raw).hexdigest()
            if digest.lower() != actual:
                errors.append("$.taxonomy_versions.manifest_sha256: does not match taxonomy_manifest.json")

    # Build authoritative concept lookup and enforce domain ownership from loaded files.
    concepts: dict[str, tuple[str, dict[str, Any]]] = {}
    for domain, domain_taxonomy in taxonomy.items():
        for concept in domain_taxonomy.get("concepts", []):
            cid = concept.get("id")
            if cid in concepts:
                errors.append(f"taxonomy: duplicate canonical concept ID {cid!r}")
            else:
                concepts[cid] = (domain, concept)

    # Collect all IDs that must be unique within the score.
    seen_ids: dict[str, str] = {}
    structural_ids: set[str] = set()
    structural_kinds: dict[str, str] = {}
    provenance_ids: set[str] = set()

    def register(identifier: Any, path: str, structural: bool = False) -> None:
        if not isinstance(identifier, str) or not identifier:
            errors.append(f"{path}: missing/non-empty ID")
            return
        if identifier in seen_ids:
            errors.append(f"{path}: duplicate ID {identifier!r}; first used at {seen_ids[identifier]}")
        else:
            seen_ids[identifier] = path
        if structural:
            structural_ids.add(identifier)

    def check_provenance_refs(obj: dict[str, Any], path: str) -> None:
        refs = obj.get("provenance_refs", [])
        if isinstance(refs, list):
            for ref in refs:
                if ref not in provenance_ids:
                    # Defer until all provenance declarations have been collected.
                    pending_provenance.append((ref, path))

    pending_provenance: list[tuple[Any, str]] = []
    adjacent_structural_pairs: dict[str, set[tuple[str, str]]] = {"page": set(), "line": set(), "character": set()}
    concept_uses: list[tuple[Any, str, str, str]] = []
    concept_ref_uses: list[tuple[Any, Any, str, str]] = []

    def add_annotation(annotation: dict[str, Any], domain: str, scope: str, path: str, id_key: str | None) -> None:
        if id_key and id_key in annotation:
            register(annotation[id_key], f"{path}.{id_key}")
        cid = annotation.get("concept_id")
        concept_uses.append((cid, scope, f"{path}.concept_id", domain))
        if "concept_ref" in annotation:
            concept_ref_uses.append((annotation.get("concept_ref"), cid, f"{path}.concept_ref", domain))
        check_provenance_refs(annotation, path)

    def add_rhythm(container: Any, scope: str, path: str) -> None:
        if not isinstance(container, dict):
            return
        for i, annotation in enumerate(container.get("annotations", [])):
            if isinstance(annotation, dict):
                add_annotation(annotation, "RHYTHM", scope, f"{path}.annotations[{i}]", "annotation_id")

    def add_performance(container: Any, scope: str, path: str) -> None:
        if not isinstance(container, dict):
            return
        for i, event in enumerate(container.get("events", [])):
            if isinstance(event, dict):
                register(event.get("event_id"), f"{path}.events[{i}].event_id")
                concept_uses.append((event.get("concept_id"), scope, f"{path}.events[{i}].concept_id", "PERFORMANCE"))
                if "concept_ref" in event:
                    concept_ref_uses.append((event.get("concept_ref"), event.get("concept_id"), f"{path}.events[{i}].concept_ref", "PERFORMANCE"))
                check_provenance_refs(event, f"{path}.events[{i}]")
                # Target resolution is deferred until all structural IDs are known.
                for target in event.get("target_ids", []):
                    pending_targets.append((target, f"{path}.events[{i}].target_ids"))

    pending_targets: list[tuple[Any, str]] = []

    def check_component_tree(tree: Any, character: dict[str, Any], path: str) -> None:
        if not isinstance(tree, dict):
            errors.append(f"{path}: component_tree must be an object")
            return
        tree_script = tree.get("script_profile")
        score_script = score.get("metadata", {}).get("script_profile") if isinstance(score.get("metadata"), dict) else None
        if tree_script != score_script:
            errors.append(f"{path}.script_profile: must match score metadata script_profile {score_script!r}")
        root_node = tree.get("root")
        character_form_type = tree.get("character_form_type")
        if character_form_type == "independent" and isinstance(root_node, dict) and root_node.get("children"):
            errors.append(f"{path}.character_form_type: independent characters cannot have component children")
        if character_form_type == "compound" and isinstance(root_node, dict) and not root_node.get("children"):
            errors.append(f"{path}.character_form_type: compound characters require component children")
        if not isinstance(root_node, dict):
            errors.append(f"{path}.root: must be an object")
            return
        if root_node.get("glyph") != character.get("glyph"):
            errors.append(f"{path}.root.glyph: must match character occurrence glyph {character.get('glyph')!r}")
        declared_component_ids = {
            item.get("component_id") for item in character.get("components", [])
            if isinstance(item, dict) and isinstance(item.get("component_id"), str)
        }
        def visit_component(node: Any, node_path: str) -> None:
            if not isinstance(node, dict):
                errors.append(f"{node_path}: component tree node must be an object")
                return
            register(node.get("node_id"), f"{node_path}.node_id")
            component_id = node.get("component_id")
            if component_id is not None and component_id not in declared_component_ids:
                errors.append(f"{node_path}.component_id: must reference a declared character component")
            children = node.get("children", [])
            operator = node.get("relation_operator")
            expected_positions = {
                "⿰": ["left", "right"], "⿱": ["top", "bottom"],
                "⿲": ["left", "middle", "right"], "⿳": ["top", "middle", "bottom"],
            }
            if operator in expected_positions and isinstance(children, list):
                for position_index, child in enumerate(children):
                    if isinstance(child, dict) and child.get("position") is not None:
                        expected = expected_positions[operator][position_index]
                        if child.get("position") != expected:
                            errors.append(f"{node_path}.children[{position_index}].position: inconsistent with IDS operator {operator!r} operand order")
            if children:
                if operator is None:
                    errors.append(f"{node_path}.relation_operator: required for a non-leaf node")
                expected_arity = 3 if operator in {"⿲", "⿳"} else 2
                if operator is not None and len(children) != expected_arity:
                    errors.append(f"{node_path}.children: operator {operator!r} requires {expected_arity} ordered operands")
                operand_order = node.get("operand_order")
                if operand_order is not None and operand_order != list(range(1, len(children) + 1)):
                    errors.append(f"{node_path}.operand_order: must be the contiguous one-based order of children")
            elif operator is not None:
                errors.append(f"{node_path}.children: required when relation_operator is present")
            if node.get("decomposition_status") == "verified_exact_glyph":
                if not node.get("source_refs") and not node.get("provenance_refs"):
                    errors.append(f"{node_path}: verified exact-glyph node requires source_refs or provenance_refs")
            check_provenance_refs(node, node_path)
            geometry = node.get("geometry")
            if isinstance(geometry, dict) and "bounding_box" in geometry:
                context = geometry.get("measurement_context")
                if not isinstance(context, dict):
                    errors.append(f"{node_path}.geometry.measurement_context: required for measured bounding_box")
                else:
                    if context.get("script_profile") != tree_script:
                        errors.append(f"{node_path}.geometry.measurement_context.script_profile: must match component tree script_profile")
                    if not context.get("source_refs") and not context.get("provenance_refs"):
                        errors.append(f"{node_path}.geometry.measurement_context: measured geometry requires source_refs or provenance_refs")
                    check_provenance_refs(context, f"{node_path}.geometry.measurement_context")
                box = geometry.get("bounding_box", {})
                if all(isinstance(box.get(key), (int, float)) and not isinstance(box.get(key), bool) for key in ("x", "y", "width", "height")):
                    if box["x"] + box["width"] > 1.0000001 or box["y"] + box["height"] > 1.0000001:
                        errors.append(f"{node_path}.geometry.bounding_box: box must remain within the normalized character cell")
            for index, child in enumerate(children if isinstance(children, list) else []):
                visit_component(child, f"{node_path}.children[{index}]")
        visit_component(root_node, f"{path}.root")
        check_provenance_refs(tree, path)

    def process_scope(node: dict[str, Any], kind: str, path: str) -> None:
        scope = SCOPE_BY_NODE[kind]
        declared_scope = node.get("scope_id")
        if declared_scope is not None and declared_scope != scope:
            errors.append(f"{path}.scope_id: expected canonical scope {scope!r}, got {declared_scope!r}")
        scope_ref = node.get("scope_class_ref")
        if scope_ref is not None:
            canonical_scope = scope_definitions.get(scope)
            if not isinstance(scope_ref, dict):
                errors.append(f"{path}.scope_class_ref: must be an object")
            elif canonical_scope is None or scope_ref != canonical_scope:
                errors.append(f"{path}.scope_class_ref: does not match the canonical shared scope definition for {scope!r}")
        id_key = {"work": "work_id", "page": "page_id", "line": "line_id",
                  "character": "character_id", "stroke": "stroke_id"}[kind]
        register(node.get(id_key), f"{path}.{id_key}", structural=True)
        if isinstance(node.get(id_key), str):
            structural_kinds[node[id_key]] = kind
        information = node.get("information")
        if isinstance(information, dict):
            check_provenance_refs(information, f"{path}.information")
        for i, annotation in enumerate(node.get("work_concept_annotations", [])):
            if isinstance(annotation, dict):
                add_annotation(annotation, "WORK", scope, f"{path}.work_concept_annotations[{i}]", "annotation_id")
        # Page composition, line flow and character structure are typed WORK annotations.
        special_key = {"page": "composition", "line": "flow", "character": "structure"}.get(kind)
        if special_key:
            for i, annotation in enumerate(node.get(special_key, [])):
                if isinstance(annotation, dict):
                    add_annotation(annotation, "WORK", scope, f"{path}.{special_key}[{i}]", "annotation_id")
        add_rhythm(node.get("rhythm"), scope, f"{path}.rhythm")
        add_performance(node.get("performance"), scope, f"{path}.performance")
        if kind == "character" and "component_tree" in node:
            check_component_tree(node["component_tree"], node, f"{path}.component_tree")
        # v1.2.1: explicit pairwise relations; never infer from adjacency.
        child_key = {"page": "lines", "line": "characters"}.get(kind)
        child_kind = {"page": "line", "line": "character"}.get(kind)
        child_nodes = node.get(child_key, []) if child_key else []
        child_id_key = {"line": "line_id", "character": "character_id"}.get(child_kind)
        sibling_ids = [item.get(child_id_key) for item in child_nodes if isinstance(item, dict) and isinstance(item.get(child_id_key), str)]
        sibling_positions = {identifier: index for index, identifier in enumerate(sibling_ids)}
        if child_kind in adjacent_structural_pairs:
            adjacent_structural_pairs[child_kind].update(zip(sibling_ids, sibling_ids[1:]))
        if kind == "work":
            page_ids = [
                item.get("page_id") for item in node.get("pages", [])
                if isinstance(item, dict) and isinstance(item.get("page_id"), str)
            ]
            adjacent_structural_pairs["page"].update(zip(page_ids, page_ids[1:]))
        work_relations = node.get("work_relations", [])
        if work_relations and kind not in ("page", "line"): errors.append(f"{path}.work_relations: allowed only on page and line scopes")
        for i, relation in enumerate(work_relations if isinstance(work_relations, list) else []):
            if not isinstance(relation, dict): errors.append(f"{path}.work_relations[{i}]: must be an object"); continue
            rpath = f"{path}.work_relations[{i}]"
            register(relation.get("relation_id"), f"{rpath}.relation_id")
            concept_uses.append((relation.get("concept_id"), scope, f"{rpath}.concept_id", "WORK"))
            start, finish = relation.get("from_id"), relation.get("to_id")
            if start == finish: errors.append(f"{rpath}: endpoints must be distinct")
            if not isinstance(start, str) or not isinstance(finish, str) or start not in sibling_positions or finish not in sibling_positions: errors.append(f"{rpath}: endpoints must identify sibling {child_kind} occurrences in this {kind}")
            elif sibling_positions[start] >= sibling_positions[finish]: errors.append(f"{rpath}: from_id must precede to_id in declared sibling order")
            value = relation.get("value", {})
            if isinstance(value, dict) and value.get("measurement") is not None and (not value.get("unit") or not value.get("reference_frame")): errors.append(f"{rpath}.value: numeric measurement requires unit and reference_frame")
            check_provenance_refs(relation, rpath)
        rhythm_relations = node.get("rhythm", {}).get("relations", []) if isinstance(node.get("rhythm"), dict) else []
        if rhythm_relations and kind not in ("page", "line"): errors.append(f"{path}.rhythm.relations: allowed only on page and line scopes")
        for i, relation in enumerate(rhythm_relations if isinstance(rhythm_relations, list) else []):
            if not isinstance(relation, dict): errors.append(f"{path}.rhythm.relations[{i}]: must be an object"); continue
            rpath = f"{path}.rhythm.relations[{i}]"
            register(relation.get("relation_id"), f"{rpath}.relation_id")
            concept_uses.append((relation.get("concept_id"), scope, f"{rpath}.concept_id", "RHYTHM"))
            start, finish = relation.get("from_id"), relation.get("to_id")
            if start == finish: errors.append(f"{rpath}: endpoints must be distinct")
            if not isinstance(start, str) or not isinstance(finish, str) or start not in sibling_positions or finish not in sibling_positions: errors.append(f"{rpath}: endpoints must identify sibling {child_kind} occurrences in this {kind}")
            elif sibling_positions[start] >= sibling_positions[finish]: errors.append(f"{rpath}: from_id must precede to_id in declared sibling order")
            if isinstance(relation.get("value"), (int, float)) and not relation.get("unit"): errors.append(f"{rpath}: numeric temporal value requires a unit")
            if isinstance(relation.get("time"), dict) and any(k in relation["time"] for k in ("start", "duration", "end")) and not relation["time"].get("unit"): errors.append(f"{rpath}.time: time values require an explicit unit")
            check_provenance_refs(relation, rpath)

        if kind == "work":
            for i, page in enumerate(node.get("pages", [])):
                if isinstance(page, dict):
                    process_scope(page, "page", f"{path}.pages[{i}]")
        elif kind == "page":
            for i, line in enumerate(node.get("lines", [])):
                if isinstance(line, dict):
                    process_scope(line, "line", f"{path}.lines[{i}]")
        elif kind == "line":
            for i, char in enumerate(node.get("characters", [])):
                if isinstance(char, dict):
                    process_scope(char, "character", f"{path}.characters[{i}]")
        elif kind == "character":
            plan = node.get("stroke_plan")
            if not isinstance(plan, dict):
                errors.append(f"{path}.stroke_plan: determinate stroke plan is required")
                plan = {}
            if plan.get("plan_status") != "complete":
                errors.append(f"{path}.stroke_plan.plan_status: must be complete before instance generation")
            strokes = plan.get("strokes", [])
            if not isinstance(strokes, list) or not strokes:
                errors.append(f"{path}.stroke_plan.strokes: a non-empty determinate sequence is required")
                strokes = []
            authoring = plan.get("authoring", {})
            if isinstance(authoring, dict) and authoring.get("origin") in {"human_authored", "human_edited"} and not authoring.get("author"):
                errors.append(f"{path}.stroke_plan.authoring.author: required for human-authored plans")
            for i, stroke in enumerate(strokes):
                if not isinstance(stroke, dict):
                    errors.append(f"{path}.stroke_plan.strokes[{i}]: must be an object")
                    continue
                expected_index = i + 1
                if stroke.get("stroke_index") != expected_index:
                    errors.append(f"{path}.stroke_plan.strokes[{i}].stroke_index: expected {expected_index} to preserve the explicit stroke sequence")
                if require_component_membership:
                    stroke_path = f"{path}.stroke_plan.strokes[{i}]"
                    if stroke.get("character_sequence_index") != expected_index:
                        errors.append(f"{stroke_path}.character_sequence_index: must equal the authoritative whole-character stroke sequence position")
                    membership = stroke.get("component_membership")
                    if not isinstance(membership, dict):
                        errors.append(f"{stroke_path}.component_membership: explicit ASSIGNED or UNRESOLVED membership is required")
                    else:
                        status = membership.get("status")
                        component_id = membership.get("component_id")
                        component_index = membership.get("component_sequence_index")
                        membership_index = membership.get("character_sequence_index")
                        review_required = membership.get("review_required")
                        component_ids = {
                            item.get("component_id") for item in node.get("components", [])
                            if isinstance(item, dict) and isinstance(item.get("component_id"), str)
                        }
                        if membership_index != expected_index:
                            errors.append(f"{stroke_path}.component_membership.character_sequence_index: must equal stroke_index")
                        if status == "ASSIGNED":
                            if component_id not in component_ids:
                                errors.append(f"{stroke_path}.component_membership.component_id: must reference a declared character component")
                            if not isinstance(component_index, int) or isinstance(component_index, bool) or component_index < 1:
                                errors.append(f"{stroke_path}.component_membership.component_sequence_index: required for assigned membership")
                        elif status == "UNRESOLVED":
                            if component_id is not None or component_index is not None:
                                errors.append(f"{stroke_path}.component_membership: unresolved membership must not claim a component or component-local index")
                            if review_required is not True:
                                errors.append(f"{stroke_path}.component_membership.review_required: unresolved membership must require review")
                        else:
                            errors.append(f"{stroke_path}.component_membership.status: must be ASSIGNED or UNRESOLVED")
    
                if not isinstance(stroke.get("stroke_type_concept_id"), str) or not stroke.get("stroke_type_concept_id"):
                    errors.append(f"{path}.stroke_plan.strokes[{i}].stroke_type_concept_id: determinate WORK stroke type is required")
                if not isinstance(stroke.get("rhythm"), dict):
                    errors.append(f"{path}.stroke_plan.strokes[{i}].rhythm: explicit RHYTHM carrier is required")
                if not isinstance(stroke.get("performance"), dict):
                    errors.append(f"{path}.stroke_plan.strokes[{i}].performance: explicit PERFORMANCE carrier is required")
                if isinstance(stroke, dict):
                    process_scope(stroke, "stroke", f"{path}.stroke_plan.strokes[{i}]")
                    stroke_type = stroke.get("stroke_type_concept_id")
                    if stroke_type:
                        concept_uses.append((stroke_type, "stroke", f"{path}.stroke_plan.strokes[{i}].stroke_type_concept_id", "WORK"))
                        if "stroke_type_concept_ref" in stroke:
                            concept_ref_uses.append((stroke.get("stroke_type_concept_ref"), stroke_type, f"{path}.stroke_plan.strokes[{i}].stroke_type_concept_ref", "WORK"))

    register(score.get("score_id"), "$.score_id")
    root = score.get("work")
    if isinstance(root, dict):
        process_scope(root, "work", "$.work")
    add_rhythm(score.get("rhythm"), "whole_work", "$.rhythm")
    add_performance(score.get("performance"), "whole_work", "$.performance")

    rhythm = score.get("rhythm", {})
    rhythm_events = rhythm.get("events", []) if isinstance(rhythm, dict) else []
    pending_rhythm_targets: list[tuple[Any, str]] = []
    for i, event in enumerate(rhythm_events if isinstance(rhythm_events, list) else []):
        if not isinstance(event, dict):
            errors.append(f"$.rhythm.events[{i}]: must be an object")
            continue
        path = f"$.rhythm.events[{i}]"
        register(event.get("event_id"), f"{path}.event_id")
        if event.get("sequence_index") != i + 1:
            errors.append(f"{path}.sequence_index: expected {i + 1} to preserve deterministic event order")
        event_type = event.get("event_type")
        derivation = event.get("derivation")
        count = event.get("unit_count")
        if event_type == "stroke_units":
            target = event.get("target_id")
            pending_rhythm_targets.append((target, f"{path}.target_id"))
            if isinstance(target, str) and structural_kinds.get(target) not in (None, "stroke"):
                errors.append(f"{path}.target_id: stroke_units must target a stroke occurrence")
            if event.get("scope") != "stroke":
                errors.append(f"{path}.scope: stroke_units events must use stroke scope")
            if derivation == "simple_stroke" and count != 1:
                errors.append(f"{path}.unit_count: a simple stroke must equal one relative unit")
            elif derivation == "explicit_compound_components":
                components = event.get("component_stroke_ids")
                if not isinstance(components, list) or not components or count != len(components):
                    errors.append(f"{path}: compound unit_count must equal the number of explicit component_stroke_ids")
            elif derivation == "unresolved" and count is not None:
                errors.append(f"{path}.unit_count: unresolved stroke decomposition must remain null")
        elif event_type == "gap":
            expected = {"character_gap": ("character", 1), "line_gap": ("line", 2), "page_gap": ("page", 4)}
            scope = event.get("scope")
            if scope not in expected:
                errors.append(f"{path}.scope: unsupported structural gap scope")
            else:
                gap_type, units = expected[scope]
                if event.get("gap_type") != gap_type or count != units or derivation != "structural_gap":
                    errors.append(f"{path}: {scope} must use gap_type={gap_type!r}, unit_count={units}, derivation='structural_gap'")
            start, finish = event.get("from_id"), event.get("to_id")
            pending_rhythm_targets.extend([(start, f"{path}.from_id"), (finish, f"{path}.to_id")])
            if start == finish:
                errors.append(f"{path}: gap endpoints must be distinct")
            elif isinstance(start, str) and isinstance(finish, str):
                sibling_kind = {"character_gap": "character", "line_gap": "line", "page_gap": "page"}.get(event.get("scope"))
                if sibling_kind and (start, finish) not in adjacent_structural_pairs[sibling_kind]:
                    errors.append(f"{path}: gap endpoints must be adjacent {sibling_kind} occurrences in declared order")
                if sibling_kind and (
                    structural_kinds.get(start) not in (None, sibling_kind)
                    or structural_kinds.get(finish) not in (None, sibling_kind)
                ):
                    errors.append(f"{path}: gap endpoints must identify {sibling_kind} occurrences")
        else:
            errors.append(f"{path}.event_type: unsupported rhythm event type {event_type!r}")
        check_provenance_refs(event, path)

    preparation = score.get("performance", {}).get("preparation", {}) if isinstance(score.get("performance"), dict) else {}
    resources = preparation.get("resources", []) if isinstance(preparation, dict) else []
    resource_ids: set[str] = set()
    for i, resource in enumerate(resources if isinstance(resources, list) else []):
        if not isinstance(resource, dict):
            errors.append(f"$.performance.preparation.resources[{i}]: must be an object")
            continue
        rpath = f"$.performance.preparation.resources[{i}]"
        rid = resource.get("resource_id")
        register(rid, f"{rpath}.resource_id")
        if isinstance(rid, str):
            resource_ids.add(rid)
        check_provenance_refs(resource, rpath)
    actions = preparation.get("actions", []) if isinstance(preparation, dict) else []
    for i, action in enumerate(actions if isinstance(actions, list) else []):
        if not isinstance(action, dict):
            errors.append(f"$.performance.preparation.actions[{i}]: must be an object")
            continue
        apath = f"$.performance.preparation.actions[{i}]"
        register(action.get("action_id"), f"{apath}.action_id")
        for resource_id in action.get("resource_ids", []):
            if resource_id not in resource_ids:
                errors.append(f"{apath}.resource_ids: unresolved preparation resource {resource_id!r}")
        check_provenance_refs(action, apath)

    for target, path in pending_rhythm_targets:
        if target not in structural_ids:
            errors.append(f"{path}: unresolved structural endpoint {target!r}")

    for i, record in enumerate(score.get("provenance", [])):
        if isinstance(record, dict):
            pid = record.get("provenance_id")
            register(pid, f"$.provenance[{i}].provenance_id")
            if isinstance(pid, str):
                provenance_ids.add(pid)

    for ref, path in pending_provenance:
        if ref not in provenance_ids:
            errors.append(f"{path}.provenance_refs: unresolved provenance ID {ref!r}")
    for target, path in pending_targets:
        if target not in structural_ids:
            errors.append(f"{path}: unresolved structural target ID {target!r}")

    for cid, required_scope, path, expected_domain in concept_uses:
        if not isinstance(cid, str) or cid not in concepts:
            errors.append(f"{path}: unknown concept ID {cid!r}")
            continue
        actual_domain, concept = concepts[cid]
        if actual_domain != expected_domain:
            errors.append(f"{path}: expected {expected_domain} concept, got {actual_domain} for {cid!r}")
        allowed_scopes = concept.get("scope", [])
        if required_scope not in allowed_scopes:
            errors.append(f"{path}: {cid!r} is not declared for scope {required_scope!r}")
        status = concept.get("status")
        if status == "REJECTED":
            errors.append(f"{path}: rejected concept {cid!r} cannot be used")
        elif status == "PROPOSED" and not allow_proposed:
            errors.append(f"{path}: proposed concept {cid!r} requires explicit draft mode")
        elif status not in (APPROVED_STATUSES | ({"PROPOSED"} if allow_proposed else set())):
            errors.append(f"{path}: unsupported/unapproved concept status {status!r} for {cid!r}")

    for concept_ref, cid, path, expected_domain in concept_ref_uses:
        if not isinstance(cid, str) or cid not in concepts:
            continue
        actual_domain, concept = concepts[cid]
        if not isinstance(concept_ref, dict):
            errors.append(f"{path}: must be an object when supplied")
            continue
        try:
            expected_ref = build_portable_concept_reference(
                actual_domain, concept, str(taxonomy[actual_domain]["taxonomy_version"])
            )
        except (KeyError, TypeError, ValueError) as exc:
            errors.append(f"{path}: cannot build canonical portable reference: {exc}")
            continue
        if actual_domain != expected_domain:
            errors.append(f"{path}.domain: expected {expected_domain}, got {actual_domain}")
        for key, expected_value in expected_ref.items():
            if concept_ref.get(key) != expected_value:
                errors.append(f"{path}.{key}: does not match the loaded canonical concept record")
        if set(concept_ref) - set(expected_ref) - {"uri"}:
            errors.append(f"{path}: contains unsupported portable reference fields")

    # Typed layout and character-size values must retain their origin.
    allowed_origins = {"explicit", "composer_default", "inherited", "layer3_resolved"}
    def check_typed_layout(node: Any, path: str) -> None:
        if not isinstance(node, dict):
            return
        for field in ("layout", "size"):
            value = node.get(field)
            if isinstance(value, dict):
                origin = value.get("origin")
                if origin not in allowed_origins:
                    errors.append(f"{path}.{field}.origin: missing or unsupported provenance origin {origin!r}")
                if field == "size" and "relative_scale" in value:
                    scale = value.get("relative_scale")
                    if not isinstance(scale, (int, float)) or isinstance(scale, bool) or scale <= 0:
                        errors.append(f"{path}.size.relative_scale: must be a positive number")
        for i, component in enumerate(node.get("components", [])):
            if not isinstance(component, dict):
                errors.append(f"{path}.components[{i}]: must be an object")
                continue
            if component.get("decomposition_status") == "verified_exact_glyph":
                if component.get("origin") not in {"explicit", "sourced"} or not component.get("source_refs"):
                    errors.append(f"{path}.components[{i}]: verified exact-glyph decomposition requires explicit/sourced origin and source_refs")
        for key in ("pages", "lines", "characters"):
            for i, child in enumerate(node.get(key, [])):
                check_typed_layout(child, f"{path}.{key}[{i}]")
    if isinstance(root, dict):
        check_typed_layout(root, "$.work")

    return errors
