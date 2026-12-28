"""Deterministic, provenance-preserving CWSR v1.2.1 to CRS compiler.

The compiler creates a structural source hierarchy and explicit realization
work items. It never derives brush trajectories, geometry, timing, or physical
capabilities from descriptive text or stroke-family labels.
"""
from __future__ import annotations

import hashlib
import json
import re
from copy import deepcopy
from typing import Any

from layer3_implementation.crs.resolvers import resolve_components, resolve_layout

COMPILER_NAME = "cwsr-v1.2.1-to-crs"
COMPILER_VERSION = "0.3.0"
MAPPING_RULESET = "cwsr-v1.2.1-hierarchical-spatial-realization-mapping-v3"
# Relative spatial annotations remain optional; unresolved relations are never guessed.
SUPPORTED_SCHEMA_ID = "cwsr.calligraphy_score"
SUPPORTED_SCHEMA_VERSION = "1.2.1"


class CWSRCompilationError(ValueError):
    """Raised when a source score cannot be compiled without guessing."""


def _canonical_bytes(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical_bytes(value)).hexdigest()


def _required_id(obj: dict, key: str, pointer: str) -> str:
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise CWSRCompilationError(f"{pointer}/{key} must be a non-empty string")
    return value


def _pointer_join(parent: str, token: str | int) -> str:
    escaped = str(token).replace("~", "~0").replace("/", "~1")
    return f"{parent}/{escaped}"


def _information_refs(node: dict) -> list[str]:
    refs: list[str] = []
    for key in ("source_refs", "provenance_refs"):
        values = node.get(key)
        if isinstance(values, list):
            refs.extend(v for v in values if isinstance(v, str) and v)
    info = node.get("information")
    if isinstance(info, dict):
        for key in ("source_refs", "provenance_refs"):
            values = info.get(key)
            if isinstance(values, list):
                refs.extend(v for v in values if isinstance(v, str) and v)
    return list(dict.fromkeys(refs))



def _source_context(node: dict, node_type: str) -> dict:
    """Preserve authored WORK, RHYTHM, PERFORMANCE and information by scope."""
    identity_fields = {
        "work": ("work_id", "title", "text"),
        "page": ("page_id", "page_index"),
        "line": ("line_id", "line_index", "text"),
        "character": ("character_id", "character_index", "glyph"),
        "stroke": ("stroke_id", "stroke_index"),
    }[node_type]
    context = {
        "work": {
            key: deepcopy(node[key]) for key in identity_fields if key in node
        }
    }
    for key in ("rhythm", "performance", "information", "layout", "size", "geometry"):
        if key in node:
            context[key] = deepcopy(node[key])
    return context


def _taxonomy_concept_refs(node: dict) -> list[dict]:
    """Return typed Layer-2 taxonomy refs, never evidence/source references."""
    concept_id = node.get("stroke_type_concept_id")
    if not isinstance(concept_id, str) or not concept_id:
        return []
    lowered = concept_id.lower()
    domain = next(
        (name for name in ("WORK", "RHYTHM", "PERFORMANCE")
         if f".{name.lower()}." in lowered
         or lowered.startswith(f"{name.lower()}.")),
        None,
    )
    if domain is None:
        raise CWSRCompilationError(
            f"unsupported taxonomy concept namespace: {concept_id!r}"
        )
    return [{"domain": domain, "concept_id": concept_id}]


def _source_node(node_id: str, node_type: str, source_id: str,
                 pointer: str, parent_id: str | None = None,
                 sequence_index: int | None = None) -> dict:
    result = {
        "node_id": node_id,
        "node_type": node_type,
        "source_id": source_id,
        "source_pointer": pointer,
    }
    if parent_id is not None:
        result["parent_node_id"] = parent_id
    if sequence_index is not None:
        result["sequence_index"] = sequence_index
    result["children"] = []
    return result


def _explicit_requirements(node: dict) -> dict | None:
    """Return only structured, explicitly authored realization requirements."""
    requirements = node.get("realization_requirements")
    if isinstance(requirements, dict) and requirements:
        return deepcopy(requirements)
    found = {}
    for key in ("rhythm", "performance"):
        value = node.get(key)
        if isinstance(value, (dict, list)) and value:
            found[key] = deepcopy(value)
    return found or None


def _task_id(source_id: str) -> str:
    safe = re.sub(r"[^A-Za-z0-9_.-]+", "-", source_id).strip("-")
    return f"task-{safe or hashlib.sha256(source_id.encode()).hexdigest()[:12]}"



