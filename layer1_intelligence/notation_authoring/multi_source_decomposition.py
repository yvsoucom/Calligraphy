"""Resolve exact-glyph IDS structures from explicitly license-cleared snapshots.

Only exact-glyph entries from MIT, CC0 or Public-Domain source datasets can enter
MIT-distributed score instances. Source trust selects a preferred description
only after exact glyph and regional scope matching. This module does not infer
calligraphic stroke ownership or character-form class.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

IDC_ARITY = {
    "⿰": 2, "⿱": 2, "⿴": 2, "⿵": 2, "⿶": 2, "⿷": 2,
    "⿸": 2, "⿹": 2, "⿺": 2, "⿻": 2, "⿼": 2, "⿽": 2,
    "⿲": 3, "⿳": 3,
}
IDC_POSITION = {
    "⿰": ["left", "right"], "⿱": ["top", "bottom"],
    "⿲": ["left", "middle", "right"], "⿳": ["top", "middle", "bottom"],
    "⿴": ["enclosing", "enclosed"], "⿵": ["enclosing", "enclosed"],
    "⿶": ["enclosing", "enclosed"], "⿷": ["enclosing", "enclosed"],
    "⿸": ["enclosing", "enclosed"], "⿹": ["enclosing", "enclosed"],
    "⿺": ["enclosing", "enclosed"], "⿻": ["overlay", "underlay"],
    "⿼": ["enclosing", "enclosed"], "⿽": ["enclosing", "enclosed"],
}
SNAPSHOT_RELATIVE_PATH = Path("sources/calligraphy/decomposition_datasets/li_bai_ids_crosscheck_v1.json")
REGISTRY_RELATIVE_PATH = Path("sources/calligraphy/source_registry/decomposition_datasets.json")


def _read_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot load decomposition source data: {path}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"Decomposition source data must be a JSON object: {path}")
    return data


def _clean_ids(value: str) -> str:
    value = value.strip()
    if value.startswith("^"):
        value = value[1:]
    value = re.sub(r"\$\([^)]*\)$", "", value)
    return value.strip()


def parse_ids_expression(expression: str) -> dict[str, Any] | None:
    """Parse a strict Unicode IDS expression; return None for atomic/unsupported data."""
    value = _clean_ids(expression)
    if not value or value[0] not in IDC_ARITY:
        return None
    cursor = 0

    def parse_node() -> dict[str, Any]:
        nonlocal cursor
        if cursor >= len(value):
            raise ValueError("Truncated IDS expression")
        start = cursor
        char = value[cursor]
        cursor += 1
        if char not in IDC_ARITY:
            return {"glyph": char}
        children = [parse_node() for _ in range(IDC_ARITY[char])]
        return {"glyph": value[start:cursor], "operator": char, "children": children}

    try:
        root = parse_node()
    except (ValueError, RecursionError):
        return None
    if cursor != len(value):
        return None
    return root


def _target_region(language: str | None) -> str | None:
    if language in {"zh-Hans", "zh-CN"}:
        return "G"
    if language in {"zh-Hant", "zh-TW"}:
        return "T"
    if language == "zh-HK":
        return "H"
    return None


def _source_ratings(registry: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {item["id"]: item for item in registry.get("sources", [])
            if isinstance(item, dict) and isinstance(item.get("id"), str)}


def _applicable_variants(source_record: dict[str, Any], region: str | None) -> list[dict[str, Any]]:
    variants = source_record.get("variants")
    if isinstance(variants, list):
        eligible = []
        for item in variants:
            if not isinstance(item, dict) or not isinstance(item.get("ids"), str):
                continue
            regions = item.get("regions", [])
            if region and regions and region != "unspecified" and region not in regions:
                continue
            eligible.append(item)
        return eligible
    expression = source_record.get("ids_expression")
    return [{"ids": expression, "regions": [], "variant_role": "primary"}] if isinstance(expression, str) else []


def _tree_node(parsed: dict[str, Any], occurrence_id: str, path: str = "root") -> dict[str, Any]:
    if "operator" not in parsed:
        return {"node_id": f"{occurrence_id}:ids:{path}", "glyph": parsed["glyph"],
                "decomposition_status": "candidate"}
    operator = parsed["operator"]
    children = []
    for index, child in enumerate(parsed["children"]):
        node = _tree_node(child, occurrence_id, f"{path}.{index + 1}")
        node["position"] = IDC_POSITION[operator][index]
        children.append(node)
    return {
        "node_id": f"{occurrence_id}:ids:{path}", "glyph": parsed["glyph"],
        "relation_operator": operator,
        "operand_order": list(range(1, len(children) + 1)),
        "children": children, "decomposition_status": "candidate",
    }


def apply_multi_source_decomposition(
    score: dict[str, Any], knowledge_root: Path, *, script_profile: str,
    language: str | None = None, enabled: bool = True,
) -> dict[str, Any]:
    """Attach highest-trust exact-glyph IDS as a candidate; preserve all source conflicts."""
    report = {"enabled": enabled, "examined_occurrences": 0, "matched_occurrences": 0,
              "trees_attached": 0, "preexisting_trees_not_overwritten": 0,
              "atomic_or_unexpanded": 0, "unmatched_occurrences": 0,
              "conflict_occurrences": [], "unparsed_source_occurrences": [],
              "source_snapshot": str(SNAPSHOT_RELATIVE_PATH),
              "selection_policy": "exact glyph and applicable region first; highest source-trust rating selects preferred IDS; all alternatives retained; source lineage is not counted as independent votes",
              "limitations": ["IDS describes graphic structure, not calligraphic component theory.",
                              "No stroke ownership, component-local stroke order, or character-form classification is inferred."]}
    if not enabled:
        return report
    snapshot_path = Path(knowledge_root) / SNAPSHOT_RELATIVE_PATH
    registry_path = Path(knowledge_root) / REGISTRY_RELATIVE_PATH
    if not snapshot_path.is_file() or not registry_path.is_file():
        report["status"] = "source_snapshot_unavailable"
        return report
    snapshot = _read_json(snapshot_path)
    registry = _read_json(registry_path)
    ratings = _source_ratings(registry)
    def cleared_license(value: Any) -> bool:
        text = str(value or "").casefold()
        if "public domain" in text or "cc0" in text or "cc-zero" in text:
            return True
        if "mit" not in text:
            return False
        return not any(term in text for term in (
            "gpl", "lgpl", "agpl", "cc by", "cc-by", "sharealike", "unknown",
            "inspect and preserve", "select and preserve", "separate terms", "data license",
        ))
    licensed_source_ids = {
        item.get("id") for item in registry.get("sources", [])
        if isinstance(item, dict) and item.get("id") and cleared_license(item.get("license"))
    }
    entries = []
    excluded_source_ids = set()
    for raw_entry in snapshot.get("entries", []):
        if not isinstance(raw_entry, dict):
            continue
        entry = dict(raw_entry)
        eligible = []
        for source_item in raw_entry.get("sources", []):
            if not isinstance(source_item, dict):
                continue
            source_id = source_item.get("source_id")
            if source_id in licensed_source_ids:
                eligible.append(source_item)
            elif source_id:
                excluded_source_ids.add(source_id)
        entry["sources"] = eligible
        if eligible:
            entries.append(entry)
    report["license_policy"] = "Only explicit MIT, CC0 or Public-Domain source datasets may contribute records to an MIT-distributed score."
    report["excluded_non_mit_source_ids"] = sorted(excluded_source_ids)
    index = {item.get("glyph"): item for item in entries if isinstance(item, dict)}
    region = _target_region(language)
    provenance = score.setdefault("provenance", [])
    for source_id in ("cjkvi_ids", "babelstone_ids", "yi_bai_ids"):
        metadata = ratings.get(source_id)
        if metadata and not any(
            isinstance(item, dict) and item.get("provenance_id") == f"prov-decomposition-{source_id}"
            for item in provenance
        ):
            provenance.append({
                "provenance_id": f"prov-decomposition-{source_id}",
                "epistemic_status": "sourced",
                "source": metadata.get("name", source_id),
                "description": (
                    f"Exact-glyph IDS source snapshot {snapshot.get('snapshot_id', 'unknown')}; "
                    f"upstream revision {snapshot.get('sources', {}).get(source_id, {}).get('revision', 'unspecified')}; "
                    "source trust rating is suitability metadata, not per-entry certainty."
                ),
            })

    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                report["examined_occurrences"] += 1
                preexisting_tree = isinstance(character.get("component_tree"), dict)
                glyph = character.get("glyph")
                entry = index.get(glyph)
                if not entry:
                    report["unmatched_occurrences"] += 1
                    continue
                report["matched_occurrences"] += 1
                source_candidates = []
                source_assertions = []
                retained_records = []
                for source_item in entry.get("sources", []):
                    if not isinstance(source_item, dict):
                        continue
                    source_id = source_item.get("source_id")
                    metadata = ratings.get(source_id, {})
                    rating = metadata.get("trust_rating", 0)
                    for variant in _applicable_variants(source_item, region):
                        ids = variant["ids"]
                        retained_records.append({
                            "glyph": glyph,
                            "unicode_codepoint": f"U+{ord(glyph):04X}",
                            "record_url": source_item.get("source_url", metadata.get("url", "https://example.invalid/")),
                            "retrieved_at": snapshot.get("retrieved_at", "unknown"),
                            "ids_expression": ids,
                            "content_sha256": source_item.get("snapshot_sha256"),
                            "source_profile": source_id or "unknown",
                        })
                        parsed = parse_ids_expression(ids) if variant.get("usable_for_tree", True) else None
                        if parsed:
                            source_candidates.append({
                                "source_id": source_id, "rating": rating,
                                "ids": ids, "parsed": parsed,
                                "regions": variant.get("regions", []),
                                "lineage": metadata.get("lineage", ""),
                            })
                            assertion_status = "parsed_decomposition"
                        else:
                            cleaned = _clean_ids(ids)
                            assertion_status = (
                                "atomic_or_unexpanded"
                                if cleaned == glyph or not any(operator in cleaned for operator in IDC_ARITY)
                                else "unparsed_source_expression"
                            )
                        source_assertions.append({
                            "source_id": source_id, "rating": rating,
                            "ids": ids, "evidence_status": assertion_status,
                            "regions": variant.get("regions", []),
                        })

                normalized = {json.dumps(item["parsed"], ensure_ascii=False, sort_keys=True)
                              for item in source_candidates}
                has_structural_conflict = len(normalized) > 1
                has_atomic_conflict = (
                    bool(source_candidates)
                    and any(item["evidence_status"] == "atomic_or_unexpanded"
                            for item in source_assertions)
                )
                has_unparsed_alternative = any(
                    item["evidence_status"] == "unparsed_source_expression"
                    for item in source_assertions
                )
                has_unparsed_vs_atomic_conflict = (
                    not source_candidates
                    and any(item["evidence_status"] == "atomic_or_unexpanded" for item in source_assertions)
                    and any(item["evidence_status"] == "unparsed_source_expression" for item in source_assertions)
                )
                has_conflict = has_structural_conflict or has_atomic_conflict or has_unparsed_vs_atomic_conflict
                if has_unparsed_alternative:
                    report["unparsed_source_occurrences"].append({
                        "character_id": character.get("character_id"), "glyph": glyph,
                        "sources": [{"source_id": item["source_id"], "rating": item["rating"],
                                     "ids": item["ids"]} for item in source_assertions
                                    if item["evidence_status"] == "unparsed_source_expression"],
                        "status": "preserved_raw; not interpreted as a confirmed conflict",
                    })

                if not source_candidates:
                    report["atomic_or_unexpanded"] += 1
                    if has_conflict:
                        report["conflict_occurrences"].append({
                            "character_id": character.get("character_id"), "glyph": glyph,
                            "selected_source": None, "selected_rating": None,
                            "alternatives": source_assertions,
                            "resolution": "conflict_retained; no parseable highest-trust tree available; no tree emitted",
                        })
                    continue

                source_candidates.sort(key=lambda item: (item["rating"], item["source_id"]), reverse=True)
                winner = source_candidates[0]
                if has_conflict:
                    report["conflict_occurrences"].append({
                        "character_id": character.get("character_id"), "glyph": glyph,
                        "selected_source": winner["source_id"], "selected_rating": winner["rating"],
                        "alternatives": source_assertions,
                        "resolution": "highest_rated_applicable_parseable_source_selected; all source assertions retained",
                    })
                if preexisting_tree:
                    report["preexisting_trees_not_overwritten"] += 1
                    continue  # explicit or reviewed exact-scope trees outrank IDS candidates
                occurrence_id = character.get("character_id", f"character-{ord(glyph):X}")
                tree = _tree_node(winner["parsed"], occurrence_id)
                # Root glyph identifies the exact character occurrence; the
                # selected IDS expression remains in the attributed source records.
                tree["glyph"] = glyph
                tree["source_refs"] = [f"knowledge.source.{winner['source_id']}"]
                tree["provenance_refs"] = [f"prov-decomposition-{winner['source_id']}"]
                tree["notes"] = (
                    f"Candidate IDS selected from {winner['source_id']} (source rating "
                    f"{winner['rating']}/5) for exact glyph {glyph}. "
                    + ("Conflicting source expressions are retained in source_records; "
                       "selection does not prove calligraphic component membership. " if has_conflict else "")
                    + "No stroke ownership or character-form class is inferred."
                )
                character["component_tree"] = {
                    "notation": "unicode_ids", "analysis_kind": "external_graphic_structure",
                    "glyph_form_ref": f"source-snapshot:{snapshot.get('snapshot_id', 'unknown')}:{glyph}",
                    "script_profile": script_profile,
                    "source_profile": "multi-source IDS comparison; source trust used only for preferred representation",
                    "root": tree,
                    "source_refs": sorted({f"knowledge.source.{item['source_id']}" for item in source_assertions}),
                    "source_records": retained_records,
                    "provenance_refs": sorted({f"prov-decomposition-{item['source_id']}" for item in source_assertions}),
                    "notes": tree["notes"],
                }
                report["trees_attached"] += 1
    report["status"] = "completed"
    report["source_ids"] = sorted({item.get("source_id") for entry in entries
                                   for item in entry.get("sources", []) if item.get("source_id")})
    return report
