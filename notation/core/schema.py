"""Versioned, implementation-independent CWSR notation schema helpers."""
from __future__ import annotations
from typing import Any, Dict

SCHEMA_VERSION = "2.0"
STYLE_IDS = ("kaishu", "xingshu", "caoshu", "lishu", "zhuanshu")
LEVELS = ("stroke", "character", "composition", "performance")

def make_document(style: str, character: str, payload: Dict[str, Any], *,
                  provenance: Dict[str, Any] | None = None,
                  validation: Dict[str, Any] | None = None) -> Dict[str, Any]:
    style = normalize_style(style)
    return {
        "cwsr_schema_version": SCHEMA_VERSION,
        "notation_type": "CWSR",
        "style": style,
        "character": character,
        "levels": {level: {} for level in LEVELS},
        "payload": payload,
        "provenance": provenance or {"kind": "unspecified"},
        "validation": validation or {"status": "not_validated"}
    }

def normalize_style(style: str) -> str:
    value = str(style).strip().lower().replace(" ", "").replace("-", "").replace("_", "")
    aliases = {
        "kaishu":"kaishu", "regularscript":"kaishu", "楷书":"kaishu",
        "xingshu":"xingshu", "runningscript":"xingshu", "行书":"xingshu",
        "caoshu":"caoshu", "cursivescript":"caoshu", "草书":"caoshu",
        "lishu":"lishu", "clericalscript":"lishu", "隶书":"lishu", "隸書":"lishu",
        "zhuanshu":"zhuanshu", "sealscript":"zhuanshu", "篆书":"zhuanshu", "篆書":"zhuanshu"
    }
    if value not in aliases:
        raise ValueError(f"Unsupported CWSR style: {style!r}")
    return aliases[value]

def validate_document(doc: Dict[str, Any]) -> list[str]:
    errors = []
    if doc.get("notation_type") != "CWSR":
        errors.append("notation_type must be CWSR")
    if doc.get("cwsr_schema_version") != SCHEMA_VERSION:
        errors.append(f"schema version must be {SCHEMA_VERSION}")
    try:
        normalize_style(doc.get("style", ""))
    except ValueError as exc:
        errors.append(str(exc))
    if not doc.get("character"):
        errors.append("character is required")
    if not isinstance(doc.get("payload"), dict):
        errors.append("payload must be an object")
    return errors
