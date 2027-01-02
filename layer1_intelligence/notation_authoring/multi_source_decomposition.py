"""Retrieve exact-glyph IDS candidates from remote references on demand.

The canonical Layer-2 character corpus is checked first. External IDS is consulted
only when the exact Unicode character is absent from that corpus. Retrieved IDS
is converted into candidate component elements; raw dataset rows are never
persisted in the repository or copied into score source records.

CHISE-IDS and CJKVI ids.txt share lineage: CJKVI documents ids.txt as CHISE-derived.
Agreement between them is therefore one lineage, not independent corroboration.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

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
REGISTRY_RELATIVE_PATH = Path("sources/calligraphy/source_registry/decomposition_datasets.json")
CORPUS_INDEX_RELATIVE_PATH = Path("layer2_notation/character_corpus/indexes/index.json")

CHISE_REVISION = "0b45762b5728783fc2bc58a1e3c57ba0a7c5fcfc"
CJKVI_REVISION = "86b4d16159f0079437870408f0ca186e529015db"
CHISE_RAW_BASE = f"https://raw.githubusercontent.com/chise/ids/{CHISE_REVISION}/"
CJKVI_IDS_URL = (
    f"https://raw.githubusercontent.com/cjkvi/cjkvi-ids/{CJKVI_REVISION}/ids.txt"
)

# Source files are selected by codepoint range; no complete dataset is checked in.
CHISE_FILE_RANGES = (
    (0x3400, 0x4DB5, "IDS-UCS-Ext-A.txt"),
    (0x4E00, 0x9FA5, "IDS-UCS-Basic.txt"),
    (0xF900, 0xFA2D, "IDS-UCS-Compat.txt"),
    (0x20000, 0x21FFF, "IDS-UCS-Ext-B-1.txt"),
    (0x22000, 0x23FFF, "IDS-UCS-Ext-B-2.txt"),
    (0x24000, 0x25FFF, "IDS-UCS-Ext-B-3.txt"),
    (0x26000, 0x27FFF, "IDS-UCS-Ext-B-4.txt"),
    (0x28000, 0x29FFF, "IDS-UCS-Ext-B-5.txt"),
    (0x2A000, 0x2A6D6, "IDS-UCS-Ext-B-6.txt"),
    (0x2A700, 0x2B738, "IDS-UCS-Ext-C.txt"),
    (0x2B740, 0x2B81D, "IDS-UCS-Ext-D.txt"),
    (0x2B820, 0x2CEA1, "IDS-UCS-Ext-E.txt"),
    (0x2CEB0, 0x2EBE0, "IDS-UCS-Ext-F.txt"),
    (0x30000, 0x3134A, "IDS-UCS-Ext-G.txt"),
    (0x31350, 0x323AF, "IDS-UCS-Ext-H.txt"),
    (0x2EBF0, 0x2EE5D, "IDS-UCS-Ext-I.txt"),
    (0x2F800, 0x2FA1D, "IDS-UCS-Compat-Supplement.txt"),
)

SourceFetcher = Callable[[str], str]


def _read_json(path: Path) -> dict[str, Any] | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None
    return value if isinstance(value, dict) else None


def _fetch_text(url: str, *, timeout: float = 8.0) -> str:
    request = Request(url, headers={"User-Agent": "Calligraphy-CWSR-IDS-Resolver/1.0"})
    with urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8")


def parse_ids_expression(expression: str) -> dict[str, Any] | None:
    """Parse a strict Unicode IDS expression; unsupported extensions stay unresolved."""
    value = expression.strip()
    if value.startswith("^"):
        value = value[1:]
    value = re.sub(r"\$\([^)]*\)$", "", value).strip()
    value = re.sub(r"\[[A-Z]+\]$", "", value).strip()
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
    return root if cursor == len(value) else None


def _target_region(language: str | None) -> str | None:
    if language in {"zh-Hans", "zh-CN"}:
        return "G"
    if language in {"zh-Hant", "zh-TW"}:
        return "T"
    if language == "zh-HK":
        return "H"
    return None


def _tree_node(parsed: dict[str, Any], occurrence_id: str, path: str = "root") -> dict[str, Any]:
    if "operator" not in parsed:
        return {
            "node_id": f"{occurrence_id}:ids:{path}",
            "glyph": parsed["glyph"],
            "decomposition_status": "candidate",
        }
    operator = parsed["operator"]
    children = []
    for index, child in enumerate(parsed["children"]):
        node = _tree_node(child, occurrence_id, f"{path}.{index + 1}")
        node["position"] = IDC_POSITION[operator][index]
        children.append(node)
    return {
        "node_id": f"{occurrence_id}:ids:{path}",
        "glyph": operator,
        "relation_operator": operator,
        "operand_order": list(range(1, len(children) + 1)),
        "children": children,
        "decomposition_status": "candidate",
    }


def _canonical_corpus_index(repo_root: Path) -> tuple[dict[str, dict[str, Any]] | None, str]:
    path = repo_root / CORPUS_INDEX_RELATIVE_PATH
    data = _read_json(path)
    if data is None or not isinstance(data.get("entries"), list):
        return None, "unavailable_or_invalid"
    index = {}
    for item in data["entries"]:
        if isinstance(item, dict) and isinstance(item.get("unicode"), str):
            index[item["unicode"].upper()] = item
    return index, "available"


def _canonical_entry_for_glyph(
    glyph: str, index: dict[str, dict[str, Any]]
) -> dict[str, Any] | None:
    return index.get(f"U+{ord(glyph):04X}")


def _canonical_character_instance_for_glyph(
    glyph: str, script_profile: str, repo_root: Path
) -> dict[str, Any] | None:
    """Return a matching reusable Layer-2 character instance, if one exists."""
    path = (
        repo_root / "layer2_notation" / "notation_instance" / "instances"
        / "characters" / f"u{ord(glyph):04x}.json"
    )
    record = _read_json(path)
    if not isinstance(record, dict):
        return None
    identity = record.get("identity")
    profiles = record.get("script_profiles", [])
    if (
        record.get("schema_id") != "cwsr.character"
        or not isinstance(identity, dict)
        or identity.get("glyph") != glyph
        or not isinstance(profiles, list)
        or script_profile not in profiles
    ):
        return None
    return record


def _chise_url_for_glyph(glyph: str) -> str | None:
    codepoint = ord(glyph)
    if codepoint in {0xFA1F, 0xFA23}:
        return CHISE_RAW_BASE + "IDS-UCS-Ext-A.txt"
    for first, last, filename in CHISE_FILE_RANGES:
        if first <= codepoint <= last:
            return CHISE_RAW_BASE + filename
    return None


def _parse_source_lines(
    text: str, glyph: str, *, source_id: str, url: str,
    revision: str, lineage_group: str, license_text: str,
) -> list[dict[str, Any]]:
    codepoint = ord(glyph)
    wanted_codepoints = {f"U+{codepoint:04X}"}
    if codepoint > 0xFFFF:
        wanted_codepoints.add(f"U-{codepoint:08X}")
    records = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line or line.startswith("#") or line.startswith(";;"):
            continue
        fields = line.split("\t")
        if len(fields) < 3 or fields[0].upper() not in wanted_codepoints or fields[1] != glyph:
            continue
        for column, raw_expression in enumerate(fields[2:], start=3):
            apparent = raw_expression.startswith("@apparent=")
            expression = raw_expression[len("@apparent="):] if apparent else raw_expression
            expression = expression.strip()
            if not expression:
                continue
            # Region tags are source annotations, not part of the IDS grammar.
            region_match = re.search(r"\[([A-Z]+)\]$", expression)
            regions = list(region_match.group(1)) if region_match else []
            normalized = re.sub(r"\[[A-Z]+\]$", "", expression).strip()
            parsed = parse_ids_expression(normalized)
            records.append({
                "source_id": source_id,
                "line_number": line_number,
                "column": column,
                "ids_sha256": hashlib.sha256(expression.encode("utf-8")).hexdigest(),
                "parsed": parsed,
                "expression_present": True,
                "variant_role": "apparent" if apparent else ("regional" if regions else "primary"),
                "regions": regions,
                "source_url": url,
                "source_revision": revision,
                "lineage_group": lineage_group,
                "license": license_text,
            })
    return records


def _source_definitions(glyph: str) -> list[dict[str, str]]:
    chise_url = _chise_url_for_glyph(glyph)
    sources = []
    if chise_url:
        sources.append({
            "source_id": "chise_ids",
            "url": chise_url,
            "revision": CHISE_REVISION,
            "lineage_group": "chise_ids",
            "license": "GPL-2.0-or-later; CHISE IDS package license; source data retained as attributed candidate evidence.",
            "trust_rating": "4.7",
        })
    sources.append({
        "source_id": "cjkvi_ids",
        "url": CJKVI_IDS_URL,
        "revision": CJKVI_REVISION,
        "lineage_group": "chise_ids",
        "license": "ids.txt follows CHISE terms (GPL-2.0-or-later); file-specific terms apply.",
        "trust_rating": "4.4",
    })
    return sources


def _registry_metadata(knowledge_root: Path) -> dict[str, dict[str, Any]]:
    data = _read_json(Path(knowledge_root) / REGISTRY_RELATIVE_PATH) or {}
    return {
        item["id"]: item for item in data.get("sources", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }


def _fetch_candidates(
    glyph: str, *, language: str | None, fetcher: SourceFetcher,
    cache: dict[str, str],
) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    region = _target_region(language)
    candidates: list[dict[str, Any]] = []
    source_status: list[dict[str, str]] = []
    for source in _source_definitions(glyph):
        try:
            if source["url"] not in cache:
                cache[source["url"]] = fetcher(source["url"])
            records = _parse_source_lines(
                cache[source["url"]], glyph,
                source_id=source["source_id"], url=source["url"],
                revision=source["revision"], lineage_group=source["lineage_group"],
                license_text=source["license"],
            )
            applicable = [
                item for item in records
                if not item["regions"] or not region or region in item["regions"]
            ]
            source_status.append({
                "source_id": source["source_id"],
                "status": "matched" if applicable else ("record_without_applicable_region" if records else "no_exact_record"),
            })
            for item in applicable:
                item["trust_rating"] = float(source["trust_rating"])
                candidates.append(item)
        except (HTTPError, URLError, TimeoutError, OSError, UnicodeError, ValueError) as exc:
            source_status.append({
                "source_id": source["source_id"],
                "status": "unavailable",
                "reason": type(exc).__name__,
            })
    return candidates, source_status


def apply_multi_source_decomposition(
    score: dict[str, Any], knowledge_root: Path, *, script_profile: str,
    language: str | None = None, enabled: bool = True,
    source_fetcher: SourceFetcher | None = None,
    repo_root: Path | None = None,
) -> dict[str, Any]:
    """Attach exact-glyph remote IDS as candidate component elements, corpus-first."""
    report: dict[str, Any] = {
        "enabled": enabled,
        "examined_occurrences": 0,
        "canonical_corpus_hits": 0,
        "canonical_corpus_misses": 0,
        "canonical_character_instance_hits": 0,
        "canonical_character_instance_misses": 0,
        "trees_attached": 0,
        "preexisting_trees_not_overwritten": 0,
        "verified_independent_characters_skipped": 0,
        "atomic_or_unexpanded": 0,
        "unmatched_occurrences": 0,
        "conflict_occurrences": [],
        "source_failures": [],
        "source_status": [],
        "selection_policy": (
            "canonical Layer-2 character corpus and reusable script-scoped character instances "
            "take precedence; remote IDS is queried only when both are absent; highest-rated "
            "applicable parseable candidate "
            "is represented as authored component elements; all alternatives and lineage "
            "are retained; CHISE and CHISE-derived CJKVI are one lineage"
        ),
        "limitations": [
            "IDS describes graphic structure, not calligraphic component theory.",
            "No stroke ownership, component-local stroke order, or character-form class is inferred.",
            "CHISE and CJKVI ids.txt are related sources and are not independent confirmations.",
            "Raw source rows are retrieved transiently and are not bundled or copied into score source_records.",
        ],
    }
    if not enabled:
        report["status"] = "disabled"
        return report

    if repo_root is not None:
        root = Path(repo_root)
    else:
        resolved_knowledge_root = Path(knowledge_root).resolve()
        root = next(
            (
                candidate
                for candidate in (resolved_knowledge_root, *resolved_knowledge_root.parents)
                if (candidate / "layer2_notation" / "character_corpus" / "indexes" / "index.json").is_file()
                or (candidate / "layer2_notation").is_dir()
            ),
            None,
        )
        if root is None:
            for candidate in resolved_knowledge_root.parents:
                if candidate.name == "layer1_intelligence":
                    root = candidate.parent
                    break
    if root is None:
        report["canonical_corpus_status"] = "repository_root_unresolved"
        report["status"] = "canonical_corpus_unavailable"
        return report

    corpus_index, corpus_status = _canonical_corpus_index(root)
    report["canonical_corpus_status"] = corpus_status
    if corpus_index is None:
        # Fail closed: without a working canonical index, do not consult external IDS.
        report["status"] = "canonical_corpus_unavailable"
        return report

    fetcher = source_fetcher or _fetch_text
    network_cache: dict[str, str] = {}
    registry = _registry_metadata(Path(knowledge_root))
    provenance = score.setdefault("provenance", [])
    retrieval_cache: dict[str, tuple[list[dict[str, Any]], list[dict[str, str]]]] = {}

    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                report["examined_occurrences"] += 1
                glyph = character.get("glyph")
                if not isinstance(glyph, str) or len(glyph) != 1:
                    report["unmatched_occurrences"] += 1
                    continue

                canonical_entry = _canonical_entry_for_glyph(glyph, corpus_index)
                canonical_instance = _canonical_character_instance_for_glyph(
                    glyph, script_profile, root
                )
                canonical_found = canonical_entry is not None or canonical_instance is not None
                if canonical_entry is not None:
                    report["canonical_corpus_hits"] += 1
                    character.setdefault("information", {}).setdefault("attributes", {})[
                        "layer2_character_corpus"
                    ] = {
                        "status": "canonical_record_present",
                        "unicode": f"U+{ord(glyph):04X}",
                        "record_path": canonical_entry.get("file"),
                        "source": "layer2_notation/character_corpus",
                        "precedence": "authoritative_over_external_ids_fallback",
                    }
                else:
                    report["canonical_corpus_misses"] += 1
                if canonical_instance is not None:
                    report["canonical_character_instance_hits"] += 1
                    instance_ref = character.setdefault("information", {}).setdefault(
                        "attributes", {}
                    ).setdefault("canonical_layer2_character_instance", {})
                    instance_ref.setdefault("record_id", canonical_instance.get("record_id"))
                    instance_ref.setdefault("schema_version", canonical_instance.get("schema_version"))
                    instance_ref.setdefault("glyph", glyph)
                    instance_ref.setdefault("script_profile", script_profile)
                    instance_ref.setdefault("epistemic_status", canonical_instance.get("epistemic_status"))
                    instance_ref["source"] = "layer2_notation/notation_instance/instances/characters"
                    instance_ref["precedence"] = "authoritative_over_external_ids_fallback"
                else:
                    report["canonical_character_instance_misses"] += 1
                if canonical_found:
                    continue
                form_evidence = character.get("character_form_evidence", {})
                if (character.get("character_form_type") == "independent"
                        and isinstance(form_evidence, dict)
                        and form_evidence.get("evidence_status") == "verified"):
                    report["verified_independent_characters_skipped"] += 1
                    continue
                if glyph not in retrieval_cache:
                    retrieval_cache[glyph] = _fetch_candidates(
                        glyph, language=language, fetcher=fetcher, cache=network_cache,
                    )
                    report["source_status"].append({
                        "glyph": glyph,
                        "sources": retrieval_cache[glyph][1],
                    })
                candidates, source_status = retrieval_cache[glyph]
                if not candidates:
                    report["unmatched_occurrences"] += 1
                    if any(item.get("status") == "unavailable" for item in source_status):
                        report["source_failures"].append({"glyph": glyph, "sources": source_status})
                    continue

                parsed_candidates = [item for item in candidates if item.get("parsed")]
                if not parsed_candidates:
                    report["atomic_or_unexpanded"] += 1
                    continue

                normalized = {
                    json.dumps(item["parsed"], ensure_ascii=False, sort_keys=True)
                    for item in parsed_candidates
                }
                source_ids = sorted({item["source_id"] for item in candidates})
                lineage_groups = sorted({item["lineage_group"] for item in candidates})
                has_conflict = len(normalized) > 1
                parsed_candidates.sort(
                    key=lambda item: (item["trust_rating"], item["source_id"]),
                    reverse=True,
                )
                winner = parsed_candidates[0]

                occurrence_id = character.get("character_id", f"character-{ord(glyph):X}")
                if isinstance(character.get("component_tree"), dict):
                    report["preexisting_trees_not_overwritten"] += 1
                    continue

                tree = _tree_node(winner["parsed"], occurrence_id)
                tree["glyph"] = glyph
                tree["source_refs"] = [f"knowledge.source.{winner['source_id']}"]
                provenance_ids = []
                retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                for source_id in source_ids:
                    source_item = next(item for item in candidates if item["source_id"] == source_id)
                    provenance_id = f"prov-decomposition-{source_id}-{ord(glyph):X}"
                    provenance_ids.append(provenance_id)
                    metadata = registry.get(source_id, {})
                    if not any(
                        isinstance(item, dict) and item.get("provenance_id") == provenance_id
                        for item in provenance
                    ):
                        provenance.append({
                            "provenance_id": provenance_id,
                            "epistemic_status": "sourced",
                            "source": metadata.get("name", source_id),
                            "description": (
                                f"Selective exact-glyph retrieval for {glyph}; revision {source_item['source_revision']}; "
                                f"locator line {source_item['line_number']}, column {source_item['column']}; "
                                f"lineage {source_item['lineage_group']}; terms {source_item['license']}; "
                                f"expression SHA-256 {source_item['ids_sha256']}. "
                                "Structural candidate only; does not verify calligraphic component membership."
                            ),
                            "retrieved_at": retrieved_at,
                            "sha256": source_item["ids_sha256"],
                        })
                tree["provenance_refs"] = provenance_ids
                tree["notes"] = (
                    f"Candidate component structure for exact glyph {glyph}, retrieved from "
                    f"{', '.join(source_ids)}. "
                    + ("Conflicting IDS expressions were retained in the retrieval report. " if has_conflict else "")
                    + "Source lineage groups: " + ", ".join(lineage_groups) + ". "
                    + "No stroke ownership, stroke order, or character-form class is inferred."
                )
                source_records = []
                for item in candidates:
                    source_records.append({
                        "glyph": glyph,
                        "unicode_codepoint": f"U+{ord(glyph):04X}",
                        "record_url": item["source_url"],
                        "retrieved_at": retrieved_at,
                        "content_sha256": item["ids_sha256"],
                        "source_profile": item["source_id"],
                    })
                character["component_tree"] = {
                    "notation": "unicode_ids",
                    "analysis_kind": "external_graphic_structure",
                    "glyph_form_ref": f"selective-retrieval:{glyph}",
                    "script_profile": script_profile,
                    "source_profile": "selective CHISE/CJKVI IDS retrieval; lineage-aware candidate evidence",
                    "root": tree,
                    "source_refs": [f"knowledge.source.{item}" for item in source_ids],
                    "source_records": source_records,
                    "provenance_refs": provenance_ids,
                    "notes": tree["notes"],
                }
                report["trees_attached"] += 1
                if has_conflict:
                    report["conflict_occurrences"].append({
                        "character_id": occurrence_id,
                        "glyph": glyph,
                        "selected_source": winner["source_id"],
                        "alternatives": [
                            {
                                "source_id": item["source_id"],
                                "lineage_group": item["lineage_group"],
                                "expression_sha256": item["ids_sha256"],
                            }
                            for item in candidates
                        ],
                        "resolution": "highest-rated applicable parseable candidate selected; all source assertions retained",
                    })

    report["status"] = "completed"
    matched_source_ids = set()
    for glyph_result in report["source_status"]:
        for source_result in glyph_result.get("sources", []):
            if source_result.get("status") == "matched":
                matched_source_ids.add(source_result["source_id"])
    report["source_ids"] = sorted(matched_source_ids)
    return report