def _compile_spatial_frame(character: dict, grid_subdivisions_per_cell: int = 1) -> dict:
    """Build a normalized, size-aware frame without inventing stroke geometry."""
    if type(grid_subdivisions_per_cell) is not int or grid_subdivisions_per_cell < 1:
        raise CWSRCompilationError("grid_subdivisions_per_cell must be a positive integer")
    size = character.get("size") if isinstance(character.get("size"), dict) else {}
    scale = size.get("relative_scale", 1.0)
    if isinstance(scale, bool) or not isinstance(scale, (int, float)) or scale <= 0:
        raise CWSRCompilationError("character size.relative_scale must be positive")
    layout = character.get("layout") if isinstance(character.get("layout"), dict) else {}
    grid = layout.get("grid") if isinstance(layout.get("grid"), dict) else None
    frame = {
        "coordinate_space": "character_local_normalized",
        "origin": "top_left",
        "x_axis": "right",
        "y_axis": "down",
        "normalized_extent": {"width": 1.0, "height": 1.0},
        "relative_scale": float(scale),
        "scale_origin": size.get("origin", "unscaled_default"),
        "scale_applied_to_local_points": True,
    }
    if grid:
        frame["grid"] = deepcopy(grid)
        rows, columns = grid.get("rows"), grid.get("columns")
        if grid_subdivisions_per_cell > 1 and isinstance(rows, int) and isinstance(columns, int):
            frame["computational_refinement"] = {
                "subdivisions_per_cell": grid_subdivisions_per_cell,
                "effective_rows": rows * grid_subdivisions_per_cell,
                "effective_columns": columns * grid_subdivisions_per_cell,
                "origin": "layer3_computational_refinement",
                "note": "Numerical realization aid only; not a new Layer-2 traditional grid taxonomy.",
            }
    return frame


def _compile_relative_geometry(geometry: dict, relative_scale: float) -> dict:
    """Preserve authored normalized points and scale them exactly once locally."""
    if not isinstance(geometry, dict):
        raise CWSRCompilationError("relative geometry must be an object")
    result = {
        "coordinate_space": geometry.get("coordinate_space", "character_normalized"),
        "normalized_geometry": deepcopy(geometry),
        "scaled_local_points": [],
        "scale_applied_once": True,
        "unresolved_relations": deepcopy(geometry.get("relations", [])),
        "geometry_status": "unresolved",
    }
    source_points = []
    for key in ("start", "end"):
        point = geometry.get(key)
        if point is not None:
            source_points.append((key, point))
    for index, point in enumerate(geometry.get("points", [])):
        source_points.append((f"point_{index+1}", point))
    for label, point in source_points:
        if not isinstance(point, dict):
            raise CWSRCompilationError(f"geometry {label} must be an object")
        x, y = point.get("x"), point.get("y")
        if (isinstance(x, bool) or isinstance(y, bool)
                or not isinstance(x, (int, float)) or not isinstance(y, (int, float))
                or not 0 <= x <= 1 or not 0 <= y <= 1):
            raise CWSRCompilationError(f"geometry {label} coordinates must be normalized to [0,1]")
        result["scaled_local_points"].append({
            "label": label, "x": float(x) * relative_scale,
            "y": float(y) * relative_scale,
        })
    if result["scaled_local_points"]:
        result["geometry_status"] = "candidate"
    return result


CRP_MAPPING_RULESET_ID = "cwsr-v1.2.1-to-crp-semantic-binding"
CRP_MAPPING_RULESET_VERSION = "1.0.0"
CRP_SEMANTIC_MAPPING_RULES = {
    "WORK": "cwsr-v1.2.1.work-semantic-binding",
    "RHYTHM": "cwsr-v1.2.1.rhythm-semantic-binding",
    "PERFORMANCE": "cwsr-v1.2.1.performance-semantic-binding",
}


