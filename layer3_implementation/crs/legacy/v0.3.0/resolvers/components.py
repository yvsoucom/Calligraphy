"""Resolve only explicit or evidence-backed exact-glyph component decompositions."""
from __future__ import annotations
from copy import deepcopy

def resolve_components(score: dict) -> list[dict]:
    results = []
    work = score.get("work", {}) if isinstance(score, dict) else {}
    for page in work.get("pages", []):
        for line in page.get("lines", []):
            for char in line.get("characters", []):
                parts = char.get("components")
                if isinstance(parts, list) and parts:
                    accepted = [deepcopy(p) for p in parts
                                if isinstance(p, dict)
                                and p.get("decomposition_status") == "verified_exact_glyph"
                                and p.get("origin") in {"explicit", "sourced"}
                                and isinstance(p.get("source_refs"), list)
                                and bool(p.get("source_refs"))]
                    status = "resolved" if accepted else "unresolved"
                else:
                    accepted, status = [], "whole_character_fallback"
                results.append({
                    "character_id": char.get("character_id"),
                    "glyph": char.get("glyph"),
                    "status": status,
                    "components": accepted,
                    "notes": "Candidate registries alone do not establish a character-specific decomposition.",
                })
    return results
