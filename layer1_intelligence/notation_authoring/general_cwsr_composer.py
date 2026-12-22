"""General-purpose CWSR v1.2.1 authoring pipeline.

This composer turns user-supplied text and explicit authoring choices into a
canonical score. It retrieves Layer-1 records for coverage/review, but never
promotes an unverified record into stroke notation automatically.
"""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable
from jsonschema import Draft202012Validator

try:
    from layer1_intelligence.notation_authoring.hierarchical_knowledge_analysis import (
        build_hierarchical_analysis_plan,
    )
    from layer1_intelligence.knowledge.knowledge_discovery import (
        assess_local_knowledge_coverage, build_web_search_queries,
        execute_web_discovery, load_reviewed_knowledge,
    )
except ImportError:
    from hierarchical_knowledge_analysis import build_hierarchical_analysis_plan
    from layer1_intelligence.knowledge.knowledge_discovery import (
        assess_local_knowledge_coverage, build_web_search_queries,
        load_reviewed_knowledge,
    )

try:
    from layer2_notation.notation_system.validation.taxonomy_loader import (
        load_all_domain_taxonomies, load_taxonomy_manifest,
    )
    from layer2_notation.notation_system.validation.score_semantic_validator import validate_score
except ImportError:  # module execution from package root is preferred
    from taxonomy_loader import load_all_domain_taxonomies, load_taxonomy_manifest
    from score_semantic_validator import validate_score

REPO_ROOT = Path(__file__).resolve().parents[2]
KNOWLEDGE_ROOT = REPO_ROOT / "layer1_intelligence" / "knowledge"
SCRIPT_PROFILES = {"kaishu", "xingshu", "caoshu", "lishu", "zhuanshu", "other"}
SCRIPT_NAMES = {"kaishu": {"kaishu", "楷书", "楷書"}, "xingshu": {"xingshu", "行书", "行書"}, "caoshu": {"caoshu", "草书", "草書"}, "lishu": {"lishu", "隶书", "隸書"}, "zhuanshu": {"zhuanshu", "篆书", "篆書"}, "other": {"other"}}
SCHEMA_ID = "cwsr.calligraphy_score"
SCHEMA_VERSION = "1.2.1"
SCHEMA_PATH = REPO_ROOT / "layer2_notation" / "notation_system" / "schemas" / "cwsr-score-v1.2.1.schema.json"


@dataclass
class AuthoringRequest:
    text: str
    script_profile: str
    title: str | None = None
    language: str | None = None
    style: str | None = None
    exemplar: str | None = None
    creator: str | None = None
    score_id: str | None = None
    score_version: str = "1.2.1-draft"
    composition: dict[str, Any] = field(default_factory=dict)
    rhythm: dict[str, Any] | None = None
    performance: dict[str, Any] | None = None
    page_work_relations: list[dict[str, Any]] = field(default_factory=list)
    line_work_relations: dict[int, list[dict[str, Any]]] = field(default_factory=dict)
    line_rhythm_relations: dict[int, list[dict[str, Any]]] = field(default_factory=dict)
    source_refs: list[str] = field(default_factory=list)
    knowledge_roots: list[str] = field(default_factory=list)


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


def parse_text(text: str) -> list[str]:
    """Split only on explicit line breaks; preserve punctuation and blank lines."""
    if not isinstance(text, str) or not text:
        raise ValueError("text must be a non-empty string")
    # Normalize platform line endings only. Do not trim, reflow, or remove punctuation.
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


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
    glyphs = {ch for ch in request.text if not ch.isspace() and not ch in "，。！？；：、,.!?;:"}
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
        raise ValueError(f"Unsupported script_profile {request.script_profile!r}; choose one of {sorted(SCRIPT_PROFILES)}")
    if not request.text:
        raise ValueError("text must not be empty")
    if request.rhythm is not None and not isinstance(request.rhythm, dict):
        raise ValueError("rhythm must be an authored CWSR rhythm object")
    if request.performance is not None and not isinstance(request.performance, dict):
        raise ValueError("performance must be an authored CWSR performance object")


