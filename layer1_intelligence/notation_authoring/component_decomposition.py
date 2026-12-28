"""Evidence-driven recursive decomposition of Chinese character glyphs.

Copyright (c) 2025-2026 Lican Huang
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for details.

Only reviewed exact-scope component records can produce verified nodes.
No geometry, etymology, stroke ownership, or stroke order is inferred.
"""
from __future__ import annotations

import re
from typing import Any

_POSITION_OPERATORS = {
    ("left", "right"): ("⿰", ("left", "right")),
    ("top", "bottom"): ("⿱", ("top", "bottom")),
    ("left", "middle", "right"): ("⿲", ("left", "middle", "right")),
    ("top", "middle", "bottom"): ("⿳", ("top", "middle", "bottom")),
}


def _slug(value: str) -> str:
    return re.sub(r"[^0-9A-Za-z_-]+", "-", value).strip("-") or "node"


def _record_for(glyph: str, records: list[dict[str, Any]], script_profile: str,
                character_form: str | None) -> tuple[dict[str, Any] | None, str]:
    matches = [r for r in records if isinstance(r, dict) and r.get("glyph") == glyph
               and r.get("script_profile") == script_profile
               and (character_form is None or r.get("character_form") == character_form)]
    exact = [r for r in matches if r.get("review_status") == "mapped_reviewed"
             and r.get("verification_status") == "reviewed_exact_scope"]
    if len(exact) == 1:
        return exact[0], "reviewed_exact_scope"
    if len(exact) > 1:
        return None, "ambiguous_exact_records"
    candidates = [r for r in matches if r.get("review_status") == "candidate"
                  or r.get("verification_status") == "not_promoted"]
    if len(candidates) == 1:
        return candidates[0], "candidate"
    if len(candidates) > 1:
        return None, "ambiguous_candidates"
    return None, "no_reviewed_record"


def _depth(node: dict[str, Any]) -> int:
    return 1 + max((_depth(child) for child in node.get("children", [])), default=0)


def build_reviewed_component_tree(glyph: str, records: list[dict[str, Any]], *,
                                  script_profile: str, character_form: str | None = None,
                                  max_depth: int = 12) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    """Build the deepest tree supported by reviewed records; unknown children stay unresolved."""
    visited: set[str] = set()
    sources: set[str] = set()
    root_type = "undetermined"

    def visit(value: str, depth: int) -> tuple[dict[str, Any], str]:
        nonlocal root_type
        if depth > max_depth or value in visited:
            return {"node_id": f"node-{_slug(value)}", "glyph": value,
                    "decomposition_status": "unresolved",
                    "notes": "Recursion depth/cycle guard prevented further decomposition."}, "recursion_guard"
        record, status = _record_for(value, records, script_profile, character_form)
        if record is None:
            return {"node_id": f"node-{_slug(value)}", "glyph": value,
                    "decomposition_status": "unresolved", "notes": status}, status
        visited.add(value)
        refs = sorted({x for x in record.get("source_refs", []) if isinstance(x, str) and x})
        sources.update(refs)
        node_status = "verified_exact_glyph" if status == "reviewed_exact_scope" else "candidate"
        components = record.get("components", [])
        independent = (len(components) == 1 and isinstance(components[0], dict)
                       and components[0].get("role") == "independent_character")
        if depth == 0:
            root_type = "independent" if independent else ("compound" if len(components) >= 2 else "undetermined")
        node = {"node_id": f"node-{_slug(value)}", "glyph": value,
                "decomposition_status": node_status, "source_refs": refs}
        if independent or len(components) <= 1:
            visited.remove(value)
            return node, status
        positions = tuple(item.get("position") for item in components if isinstance(item, dict))
        spec = _POSITION_OPERATORS.get(positions)
        if spec is None or len(positions) != len(components):
            node["notes"] = "Recorded component positions do not map unambiguously to a supported IDS operator."
            visited.remove(value)
            return node, "position_operator_unresolved"
        operator, ordered_positions = spec
        children = []
        for index, component in enumerate(components):
            child_glyph = component.get("glyph")
            if not isinstance(child_glyph, str) or not child_glyph:
                visited.remove(value)
                return node, "incomplete_component_record"
            child, _ = visit(child_glyph, depth + 1)
            child["position"] = ordered_positions[index]
            children.append(child)
        node.update({"relation_operator": operator,
                     "operand_order": list(range(1, len(children) + 1)),
                     "children": children})
        visited.remove(value)
        return node, status

    root, root_status = visit(glyph, 0)
    if root_status in {"no_reviewed_record", "ambiguous_exact_records", "ambiguous_candidates"}:
        return None, {"status": root_status, "glyph": glyph}
    if root_type == "undetermined" or (root_type == "compound" and not root.get("children")):
        return None, {"status": "compound_position_unresolved" if root_status == "position_operator_unresolved" else root_status,
                      "glyph": glyph, "notes": root.get("notes", "")}
    tree = {"notation": "unicode_ids", "analysis_kind": "external_graphic_structure",
            "glyph_form_ref": f"reviewed-component-record:{glyph}:{script_profile}",
            "script_profile": script_profile, "source_profile": "reviewed exact-scope component evidence corpus",
            "character_form_type": root_type, "root": root, "source_refs": sorted(sources)}
    return tree, {"status": "attached", "character_form_type": root_type,
                  "root_decomposition_status": root.get("decomposition_status"),
                  "source_refs": sorted(sources), "recursive_depth": _depth(root)}


def apply_reviewed_component_trees(score: dict[str, Any], records: list[dict[str, Any]], *,
                                   script_profile: str, character_form: str | None = None,
                                   enabled: bool = True) -> dict[str, Any]:
    """Attach reviewed trees to occurrences not already supplied explicit trees."""
    report = {"enabled": enabled, "examined_occurrences": 0, "attached_occurrences": 0,
              "independent_characters": 0, "compound_characters": 0,
              "unresolved_or_candidate": [],
              "policy": "recursive reviewed-record lookup only; no inferred geometry or stroke ownership"}
    if not enabled:
        return report
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                report["examined_occurrences"] += 1
                if isinstance(character.get("component_tree"), dict):
                    continue
                glyph = character.get("glyph")
                tree, result = build_reviewed_component_tree(
                    glyph, records, script_profile=script_profile, character_form=character_form)
                if tree is None:
                    if result.get("status") != "no_reviewed_record":
                        report["unresolved_or_candidate"].append(
                            {"character_id": character.get("character_id"), "glyph": glyph, **result})
                    continue
                occurrence_id = character.get("character_id", "character")
                def namespace(node: dict[str, Any], path: str = "root") -> None:
                    node["node_id"] = f"{occurrence_id}:reviewed-tree:{path}:{node['node_id']}"
                    for i, child in enumerate(node.get("children", []), 1):
                        namespace(child, f"{path}.{i}")
                namespace(tree["root"])
                character["component_tree"] = tree
                report["attached_occurrences"] += 1
                report["independent_characters" if tree["character_form_type"] == "independent"
                       else "compound_characters"] += 1
    return report
