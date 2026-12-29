"""Import source-backed CJK character records into active Layer-2 instances.

This importer is deliberately structure-only: it does not infer stroke order,
calligraphic execution, rhythm, performance, or unrecorded glyph facts.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the repository-root LICENSE file.

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
from typing import Any

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = (
    ROOT / "layer1_intelligence" / "knowledge" / "sources" / "calligraphy"
    / "foundations" / "character_decomposition_cjk_decomp_mit_2026.json"
)
DEFAULT_OUTPUT = ROOT / "layer2_notation" / "notation_instance" / "instances" / "characters"
CHARACTER_SCHEMA_PATH = ROOT / "layer2_notation" / "notation_system" / "schemas" / "cwsr-character.schema.json"
SOURCE_REFERENCE_SCHEMA_PATH = ROOT / "layer2_notation" / "notation_system" / "schemas" / "cwsr-source-reference.schema.json"
IMPORTER_VERSION = "0.1.0"


def _read_json(path: Path) -> tuple[dict[str, Any], bytes]:
    raw = path.read_bytes()
    value = json.loads(raw.decode("utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return value, raw


def _codepoints(glyph: str) -> list[str]:
    return [f"{ord(char):04X}" for char in glyph]


def _safe_filename(glyph: str) -> str:
    return "_".join(f"u{ord(char):04x}" for char in glyph) + ".json"


def _source_reference(source: dict[str, Any], source_sha256: str) -> dict[str, Any]:
    source_id = f"cjk-decomp-{source['source_revision'][:12]}"
    return {
        "schema_id": "cwsr.source_reference",
        "schema_version": "1.0.0",
        "source_ref_id": f"source-ref-{source_id}",
        "source_id": source_id,
        "external_record_id": source.get("source_file", "cjk-decomp.txt"),
        "role": "other",
        "source_url": source["repository"],
        "content_sha256": source_sha256,
        "notes": (
            f"Original compiler: {source.get('original_compiler', 'not recorded')}. "
            f"Source revision: {source['source_revision']}. "
            f"License selected for this snapshot: {source['license']}. "
            f"Source policy: {source.get('source_policy', '')}"
        ),
    }


def _decomposition(record: dict[str, Any], source_ref: dict[str, Any], index: int,
                   source_revision: str, limitations: list[str]) -> dict[str, Any]:
    # The upstream operator vocabulary is intentionally retained verbatim.
    # It is not translated to IDS because this snapshot does not provide a
    # verified operator mapping in the imported record.
    raw_expression = record.get("source_line") or record["glyph"]
    raw_components = record.get("components", [])
    return {
        "decomposition_id": (
            f"decomp-cjk-{source_revision[:12]}-"
            + "-".join(_codepoints(record["glyph"]))
        ),
        "analysis_model": "model_specific",
        "method": (
            "CJK Decomposition Data source expression; source operator preserved "
            "verbatim and not mapped to an IDS operator"
        ),
        "raw_expression": raw_expression,
        "parser": {
            "name": "cwsr-character-instance-importer",
            "version": IMPORTER_VERSION,
            "grammar": "source-native CJK decomposition record; no operator normalization",
        },
        "tree": {
            "node_id": f"source-expression-{index:04d}",
            "sequence": 1,
            "node_type": "unknown",
            "raw_token": raw_expression,
            "metadata": {
                "source_operator": record.get("operator"),
                "source_components": raw_components,
                "source_record_status": record.get("epistemic_status"),
                "review_required": record.get("review_required", True),
                "source_revision": source_revision,
            },
        },
        "status": "candidate",
        "source_refs": [source_ref],
        "limitations": list(limitations) + [
            "The source operator has not been mapped to a standard IDS operator.",
            "This decomposition does not establish calligraphic component boundaries or stroke order.",
        ],
        "notes": (
            "Imported without semantic reinterpretation. Review the exact glyph form "
            "and source decomposition before promotion."
        ),
    }


def build_character_instances(source_document: dict[str, Any], source_bytes: bytes) -> dict[str, dict[str, Any]]:
    """Build one schema-shaped Layer-2 character instance per exact source glyph."""
    source = source_document.get("source")
    records = source_document.get("records")
    if not isinstance(source, dict) or not isinstance(records, list) or not records:
        raise ValueError("Source package must contain source metadata and a non-empty records array.")
    license_text = str(source.get("license", "")).strip().lower()
    if not license_text.startswith("mit"):
        raise ValueError("Refusing import: the source snapshot is not explicitly MIT-licensed.")
    revision = source.get("source_revision")
    repository = source.get("repository")
    if not revision or not repository:
        raise ValueError("Source revision and repository URL are required for provenance.")
    if not str(repository).startswith(("https://", "http://")):
        raise ValueError("Source repository must be an HTTP(S) URL.")

    source_sha256 = hashlib.sha256(source_bytes).hexdigest()
    source_ref = _source_reference(source, source_sha256)
    limitations = list(source_document.get("limitations") or [])
    if source.get("quality_note"):
        limitations.append(str(source["quality_note"]))

    result: dict[str, dict[str, Any]] = {}
    seen_glyphs: set[str] = set()
    for index, item in enumerate(records, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Source record {index} is not an object.")
        glyph = item.get("glyph")
        if not isinstance(glyph, str) or not glyph.strip():
            raise ValueError(f"Source record {index} has no exact glyph.")
        if glyph in seen_glyphs:
            raise ValueError(f"Duplicate exact glyph in source package: {glyph}")
        seen_glyphs.add(glyph)
        if not isinstance(item.get("components"), list):
            raise ValueError(f"Source record {glyph} has no components array.")

        cps = _codepoints(glyph)
        form_id = f"form-{'-'.join(cps)}-zh-hans-standard"
        record_id = f"cwsr.character.{'-'.join(cps)}.zh-Hans.standard"
        instance = {
            "schema_id": "cwsr.character",
            "schema_version": "1.2.0",
            "record_id": record_id,
            "identity": {
                "glyph": glyph,
                "unicode_codepoints": cps,
                "unicode_normalization": "not_applied",
                "language_tags": ["zh-Hans"],
                "identity_kind": "encoded_character",
                "notes": "Identity is keyed by the exact source glyph; script/form scope is carried by the glyph form.",
            },
            "script_profiles": ["kaishu"],
            "epistemic_status": "candidate",
            "source_refs": [source_ref],
            "notes": (
                "Structure-only candidate imported from the MIT-selected CJK Decomposition Data snapshot. "
                "No stroke sequence, calligraphic exemplar, RHYTHM or PERFORMANCE data is asserted."
            ),
            "forms": [{
                "form_id": form_id,
                "glyph": glyph,
                "script_profile": "kaishu",
                "form_kind": "standard_form",
                "status": "candidate",
                "source_refs": [source_ref],
                "decompositions": [
                    _decomposition(item, source_ref, index, revision, limitations)
                ],
            }],
        }
        result[_safe_filename(glyph)] = instance
    return result


def _validator() -> Draft202012Validator:
    character_schema = json.loads(CHARACTER_SCHEMA_PATH.read_text(encoding="utf-8"))
    source_schema = json.loads(SOURCE_REFERENCE_SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(character_schema)
    Draft202012Validator.check_schema(source_schema)
    registry = Registry().with_resource(
        source_schema["$id"], Resource.from_contents(source_schema)
    )
    return Draft202012Validator(character_schema, registry=registry)


def validate_instances(instances: dict[str, dict[str, Any]]) -> None:
    validator = _validator()
    errors: list[str] = []
    for filename, instance in sorted(instances.items()):
        for error in validator.iter_errors(instance):
            location = "/".join(str(part) for part in error.absolute_path)
            errors.append(f"{filename}:{location}: {error.message}")
    if errors:
        raise ValueError("Character instance schema validation failed:\n" + "\n".join(errors))


def import_character_instances(
    source_path: str | Path = DEFAULT_SOURCE,
    output_dir: str | Path = DEFAULT_OUTPUT,
    *,
    overwrite: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    source_path = Path(source_path)
    output_dir = Path(output_dir)
    source_document, source_bytes = _read_json(source_path)
    instances = build_character_instances(source_document, source_bytes)
    validate_instances(instances)

    written = 0
    unchanged = 0
    conflicts: list[str] = []
    for filename, instance in sorted(instances.items()):
        target = output_dir / filename
        serialized = json.dumps(instance, ensure_ascii=False, indent=2) + "\n"
        if target.exists():
            existing = target.read_text(encoding="utf-8")
            if existing == serialized:
                unchanged += 1
                continue
            if not overwrite:
                conflicts.append(str(target))
                continue
        if dry_run:
            written += 1
            continue
        output_dir.mkdir(parents=True, exist_ok=True)
        fd, temporary_name = tempfile.mkstemp(prefix=f".{target.name}.", dir=output_dir)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
                stream.write(serialized)
            os.replace(temporary_name, target)
        finally:
            if os.path.exists(temporary_name):
                os.unlink(temporary_name)
        written += 1

    if conflicts:
        raise FileExistsError(
            "Refusing to replace differing character instances without --overwrite: "
            + ", ".join(conflicts)
        )
    return {
        "source": str(source_path),
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "instance_count": len(instances),
        "written": written,
        "unchanged": unchanged,
        "dry_run": dry_run,
        "output_dir": str(output_dir),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    result = import_character_instances(
        args.source, args.output_dir, overwrite=args.overwrite, dry_run=args.dry_run
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
