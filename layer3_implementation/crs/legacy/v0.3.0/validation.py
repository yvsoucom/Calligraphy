"""CRS structural, reference, dependency, and JSON Schema validation."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class CRSValidationError(ValueError):
    """Raised when a CRS instance violates its structural contract."""


def _walk_source_nodes(node: dict, ids: set[str], taxonomy_ids: set[str]) -> None:
    node_id = node.get("node_id")
    if not isinstance(node_id, str) or not node_id:
        raise CRSValidationError("every source hierarchy node requires node_id")
    if node_id in ids:
        raise CRSValidationError(f"duplicate source node id: {node_id}")
    ids.add(node_id)
    context = node.get("source_context", {})
    if not isinstance(context, dict):
        raise CRSValidationError(f"{node_id}: source_context must be an object")
    refs = node.get("taxonomy_concept_refs", [])
    if not isinstance(refs, list):
        raise CRSValidationError(f"{node_id}: taxonomy_concept_refs must be an array")
    seen_refs = set()
    for ref in refs:
        if not isinstance(ref, dict):
            raise CRSValidationError(f"{node_id}: taxonomy concept reference must be an object")
        domain, concept_id = ref.get("domain"), ref.get("concept_id")
        if domain not in {"WORK", "RHYTHM", "PERFORMANCE"}:
            raise CRSValidationError(f"{node_id}: invalid taxonomy domain {domain!r}")
        if not isinstance(concept_id, str) or not concept_id:
            raise CRSValidationError(f"{node_id}: taxonomy concept_id must be non-empty")
        identity = (domain, concept_id)
        if identity in seen_refs:
            raise CRSValidationError(f"{node_id}: duplicate taxonomy concept reference {identity}")
        seen_refs.add(identity)
        taxonomy_ids.add(concept_id)
    children = node.get("children", [])
    if not isinstance(children, list):
        raise CRSValidationError(f"{node_id}: children must be an array")
    for child in children:
        _walk_source_nodes(child, ids, taxonomy_ids)


def validate_crs_references(instance: dict) -> list[str]:
    """Validate task/source references, task IDs, dependency references and DAG."""
    if not isinstance(instance, dict):
        raise CRSValidationError("CRS instance must be an object")
    hierarchy = instance.get("source_hierarchy")
    if not isinstance(hierarchy, dict):
        raise CRSValidationError("source_hierarchy must be an object")
    source_ids: set[str] = set()
    taxonomy_ids: set[str] = set()
    _walk_source_nodes(hierarchy, source_ids, taxonomy_ids)

    graph = instance.get("realization_graph")
    if not isinstance(graph, dict) or not isinstance(graph.get("tasks"), list):
        raise CRSValidationError("realization_graph.tasks must be an array")
    task_ids: set[str] = set()
    for task in graph["tasks"]:
        task_id = task.get("task_id")
        if not isinstance(task_id, str) or not task_id or task_id in task_ids:
            raise CRSValidationError(f"invalid or duplicate task id: {task_id!r}")
        task_ids.add(task_id)
        refs = task.get("source_node_refs", [])
        if not refs or any(ref not in source_ids for ref in refs):
            raise CRSValidationError(f"{task_id}: unresolved source_node_refs")
        provenance = task.get("provenance")
        if not isinstance(provenance, dict):
            raise CRSValidationError(f"{task_id}: provenance is required")
        source_refs = provenance.get("source_refs", [])
        if not isinstance(source_refs, list) or any(not isinstance(ref, str) for ref in source_refs):
            raise CRSValidationError(f"{task_id}: provenance.source_refs must be an array of strings")
        if taxonomy_ids.intersection(source_refs):
            raise CRSValidationError(
                f"{task_id}: taxonomy concept IDs must not be stored as evidence/source_refs"
            )

    edges = graph.get("dependency_edges", [])
    if not isinstance(edges, list):
        raise CRSValidationError("realization_graph.dependency_edges must be an array")
    adjacency = {task_id: [] for task_id in task_ids}
    seen_edges = set()
    allowed_relations = {"precedes", "requires", "synchronizes_with"}
    indegree = {task_id: 0 for task_id in task_ids}
    for edge in edges:
        if not isinstance(edge, dict):
            raise CRSValidationError("dependency edges must be objects")
        source = edge.get("from_task_id")
        target = edge.get("to_task_id")
        relation = edge.get("relation")
        if relation not in allowed_relations:
            raise CRSValidationError(f"unsupported dependency relation: {relation!r}")
        identity = (source, target, relation)
        if identity in seen_edges:
            raise CRSValidationError(f"duplicate dependency edge: {identity}")
        seen_edges.add(identity)
        if source not in task_ids or target not in task_ids:
            raise CRSValidationError(f"dependency edge references unknown task: {edge}")
        adjacency[source].append(target)
        indegree[target] += 1

    queue = [task_id for task_id, degree in indegree.items() if degree == 0]
    visited = 0
    while queue:
        current = queue.pop()
        visited += 1
        for target in adjacency[current]:
            indegree[target] -= 1
            if indegree[target] == 0:
                queue.append(target)
    if visited != len(task_ids):
        raise CRSValidationError("realization dependency graph contains a cycle")
    return []


def validate_crs_instance(
    instance: dict,
    *,
    schema_directory: str | Path | None = None,
    check_schema: bool = True,
) -> list[str]:
    """Validate against the local CRS Core and calligraphy profile schemas.

    Requires the optional 'jsonschema' package for Draft 2020-12 validation.
    Structural cross-reference validation is always performed.
    """
    validate_crs_references(instance)
    try:
        from jsonschema import Draft202012Validator
        from referencing import Registry, Resource
    except ImportError as exc:
        raise RuntimeError(
            "Draft 2020-12 validation requires the 'jsonschema' package"
        ) from exc

    root = Path(schema_directory) if schema_directory else Path(__file__).parent / "schemas"
    core_path = root / "crs-core.schema.json"
    profile_path = root / "profiles" / "calligraphy-realization.schema.json"
    core = json.loads(core_path.read_text(encoding="utf-8"))
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    if check_schema:
        Draft202012Validator.check_schema(core)
        Draft202012Validator.check_schema(profile)
    registry = (
        Registry()
        .with_resource(core["$id"], Resource.from_contents(core))
        .with_resource(profile["$id"], Resource.from_contents(profile))
    )
    validator = Draft202012Validator(profile, registry=registry)
    errors = sorted(validator.iter_errors(instance), key=lambda error: list(error.absolute_path))
    hierarchy = instance.get("realization_hierarchy", {})
    for item in hierarchy.get("resolved_components", []):
        if item.get("status") == "resolved" and not item.get("components"):
            raise CRSValidationError("resolved component record must contain evidence-backed components")
        if item.get("status") not in {"resolved", "unresolved", "whole_character_fallback"}:
            raise CRSValidationError("unsupported resolved component status")
    resolved_layout = hierarchy.get("resolved_layout")
    if isinstance(resolved_layout, dict):
        for page in resolved_layout.get("pages", []):
            for line in page.get("lines", []):
                for char in line.get("characters", []):
                    size = char.get("size", {})
                    if size.get("relative_scale") is not None and size["relative_scale"] <= 0:
                        raise CRSValidationError("resolved character relative_scale must be positive")
    if errors:
        details = [
            f"{'/'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
            for error in errors
        ]
        raise CRSValidationError("CRS schema validation failed:\n" + "\n".join(details))
    return []