def compose_score(
    request: AuthoringRequest,
    *,
    allow_proposed: bool = True,
    knowledge_root: Path | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Compose and validate one generic CWSR v1.2.1 score plus coverage report."""
    _validate_request(request)
    lines = parse_text(request.text)
    work_slug = _slug(request.title or request.text[:32])
    work_id = f"work-{work_slug}"
    page = {
        "page_id": "page-1",
        "page_index": 1,
        "lines": [],
    }
    page_attributes = {
        key: request.composition[key]
        for key in ("orientation", "density")
        if key in request.composition
    }
    if page_attributes:
        page["information"] = {"attributes": page_attributes}
    for line_index, line_text in enumerate(lines, start=1):
        line_id = f"line-{line_index}"
        chars = []
        for char_index, glyph in enumerate(line_text, start=1):
            chars.append({
                "character_id": f"{line_id}-char-{char_index}",
                "character_index": char_index,
                "glyph": glyph,
                "information": {
                    "epistemic_status": "authored",
                    "notes": "Text unit copied from user-supplied content; glyph identity is not a stroke transcription.",
                },
            })
        page["lines"].append({
            "line_id": line_id,
            "line_index": line_index,
            "text": line_text,
            "characters": chars,
        })
    # Pairwise relations are accepted only as explicit author input; the composer
    # never derives them from adjacency or font metrics.
    if request.page_work_relations:
        page["work_relations"] = request.page_work_relations
    for line_index, relations in request.line_work_relations.items():
        index = int(line_index)
        if index < 1 or index > len(page["lines"]):
            raise ValueError(f"line_work_relations references unknown line index {index}")
        page["lines"][index - 1]["work_relations"] = relations
    for line_index, relations in request.line_rhythm_relations.items():
        index = int(line_index)
        if index < 1 or index > len(page["lines"]):
            raise ValueError(f"line_rhythm_relations references unknown line index {index}")
        page["lines"][index - 1].setdefault("rhythm", {})["relations"] = relations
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
    work: dict[str, Any] = {
        "work_id": work_id,
        "title": request.title or work_slug,
        "text": request.text,
        "information": {
            "epistemic_status": "authored",
            "notes": "Text structure preserves user-provided line breaks and punctuation.",
            "attributes": {
                key: value for key, value in (
                    ("requested_style", request.style),
                    ("requested_exemplar", request.exemplar),
                ) if value is not None
            },
        },
        "pages": [page],
    }
    if request.composition:
        # Composition is authored intent. It is stored only if the caller supplies
        # canonical WORK annotations in the v1.2.1 annotation shape.
        annotations = request.composition.get("annotations", [])
        if annotations:
            page["composition"] = annotations
        for key in ("notes",):
            if key in request.composition:
                page.setdefault("information", {})[key] = request.composition[key]
    score = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "score_id": request.score_id or f"cwsr-{work_slug}-{request.script_profile}-v1-2-1",
        "score_version": request.score_version,
        "taxonomy_versions": _taxonomy_pins(),
        "metadata": metadata,
        "work": work,
        "provenance": [{
            "provenance_id": "prov-user-authored-text",
            "epistemic_status": "authored",
            "source": "user-supplied authoring request",
            "description": "Text and selected authoring constraints supplied explicitly for this score.",
        }],
    }
    if request.rhythm is not None:
        score["rhythm"] = request.rhythm
    if request.performance is not None:
        score["performance"] = request.performance
    coverage = retrieve_knowledge(request, knowledge_root)
    coverage["analysis_plan"] = build_hierarchical_analysis_plan(
        score,
        request,
        knowledge_root=knowledge_root or KNOWLEDGE_ROOT,
        include_optional_strokes=True,
    )
    reviewed_records = load_reviewed_knowledge(knowledge_root or KNOWLEDGE_ROOT)
    coverage["local_knowledge_coverage"] = assess_local_knowledge_coverage(
        coverage["analysis_plan"], reviewed_records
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
    coverage.update({
        "script_profile": request.script_profile,
        "style": request.style,
        "exemplar": request.exemplar,
        "score_level": "character",
        "stroke_plans_composed": 0,
        "reason": "No reviewed, schema-compatible stroke transcription was promoted automatically. A human-reviewed knowledge resolver is required before stroke plans can be emitted.",
    })
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    schema_errors = sorted(
        Draft202012Validator(schema).iter_errors(score),
        key=lambda error: str(list(error.absolute_path)),
    )
    if schema_errors:
        details = [f"{list(error.absolute_path)}: {error.message}" for error in schema_errors]
        raise ValueError("Composed score failed CWSR JSON Schema validation:\n- " + "\n- ".join(details))
    errors = validate_score(score, allow_proposed=allow_proposed)
    if errors:
        raise ValueError("Composed score failed CWSR semantic validation:\n- " + "\n- ".join(errors))
    return score, coverage


def load_request(path: Path) -> AuthoringRequest:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Request JSON must be an object")
    allowed = set(AuthoringRequest.__dataclass_fields__)
    unknown = set(data) - allowed
    if unknown:
        raise ValueError(f"Unknown request fields: {sorted(unknown)}")
    return AuthoringRequest(**data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compose a general CWSR v1.2.1 score from user text, script and optional style.")
    parser.add_argument("--request", type=Path, required=True, help="JSON authoring request")
    parser.add_argument("--output", type=Path, required=True, help="Output score JSON")
    parser.add_argument("--coverage-report", type=Path, help="Optional knowledge coverage JSON")
    parser.add_argument("--approved-only", action="store_true", help="Reject PROPOSED taxonomy concepts")
    parser.add_argument("--web-search", action="store_true",
                        help="Execute targeted public-web discovery for local knowledge gaps (requires BRAVE_SEARCH_API_KEY)")
    parser.add_argument("--web-read-limit", type=int, default=5,
                        help="Maximum number of discovered source pages to inspect (default: 5)")
    args = parser.parse_args(argv)
    request = load_request(args.request)
    score, coverage = compose_score(request, allow_proposed=not args.approved_only)
    if args.web_search:
        coverage["web_discovery"] = execute_web_discovery(
            coverage.get("web_discovery_requests", []),
            read_limit=max(0, min(args.web_read_limit, 20)),
        )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(score, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    analysis_path = args.coverage_report or args.output.with_name(args.output.stem + ".analysis.json")
    analysis_path.parent.mkdir(parents=True, exist_ok=True)
    analysis_path.write_text(json.dumps(coverage, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}; analysis plan={analysis_path}; pending analysis tasks={coverage['analysis_plan']['task_count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