def compile_cwsr_score_to_crp_mapping(score: dict) -> dict:
    """Create a deterministic, source-traceable Layer-2 semantic binding map.

    This is a separate Phase-C mapping artifact; it does not change the legacy
    v0.3.0 CRS compiler output. It preserves semantic concept identity and
    source location but does not invent geometric relations or executable
    constraints. Such materialization requires an explicit supported relation
    mapping and is deliberately left unresolved here.
    """
    if not isinstance(score, dict):
        raise CWSRCompilationError("score must be a JSON object")
    if score.get("schema_id") != SUPPORTED_SCHEMA_ID:
        raise CWSRCompilationError(f"schema_id must be {SUPPORTED_SCHEMA_ID!r}")
    if score.get("schema_version") != SUPPORTED_SCHEMA_VERSION:
        raise CWSRCompilationError(
            f"schema_version must be {SUPPORTED_SCHEMA_VERSION!r}; "
            "this mapping does not silently adapt other CWSR versions"
        )
    work = score.get("work")
    if not isinstance(work, dict):
        raise CWSRCompilationError("score.work must be an object")

    score_id = _required_id(score, "score_id", "")
    score_version = _required_id(score, "score_version", "")
    work_id = _required_id(work, "work_id", "/work")
    taxonomy_versions = score.get("taxonomy_versions")
    if not isinstance(taxonomy_versions, dict):
        raise CWSRCompilationError("/taxonomy_versions must be an object")
    domain_versions = taxonomy_versions.get("domains")
    if not isinstance(domain_versions, dict):
        raise CWSRCompilationError("/taxonomy_versions/domains must be an object")

    bindings: list[dict] = []
    scope_records: list[dict] = []
    seen_scope_pointers: set[str] = set()

    def add_scope(
        scope_type: str,
        scope_id: str | None,
        pointer: str,
        owner_scope_type: str | None = None,
        owner_scope_id: str | None = None,
    ) -> None:
        if pointer in seen_scope_pointers:
            raise CWSRCompilationError(f"duplicate source scope pointer: {pointer}")
        seen_scope_pointers.add(pointer)
        record = {
            "scope_type": scope_type,
            "scope_id": scope_id,
            "source_pointer": pointer,
            "source_order": len(scope_records),
        }
        if owner_scope_type is not None:
            record["owner_scope_type"] = owner_scope_type
            record["owner_scope_id"] = owner_scope_id
        scope_records.append(record)

    def add_layout_scope(
        node: dict, pointer: str, owner_scope_type: str, owner_scope_id: str
    ) -> None:
        if isinstance(node.get("layout"), dict):
            add_scope(
                "LAYOUT", None, _pointer_join(pointer, "layout"),
                owner_scope_type, owner_scope_id,
            )

    def add_binding(
        concept_id: str,
        concept_pointer: str,
        object_pointer: str,
        scope_type: str,
        scope_id: str,
        source_event_id: str | None,
        source_kind: str,
        expected_domain: str,
    ) -> None:
        lowered_concept_id = concept_id.lower()
        domain = next((
            candidate for candidate in ("WORK", "RHYTHM", "PERFORMANCE")
            if lowered_concept_id.startswith(f"cwsr.{candidate.lower()}.")
            or lowered_concept_id.startswith(f"{candidate.lower()}.")
        ), None)
        if domain is None:
            raise CWSRCompilationError(
                f"{concept_pointer} must use a canonical domain-qualified Layer-2 concept ID"
            )
        if domain != expected_domain:
            raise CWSRCompilationError(
                f"{concept_pointer} belongs to {domain}, expected {expected_domain}"
            )
        taxonomy_version = domain_versions.get(domain)
        if not isinstance(taxonomy_version, str) or not taxonomy_version.strip():
            raise CWSRCompilationError(
                f"/taxonomy_versions/domains/{domain} must pin a non-empty version"
            )
        mapping_rule_id = CRP_SEMANTIC_MAPPING_RULES[domain]
        stable_material = f"{concept_pointer}\\n{concept_id}\\n{mapping_rule_id}\\n{CRP_MAPPING_RULESET_VERSION}"
        binding_id = "binding-" + hashlib.sha256(
            stable_material.encode("utf-8")
        ).hexdigest()[:20]
        bindings.append({
            "binding_id": binding_id,
            "mapping_kind": "semantic_binding",
            "taxonomy_domain": domain,
            "concept_id": concept_id,
            "taxonomy_version": taxonomy_version,
            "taxonomy_manifest_version": taxonomy_versions.get(
                "taxonomy_manifest_version"
            ),
            "mapping_rule_id": mapping_rule_id,
            "mapping_rule_version": CRP_MAPPING_RULESET_VERSION,
            "source_score_event_id": source_event_id,
            "source_field_pointer": concept_pointer,
            "source_object_pointer": object_pointer,
            "source_scope_type": scope_type,
            "source_scope_id": scope_id,
            "source_record_kind": source_kind,
            "source_order": len(bindings),
        })

    def scan_semantics(
        value: Any,
        pointer: str,
        scope_type: str,
        scope_id: str,
        inherited_event_id: str | None = None,
        inherited_kind: str = "scope_annotation",
        expected_domain: str = "WORK",
    ) -> None:
        if isinstance(value, dict):
            local_event_id = next((
                value.get(key) for key in ("event_id", "annotation_id", "relation_id")
                if isinstance(value.get(key), str) and value.get(key)
            ), inherited_event_id)
            local_kind = (
                "performance_event" if value.get("event_id") else
                "annotation" if value.get("annotation_id") else
                "relation" if value.get("relation_id") else inherited_kind
            )
            concept_id = value.get("concept_id")
            if concept_id is not None:
                if not isinstance(concept_id, str) or not concept_id:
                    raise CWSRCompilationError(
                        f"{pointer}/concept_id must be a non-empty string"
                    )
                add_binding(
                    concept_id,
                    _pointer_join(pointer, "concept_id"),
                    pointer,
                    scope_type,
                    scope_id,
                    local_event_id,
                    local_kind, expected_domain,
                )
                # A concept-bearing annotation/event is one atomic source record.
                # Do not reinterpret arbitrary nested values or expressions as concepts.
                return
            for key, child in value.items():
                if key == "concept_id":
                    continue
                scan_semantics(
                    child, _pointer_join(pointer, key), scope_type, scope_id,
                    local_event_id, local_kind, expected_domain,
                )
        elif isinstance(value, list):
            for index, child in enumerate(value):
                scan_semantics(
                    child, _pointer_join(pointer, index), scope_type, scope_id,
                    inherited_event_id, inherited_kind, expected_domain,
                )

    def scan_scope_content(
        node: dict,
        pointer: str,
        scope_type: str,
        scope_id: str,
        excluded_keys: set[str],
    ) -> None:
        semantic_fields = {
            "work_concept_annotations": "WORK",
            "composition": "WORK",
            "flow": "WORK",
            "structure": "WORK",
            "work_relations": "WORK",
            "rhythm": "RHYTHM",
            "performance": "PERFORMANCE",
        }
        if "stroke_type_concept_id" in node and "stroke_type_concept_id" not in excluded_keys:
            value = node["stroke_type_concept_id"]
            if not isinstance(value, str) or not value:
                raise CWSRCompilationError(
                    f"{_pointer_join(pointer, 'stroke_type_concept_id')} must be a non-empty string"
                )
            add_binding(
                value, _pointer_join(pointer, "stroke_type_concept_id"), pointer,
                scope_type, scope_id,
                node.get("stroke_id") if scope_type == "STROKE" else None,
                "stroke_type", "WORK",
            )
        for key, expected_domain in semantic_fields.items():
            if key in node and key not in excluded_keys:
                scan_semantics(
                    node[key], _pointer_join(pointer, key), scope_type, scope_id,
                    None, "scope_annotation", expected_domain,
                )

    def visit_stroke(stroke: dict, pointer: str, character_id: str) -> None:
        stroke_id = _required_id(stroke, "stroke_id", pointer)
        add_scope("STROKE", stroke_id, pointer)
        scan_scope_content(stroke, pointer, "STROKE", stroke_id, set())

    def visit_component(component: dict, pointer: str, character_id: str) -> None:
        component_id = _required_id(component, "component_id", pointer)
        add_scope("COMPONENT", component_id, pointer)
        scan_scope_content(component, pointer, "COMPONENT", component_id, set())

    def visit_character(character: dict, pointer: str) -> None:
        character_id = _required_id(character, "character_id", pointer)
        add_scope("CHARACTER", character_id, pointer)
        add_layout_scope(character, pointer, "CHARACTER", character_id)
        excluded = {"components", "stroke_plan"}
        scan_scope_content(character, pointer, "CHARACTER", character_id, excluded)
        components = character.get("components", [])
        if not isinstance(components, list):
            raise CWSRCompilationError(f"{pointer}/components must be an array")
        for index, component in enumerate(components):
            if not isinstance(component, dict):
                raise CWSRCompilationError(
                    f"{pointer}/components/{index} must be an object"
                )
            visit_component(
                component, _pointer_join(_pointer_join(pointer, "components"), index),
                character_id,
            )
        stroke_plan = character.get("stroke_plan", {})
        if not isinstance(stroke_plan, dict):
            raise CWSRCompilationError(f"{pointer}/stroke_plan must be an object")
        strokes = stroke_plan.get("strokes", [])
        if not isinstance(strokes, list):
            raise CWSRCompilationError(
                f"{pointer}/stroke_plan/strokes must be an array"
            )
        for index, stroke in enumerate(strokes):
            if not isinstance(stroke, dict):
                raise CWSRCompilationError(
                    f"{pointer}/stroke_plan/strokes/{index} must be an object"
                )
            visit_stroke(
                stroke,
                _pointer_join(
                    _pointer_join(_pointer_join(pointer, "stroke_plan"), "strokes"),
                    index,
                ),
                character_id,
            )

    def visit_line(line: dict, pointer: str) -> None:
        line_id = _required_id(line, "line_id", pointer)
        add_scope("LINE", line_id, pointer)
        add_layout_scope(line, pointer, "LINE", line_id)
        scan_scope_content(line, pointer, "LINE", line_id, {"characters"})
        characters = line.get("characters", [])
        if not isinstance(characters, list):
            raise CWSRCompilationError(f"{pointer}/characters must be an array")
        for index, character in enumerate(characters):
            if not isinstance(character, dict):
                raise CWSRCompilationError(
                    f"{pointer}/characters/{index} must be an object"
                )
            visit_character(character, _pointer_join(_pointer_join(pointer, "characters"), index))

    def visit_page(page: dict, pointer: str) -> None:
        page_id = _required_id(page, "page_id", pointer)
        add_scope("PAGE", page_id, pointer)
        add_layout_scope(page, pointer, "PAGE", page_id)
        scan_scope_content(page, pointer, "PAGE", page_id, {"lines"})
        lines = page.get("lines", [])
        if not isinstance(lines, list):
            raise CWSRCompilationError(f"{pointer}/lines must be an array")
        for index, line in enumerate(lines):
            if not isinstance(line, dict):
                raise CWSRCompilationError(
                    f"{pointer}/lines/{index} must be an object"
                )
            visit_line(line, _pointer_join(_pointer_join(pointer, "lines"), index))

    add_scope("WORK", work_id, "/work")
    add_layout_scope(work, "/work", "WORK", work_id)
    scan_scope_content(work, "/work", "WORK", work_id, {"pages"})
    # Score-level rhythm/performance declarations are scoped to the WORK event.
    for key in ("rhythm", "performance"):
        if key in score:
            scan_semantics(
                score[key], _pointer_join("", key), "WORK", work_id,
                None, "score_level_annotation",
                "RHYTHM" if key == "rhythm" else "PERFORMANCE",
            )
    pages = work.get("pages", [])
    if not isinstance(pages, list):
        raise CWSRCompilationError("/work/pages must be an array")
    for index, page in enumerate(pages):
        if not isinstance(page, dict):
            raise CWSRCompilationError(f"/work/pages/{index} must be an object")
        visit_page(page, _pointer_join("/work/pages", index))

    return {
        "mapping_schema_id": "crs.cwsr_semantic_source_mapping",
        "mapping_schema_version": "1.0.0",
        "source_score": {
            "score_id": score_id,
            "score_version": score_version,
            "schema_id": SUPPORTED_SCHEMA_ID,
            "schema_version": SUPPORTED_SCHEMA_VERSION,
            "sha256": _digest(score),
            "taxonomy_versions": deepcopy(taxonomy_versions),
        },
        "compiler": {
            "name": "cwsr-v1.2.1-to-crp-semantic-mapping",
            "version": CRP_MAPPING_RULESET_VERSION,
            "mapping_ruleset_id": CRP_MAPPING_RULESET_ID,
            "mapping_ruleset_version": CRP_MAPPING_RULESET_VERSION,
        },
        "source_scopes": scope_records,
        "semantic_bindings": bindings,
        "executable_constraints": [],
        "mapping_boundary": (
            "Semantic concept identity is bound to its exact source field and "
            "taxonomy revision. No spatial or temporal CRS relation is emitted "
            "unless a separately specified, versioned relation mapping exists."
        ),
    }



