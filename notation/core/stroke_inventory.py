"""Load and query the versioned CWSR cross-style stroke inventory."""
from __future__ import annotations
import json
from pathlib import Path

INVENTORY_PATH = Path(__file__).resolve().parents[1] / "strokes" / "inventory.json"

def load_stroke_inventory(path=None):
    source = Path(path) if path else INVENTORY_PATH
    data = json.loads(source.read_text(encoding="utf-8"))
    errors = validate_stroke_inventory(data)
    if errors:
        raise ValueError("Invalid CWSR stroke inventory: " + "; ".join(errors))
    return data

def validate_stroke_inventory(data):
    errors = []
    if data.get("framework") != "CWSR":
        errors.append("framework must be CWSR")
    styles = data.get("styles", {})
    expected = {"kaishu", "xingshu", "caoshu", "lishu", "zhuanshu"}
    if set(styles) != expected:
        errors.append("styles must define exactly the five supported script IDs")
    ids = []
    for group in ("basic_strokes", "compound_strokes"):
        entries = data.get(group)
        if not isinstance(entries, list) or not entries:
            errors.append(f"{group} must be a non-empty list")
            continue
        for item in entries:
            for key in ("id", "name_zh", "pinyin", "family"):
                if not item.get(key):
                    errors.append(f"{group} entry missing {key}")
            ids.append(item.get("id"))
    if len(ids) != len(set(ids)):
        errors.append("stroke IDs must be unique")
    return errors

def all_strokes(data=None):
    inventory = data or load_stroke_inventory()
    return inventory["basic_strokes"] + inventory["compound_strokes"]

def strokes_for_style(style, data=None):
    inventory = data or load_stroke_inventory()
    if style not in inventory["styles"]:
        raise KeyError(f"Unknown CWSR style: {style}")
    # Stroke identity is shared; each style has its own realization dimensions.
    dimensions = inventory["style_variant_dimensions"][style]
    identities = all_strokes(inventory)
    # Materialize a style-indexed catalog for every known stroke identity.
    # Realization fields remain explicitly unresolved until supported by examples.
    style_catalog = []
    for stroke in identities:
        style_catalog.append({
            **stroke,
            "target_style": style,
            "realization": {
                "variant_name": None,
                "entry_type": None,
                "body_shape": None,
                "turning_behavior": None,
                "exit_type": None,
                "continuity": None,
                "geometry": None,
                "execution": None
            },
            "realization_status": "requires_style_specific_reference",
            "evidence_refs": [],
            "confidence": None
        })
    return {
        "style": style,
        "style_profile": inventory["styles"][style],
        "variant_dimensions": dimensions,
        "shared_stroke_identities": identities,
        "style_stroke_catalog": style_catalog,
        "epistemic_status": inventory["epistemic_status"],
        "renderer_coverage": inventory["renderer_coverage"]
    }
