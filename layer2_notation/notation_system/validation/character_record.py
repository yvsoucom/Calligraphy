# Copyright (c) 2025-2026 Lican Huang.
# Licensed under the MIT License.

"""Semantic validation for structure-first CWSR character notation records."""

from __future__ import annotations

from collections import Counter
from typing import Any


def validate_character_record(record: dict[str, Any]) -> list[str]:
    """Return semantic validation errors for a CWSR character notation record.

    JSON Schema validation checks field shapes. This function checks cross-field
    invariants that JSON Schema cannot conveniently express, especially the
    relationship between component-local stroke order and the global sequence.
    """
    errors: list[str] = []
    structure = record.get("structure") or {}
    sequence = record.get("stroke_sequence") or {}
    components = structure.get("components") or []
    events = sequence.get("events") or []

    event_ids = [event.get("event_id") for event in events]
    if any(not event_id for event_id in event_ids):
        errors.append("Every stroke event must have a non-empty event_id.")
    if len(event_ids) != len(set(event_ids)):
        errors.append("Stroke event IDs must be unique.")

    indexes = [event.get("sequence_index") for event in events]
    expected_indexes = list(range(1, len(events) + 1))
    if indexes != expected_indexes:
        errors.append("Global sequence_index values must be consecutive from 1 and match event array order.")

    component_ids = [component.get("component_id") for component in components]
    if any(not component_id for component_id in component_ids):
        errors.append("Every component must have a non-empty component_id.")
    if len(component_ids) != len(set(component_ids)):
        errors.append("Component IDs must be unique.")

    component_by_id = {
        component.get("component_id"): component
        for component in components
        if component.get("component_id")
    }
    for component in components:
        parent_id = component.get("parent_component_id")
        if parent_id and parent_id not in component_by_id:
            errors.append(
                f"Component {component.get('component_id')} references missing parent {parent_id}."
            )

    # Parent relationships must form a forest, not a cycle.
    for component_id in component_by_id:
        seen: set[str] = set()
        current = component_id
        while current:
            if current in seen:
                errors.append(f"Component hierarchy contains a cycle involving {current}.")
                break
            seen.add(current)
            parent = component_by_id.get(current, {}).get("parent_component_id")
            current = parent if parent in component_by_id else None

    children = Counter(
        component.get("parent_component_id")
        for component in components
        if component.get("parent_component_id")
    )
    assigned: list[str] = []
    global_position = {event_id: index for index, event_id in enumerate(event_ids)}

    for component in components:
        component_id = component.get("component_id", "<missing>")
        member_ids = component.get("stroke_event_ids") or []
        internal_order = component.get("internal_order") or []

        if children[component_id] and (member_ids or internal_order):
            errors.append(
                f"Non-leaf component {component_id} must not directly own stroke events; assign them to leaf components."
            )

        if len(member_ids) != len(set(member_ids)):
            errors.append(f"Component {component_id} contains duplicate stroke_event_ids.")
        if len(internal_order) != len(set(internal_order)):
            errors.append(f"Component {component_id} contains duplicate internal_order entries.")
        if set(member_ids) != set(internal_order):
            errors.append(
                f"Component {component_id} stroke_event_ids and internal_order must contain the same events."
            )

        unknown = (set(member_ids) | set(internal_order)) - set(event_ids)
        if unknown:
            errors.append(
                f"Component {component_id} references undefined stroke events: {', '.join(sorted(unknown))}."
            )

        if not unknown and internal_order:
            expected_local_order = sorted(internal_order, key=global_position.__getitem__)
            if internal_order != expected_local_order:
                errors.append(
                    f"Component {component_id} internal_order conflicts with the global character sequence."
                )

        assigned.extend(member_ids)

    unassigned = structure.get("unassigned_stroke_event_ids") or []
    if len(unassigned) != len(set(unassigned)):
        errors.append("unassigned_stroke_event_ids must not contain duplicates.")
    unknown_unassigned = set(unassigned) - set(event_ids)
    if unknown_unassigned:
        errors.append(
            "Unassigned list references undefined stroke events: "
            + ", ".join(sorted(unknown_unassigned))
            + "."
        )
    assigned.extend(unassigned)

    counts = Counter(assigned)
    duplicated_assignments = sorted(event_id for event_id, count in counts.items() if count > 1)
    if duplicated_assignments:
        errors.append(
            "Each stroke event must belong to exactly one leaf component or be explicitly unassigned; "
            "duplicate assignments: "
            + ", ".join(duplicated_assignments)
            + "."
        )

    missing = sorted(set(event_ids) - set(assigned))
    if missing:
        errors.append(
            "Every global stroke event must be assigned to a component or explicitly unassigned: "
            + ", ".join(missing)
            + "."
        )

    return errors


def validate_score_character(character: dict[str, Any], *, require_component_membership: bool = False) -> list[str]:
    """Validate the current CWSR score-instance character representation.

    This adapter lets existing score instances adopt the same ordering checks
    before they are migrated to the standalone character-record schema.
    """
    errors: list[str] = []
    plan = character.get("stroke_plan") or {}
    events = plan.get("stroke_events") or []
    event_ids = [event.get("stroke_id") for event in events]
    glyph = character.get("glyph", "<unknown>")

    if any(not event_id for event_id in event_ids):
        errors.append(f"{glyph}: every stroke event must have a non-empty stroke_id.")
    if len(event_ids) != len(set(event_ids)):
        errors.append(f"{glyph}: stroke event IDs must be unique.")

    indexes = [event.get("sequence_index") for event in events]
    if indexes != list(range(1, len(events) + 1)):
        errors.append(f"{glyph}: global stroke sequence indexes must be consecutive from 1.")

    structure = character.get("structure") or {}
    memberships = structure.get("component_event_membership") or []
    if require_component_membership and not memberships:
        errors.append(f"{glyph}: component event membership is required.")

    if memberships:
        positions = {event_id: index for index, event_id in enumerate(event_ids)}
        assigned: list[str] = []
        for component in memberships:
            component_id = component.get("component_id", "<unknown>")
            member_ids = component.get("stroke_event_ids") or []
            internal_order = component.get("internal_order") or []
            if len(member_ids) != len(set(member_ids)):
                errors.append(f"{glyph}/{component_id}: duplicate component event membership.")
            if set(member_ids) != set(internal_order):
                errors.append(
                    f"{glyph}/{component_id}: membership and internal order must contain the same events."
                )
            unknown = (set(member_ids) | set(internal_order)) - set(event_ids)
            if unknown:
                errors.append(
                    f"{glyph}/{component_id}: references undefined events: {', '.join(sorted(unknown))}."
                )
            elif internal_order != sorted(internal_order, key=positions.__getitem__):
                errors.append(
                    f"{glyph}/{component_id}: internal order conflicts with global stroke sequence."
                )
            assigned.extend(member_ids)

        counts = Counter(assigned)
        duplicates = sorted(event_id for event_id, count in counts.items() if count > 1)
        if duplicates:
            errors.append(
                f"{glyph}: events assigned to multiple components: {', '.join(duplicates)}."
            )
        missing = sorted(set(event_ids) - set(assigned))
        if missing:
            errors.append(
                f"{glyph}: component membership omits stroke events: {', '.join(missing)}."
            )

    return errors