def compile_cwsr_score(
    score: dict,
    *,
    instance_id: str | None = None,
    compiler_version: str = COMPILER_VERSION,
    profile_version: str = "0.3.0",
    grid_subdivisions_per_cell: int = 1,
    knowledge_resolver: Any = None,
) -> dict:
    """Compile a CWSR v1.2.1 score into a performer-neutral CRS instance.

    Identical score data and configuration produce byte-for-byte equivalent
    Python objects when serialized with canonical JSON. Source dictionaries are
    read only; all copied payloads are detached from the caller's object.
    """
    if not isinstance(score, dict):
        raise CWSRCompilationError("score must be a JSON object")
    if score.get("schema_id") != SUPPORTED_SCHEMA_ID:
        raise CWSRCompilationError(f"schema_id must be {SUPPORTED_SCHEMA_ID!r}")
    if score.get("schema_version") != SUPPORTED_SCHEMA_VERSION:
        raise CWSRCompilationError(
            f"schema_version must be {SUPPORTED_SCHEMA_VERSION!r}; "
            "this compiler does not silently adapt other CWSR versions"
        )
    work = score.get("work")
    if not isinstance(work, dict):
        raise CWSRCompilationError("score.work must be an object")
    work_id = _required_id(work, "work_id", "/work")
    pages = work.get("pages")
    if not isinstance(pages, list):
        raise CWSRCompilationError("/work/pages must be an array")

    source_hash = _digest(score)
    stable_instance_id = instance_id or (
        f"crs-{score.get('score_id', 'score')}-{source_hash[:12]}"
    )
    used_node_ids: set[str] = set()
    tasks: list[dict] = []
    source_stroke_count = 0

    def unique_node_id(value: str) -> str:
        if value in used_node_ids:
            raise CWSRCompilationError(f"duplicate source node identifier: {value}")
        used_node_ids.add(value)
        return value

    def append_scope_task(node: dict, node_type: str, node_ref: str,
                          ancestors: list[str], pointer: str,
                          requirements: dict) -> None:
        source_id = node.get({
            "work": "work_id", "page": "page_id", "line": "line_id",
            "character": "character_id",
        }[node_type])
        task = {
            "task_id": _task_id(f"{source_id}-requirements"),
            "task_type": f"calligraphy.{node_type}_realization_requirements",
            "source_node_refs": list(ancestors) + [node_ref],
            "status": "ready",
            "provenance": {
                "origin": "explicit",
                "source_refs": _information_refs(node),
                "derivation_rule": "cwsr-explicit-realization-requirements.v1",
                "derivation_version": compiler_version,
                "notes": "Structured realization requirements were explicitly present in the source node.",
            },
            "profile_payload": {
                "source_pointer": pointer,
                "requirements": deepcopy(requirements),
            },
        }
        tasks.append(task)

    def compile_stroke(stroke: dict, stroke_index: int, pointer: str,
                       parent_id: str, ancestors: list[str], relative_scale: float,
                       reviewed_geometry: dict | None = None) -> tuple[dict, dict]:
        nonlocal source_stroke_count
        source_stroke_count += 1
        source_id = _required_id(stroke, "stroke_id", pointer)
        node_id = unique_node_id(f"src-{source_id}")
        node = _source_node(node_id, "stroke", source_id, pointer,
                            parent_id, stroke_index)
        refs = _information_refs(stroke)
        concept_id = stroke.get("stroke_type_concept_id")
        node["source_context"] = _source_context(stroke, "stroke")
        taxonomy_refs = _taxonomy_concept_refs(stroke)
        if taxonomy_refs:
            node["taxonomy_concept_refs"] = taxonomy_refs
        refs = list(dict.fromkeys(refs))
        info = stroke.get("information")
        attrs = info.get("attributes", {}) if isinstance(info, dict) else {}
        unresolved = [{
            "feature_id": f"{source_id}:trajectory",
            "reason": "The CWSR source contains no realization trajectory; geometry must be derived by a capable realization agent and separately provenance-labelled.",
        }]
        subtype_status = attrs.get("full_stroke_subtype_status") if isinstance(attrs, dict) else None
        if subtype_status in ("pending_subtype_mapping", "unresolved", "not_supplied_by_source"):
            unresolved.append({
                "feature_id": f"{source_id}:stroke-subtype",
                "reason": "The source explicitly leaves the detailed stroke subtype unresolved or unsupplied.",
            })
        task = {
            "task_id": _task_id(source_id),
            "task_type": "calligraphy.stroke_realization",
            "source_node_refs": list(ancestors) + [node_id],
            "status": "partially_resolved",
            "provenance": {
                "origin": "generated",
                "source_refs": refs,
                "derivation_rule": "cwsr-v1.2.1.stroke-realization-task.v1",
                "derivation_version": compiler_version,
                "notes": "The task links the source stroke. The generic task category is compiler-generated and does not assert a brush action, trajectory, timing, or historical performance.",
            },
            "unresolved_features": unresolved,
            "profile_payload": {
                "source_pointer": pointer,
                "stroke_index": stroke.get("stroke_index", stroke_index),
                "stroke_type_concept_id": concept_id,
                "rhythm": deepcopy(stroke.get("rhythm", {})),
                "performance": deepcopy(stroke.get("performance", {})),
                "information": deepcopy(info) if isinstance(info, dict) else None,
            },
        }
        tasks.append(task)
        geometry_source = stroke.get("geometry") if isinstance(stroke.get("geometry"), dict) else reviewed_geometry
        compiled_geometry = _compile_relative_geometry(geometry_source, relative_scale) if isinstance(geometry_source, dict) else None
        realization_stroke = {
            "source_node_ref": node_id,
            "sequence_index": stroke.get("stroke_index", stroke_index),
            "action": {
                "semantic_action": "realize_source_stroke",
                "provenance": {
                    "origin": "generated",
                    "source_refs": [source_id],
                    "derivation_rule": "cwsr-v1.2.1.generic-stroke-task-label.v1",
                    "derivation_version": compiler_version,
                    "notes": "Generic CRS task label only. It is not a detailed brush instruction or a claim that a computer must execute the stroke.",
                },
            },
            "geometry_status": compiled_geometry["geometry_status"] if compiled_geometry else "unresolved",
        }
        if compiled_geometry is not None:
            realization_stroke["relative_geometry"] = compiled_geometry
        return node, realization_stroke

    def compile_character(character: dict, index: int, pointer: str,
                          parent_id: str, ancestors: list[str]) -> tuple[dict, dict]:
        char_id = _required_id(character, "character_id", pointer)
        node_id = unique_node_id(f"src-{char_id}")
        node = _source_node(node_id, "character", char_id, pointer,
                            parent_id, index)
        node["source_context"] = _source_context(character, "character")
        current_ancestors = ancestors + [node_id]
        spatial_frame = _compile_spatial_frame(character, grid_subdivisions_per_cell)
        size = character.get("size") if isinstance(character.get("size"), dict) else {}
        relative_scale = float(size.get("relative_scale", 1.0))
        reviewed_stroke_geometry = {}
        if knowledge_resolver is not None:
            reviewed = knowledge_resolver(character=deepcopy(character), score=deepcopy(score))
            if isinstance(reviewed, dict):
                evidence = reviewed.get("evidence", {})
                status = evidence.get("status") if isinstance(evidence, dict) else None
                refs = evidence.get("source_refs", []) if isinstance(evidence, dict) else []
                if status in {"SOURCE_SUPPORTED", "EXPERT_REVIEWED", "VALIDATED"} and isinstance(refs, list) and refs:
                    candidate_geometry = reviewed.get("stroke_geometry", {})
                    if isinstance(candidate_geometry, dict):
                        reviewed_stroke_geometry = deepcopy(candidate_geometry)
                        for geometry in reviewed_stroke_geometry.values():
                            if isinstance(geometry, dict):
                                geometry.setdefault("evidence", {
                                    "epistemic_status": "sourced",
                                    "source_refs": list(refs),
                                    "notes": f"Reviewed geometry supplied by knowledge resolver with status {status}.",
                                })
        requirements = _explicit_requirements(character)
        if requirements:
            append_scope_task(character, "character", node_id, ancestors,
                              pointer, requirements)
        plan = character.get("stroke_plan", {})
        if not isinstance(plan, dict):
            raise CWSRCompilationError(f"{pointer}/stroke_plan must be an object")
        strokes = plan.get("strokes", [])
        if not isinstance(strokes, list):
            raise CWSRCompilationError(f"{pointer}/stroke_plan/strokes must be an array")
        realization_strokes = []
        for stroke_index, stroke in enumerate(strokes, start=1):
            if not isinstance(stroke, dict):
                raise CWSRCompilationError(f"{pointer}/stroke_plan/strokes/{stroke_index-1} must be an object")
            stroke_pointer = _pointer_join(_pointer_join(pointer, "stroke_plan"), "strokes")
            stroke_pointer = _pointer_join(stroke_pointer, stroke_index - 1)
            stroke_node, realized = compile_stroke(
                stroke, stroke_index, stroke_pointer, node_id, current_ancestors,
                relative_scale, reviewed_stroke_geometry.get(stroke.get("stroke_id"))
            )
            node["children"].append(stroke_node)
            realization_strokes.append(realized)
        info_pointer = _pointer_join(pointer, "information")
        context = {
            "character_index": character.get("character_index", index),
            "source_pointer": pointer,
        }
        if "information" in character:
            context["information_pointer"] = info_pointer
        realization = {
            "source_node_ref": node_id,
            "glyph": character.get("glyph", "�"),
            "composition_context": context,
            "spatial_frame": spatial_frame,
            "strokes": realization_strokes,
        }
        return node, realization

    def compile_line(line: dict, index: int, pointer: str,
                     parent_id: str, ancestors: list[str]) -> tuple[dict, dict]:
        line_id = _required_id(line, "line_id", pointer)
        node_id = unique_node_id(f"src-{line_id}")
        node = _source_node(node_id, "line", line_id, pointer, parent_id, index)
        node["source_context"] = _source_context(line, "line")
        current_ancestors = ancestors + [node_id]
        requirements = _explicit_requirements(line)
        if requirements:
            append_scope_task(line, "line", node_id, ancestors, pointer, requirements)
        characters = line.get("characters", [])
        if not isinstance(characters, list):
            raise CWSRCompilationError(f"{pointer}/characters must be an array")
        realized_characters = []
        for char_index, character in enumerate(characters, start=1):
            if not isinstance(character, dict):
                raise CWSRCompilationError(f"{pointer}/characters/{char_index-1} must be an object")
            char_pointer = _pointer_join(_pointer_join(pointer, "characters"), char_index - 1)
            child, realized = compile_character(
                character, char_index, char_pointer, node_id, current_ancestors
            )
            node["children"].append(child)
            realized_characters.append(realized)
        context = {"line_index": line.get("line_index", index),
                   "source_pointer": pointer}
        if isinstance(line.get("text"), str):
            context["text"] = line["text"]
        return node, {
            "source_node_ref": node_id,
            "flow_context": context,
            "characters": realized_characters,
        }

    root_id = unique_node_id(f"src-{work_id}")
    source_root = _source_node(root_id, "work", work_id, "/work")
    source_root["source_context"] = _source_context(work, "work")
    if _explicit_requirements(work):
        append_scope_task(work, "work", root_id, [], "/work",
                          _explicit_requirements(work))
    realization_pages = []
    for page_index, page in enumerate(pages, start=1):
        if not isinstance(page, dict):
            raise CWSRCompilationError(f"/work/pages/{page_index-1} must be an object")
        page_id = _required_id(page, "page_id", f"/work/pages/{page_index-1}")
        page_node_id = unique_node_id(f"src-{page_id}")
        page_pointer = _pointer_join("/work/pages", page_index - 1)
        page_node = _source_node(page_node_id, "page", page_id, page_pointer,
                                 root_id, page.get("page_index", page_index))
        page_node["source_context"] = _source_context(page, "page")
        source_root["children"].append(page_node)
        page_ancestors = [root_id, page_node_id]
        requirements = _explicit_requirements(page)
        if requirements:
            append_scope_task(page, "page", page_node_id, [root_id],
                              page_pointer, requirements)
        lines = page.get("lines", [])
        if not isinstance(lines, list):
            raise CWSRCompilationError(f"{page_pointer}/lines must be an array")
        realized_lines = []
        for line_index, line in enumerate(lines, start=1):
            if not isinstance(line, dict):
                raise CWSRCompilationError(f"{page_pointer}/lines/{line_index-1} must be an object")
            line_pointer = _pointer_join(_pointer_join(page_pointer, "lines"), line_index - 1)
            line_node, realized = compile_line(
                line, line_index, line_pointer, page_node_id, page_ancestors
            )
            page_node["children"].append(line_node)
            realized_lines.append(realized)
        page_context = {"page_index": page.get("page_index", page_index),
                        "source_pointer": page_pointer}
        realization_pages.append({
            "source_node_ref": page_node_id,
            "composition_context": page_context,
            "lines": realized_lines,
        })

    taxonomy_versions = deepcopy(score.get("taxonomy_versions", {}))
    score_id = _required_id(score, "score_id", "")
    score_version = _required_id(score, "score_version", "")
    metadata = score.get("metadata", {})
    title = metadata.get("title") if isinstance(metadata, dict) else None
    source_provenance = score.get("provenance")
    labels = {
        "source_schema": SUPPORTED_SCHEMA_ID,
        "source_provenance_sha256": _digest(source_provenance) if source_provenance is not None else "not-provided",
    }
    if isinstance(metadata, dict) and isinstance(metadata.get("script_profile"), str):
        labels["script_profile"] = metadata["script_profile"]

    unknown = {
        "origin": "unknown",
        "notes": "No performer or material selection is asserted by the source score.",
    }
    return {
        "crs_schema_id": "crs.realization_specification",
        "crs_schema_version": "0.3.0",
        "instance_id": stable_instance_id,
        "instance_version": "0.1.0",
        "profile_id": "crs.profile.calligraphy",
        "profile_version": profile_version,
        "source_score": {
            "score_id": score_id,
            "score_version": score_version,
            "schema_id": SUPPORTED_SCHEMA_ID,
            "schema_version": SUPPORTED_SCHEMA_VERSION,
            "sha256": source_hash,
            "canonicalization": {
                "algorithm": "sha-256",
                "specification": "SHA-256 over UTF-8 canonical JSON: sorted object keys, compact separators, ensure_ascii=false, and no non-finite numbers.",
            },
            "taxonomy_versions": taxonomy_versions,
        },
        "compiler": {
            "name": COMPILER_NAME,
            "version": compiler_version,
            "mapping_ruleset": MAPPING_RULESET,
        },
        "source_hierarchy": source_root,
        "realization_graph": {"tasks": tasks, "dependency_edges": []},
        "capability_assessment": {
            "requested_capabilities": [],
            "supported_capabilities": [],
            "unsupported_capabilities": [],
            "assessment_notes": ["Agent capability assessment is performed at dispatch time; compilation does not select a performer."],
        },
        "provenance_policy": {
            "source_score_is_immutable": True,
            "generated_values_are_not_source_evidence": True,
            "unresolved_features_are_preserved": True,
        },
        "metadata": {
            "title": str(title or work.get("title") or score_id),
            "description": "Deterministic CRS compilation. Generated task labels are not source-authored physical instructions.",
            "labels": labels,
        },
        "calligraphy_profile": {},
        "realization_hierarchy": {
            "source_node_ref": root_id,
            "layout_context": {
                "title": work.get("title", ""),
                "text": work.get("text", ""),
                "source_pointer": "/work",
            },
            "pages": realization_pages,
            "resolved_layout": resolve_layout(score),
            "resolved_components": resolve_components(score),
        },
    }
