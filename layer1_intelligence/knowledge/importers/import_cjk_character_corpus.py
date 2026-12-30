"""Acquire Unihan 18.0 and Yi Bai IDS and build the Layer-2 character corpus.

Only source-cleared inputs are acquired: Unihan (Unicode License v3) and
Yi Bai IDS (MIT). Yi Bai's upstream data lineage is undocumented, so its IDS
records remain candidate analyses. Unsupported extended syntax is preserved
verbatim as unresolved data. No CHISE/CJKVI input or Li Bai sample is used.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# This license applies to importer code only; imported data retain source licenses.

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
import tempfile
from typing import Any
from urllib.request import Request, urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_OUTPUT = ROOT / "layer2_notation" / "character_corpus"
DEFAULT_CACHE = Path.home() / ".cache" / "calligraphy-character-corpus"
SHARD_SIZE = 1000
VERSION = "2.1.0"
CORPUS_SCHEMA_VERSION = "1.1.0"

UNIHAN_VERSION = "18.0.0"
UNIHAN_URL = f"https://www.unicode.org/Public/{UNIHAN_VERSION}/ucd/Unihan.zip"
UNIHAN_LICENSE_URL = "https://www.unicode.org/license.txt"

YIBAI_REV = "2f5edf58fe49e4a0dcaba73097756c5f0172da07"
YIBAI_BASE = f"https://raw.githubusercontent.com/yi-bai/ids/{YIBAI_REV}/"
YIBAI_IDS_URL = YIBAI_BASE + "ids_lv0.txt"
YIBAI_LICENSE_URL = YIBAI_BASE + "LICENSE"

SOURCE_LICENSES = {
    "unihan": "Unicode License v3 (SPDX: Unicode-3.0)",
    "yi_bai_ids": "MIT License; Copyright (c) 2021 Yi Bai",
}
IDC_ARITY = {ch: (3 if ch in "⿲⿳" else 2) for ch in "⿰⿱⿲⿳⿴⿵⿶⿷⿸⿹⿺⿻"}


def _download(url: str, path: Path) -> bytes:
    path.parent.mkdir(parents=True, exist_ok=True)
    request = Request(url, headers={"User-Agent": "Calligraphy-CJK-Corpus-Importer/2.0"})
    with urlopen(request, timeout=90) as response:
        data = response.read()
    path.write_bytes(data)
    return data


def _cached_download(url: str, path: Path) -> bytes:
    return path.read_bytes() if path.exists() else _download(url, path)


def acquire(cache_dir: Path) -> dict[str, tuple[bytes, str]]:
    """Acquire pinned data and the Yi Bai license text; return bytes and SHA-256."""
    unihan = _cached_download(UNIHAN_URL, cache_dir / f"Unihan-{UNIHAN_VERSION}.zip")
    yi_bai = _cached_download(YIBAI_IDS_URL, cache_dir / f"yi-bai-ids-{YIBAI_REV}-ids_lv0.txt")
    yi_bai_license = _cached_download(YIBAI_LICENSE_URL, cache_dir / f"yi-bai-ids-{YIBAI_REV}-LICENSE")
    unihan_license = _cached_download(UNIHAN_LICENSE_URL, cache_dir / f"unicode-license-{UNIHAN_VERSION}.txt")
    validate_license_texts(unihan_license, yi_bai_license)
    return {
        "unihan": (unihan, hashlib.sha256(unihan).hexdigest()),
        "yi_bai_ids": (yi_bai, hashlib.sha256(yi_bai).hexdigest()),
        "yi_bai_license": (yi_bai_license, hashlib.sha256(yi_bai_license).hexdigest()),
        "unihan_license": (unihan_license, hashlib.sha256(unihan_license).hexdigest()),
    }


def validate_license_texts(unihan_license: bytes, yi_bai_license: bytes) -> None:
    """Fail closed if upstream license texts no longer match the expected grants."""
    unicode_text = unihan_license.decode("utf-8", errors="replace")
    yi_text = yi_bai_license.decode("utf-8", errors="replace")
    if "UNICODE LICENSE V3" not in unicode_text.upper() or "Permission is hereby granted" not in unicode_text or "Copyright ©" not in unicode_text:
        raise ValueError("Unihan license text does not match the expected Unicode License v3.")
    if "MIT License" not in yi_text or "Copyright (c) 2021 Yi Bai" not in yi_text:
        raise ValueError("Yi Bai license text does not match the expected MIT license and attribution.")


def parse_unihan(data: bytes) -> dict[int, dict[str, str]]:
    result: dict[int, dict[str, str]] = defaultdict(dict)
    with ZipFile(io.BytesIO(data)) as archive:
        for name in archive.namelist():
            if not name.startswith("Unihan_") or not name.endswith(".txt"):
                continue
            for raw in archive.read(name).decode("utf-8").splitlines():
                if not raw or raw.startswith("#"):
                    continue
                fields = raw.split("\t")
                if len(fields) >= 3 and fields[0].startswith("U+"):
                    try:
                        cp = int(fields[0][2:], 16)
                    except ValueError:
                        continue
                    result[cp][fields[1]] = fields[2]
    return dict(result)


def _split_yibai_sequences(cell: str) -> list[str]:
    """Split the documented semicolon-separated sequence list without normalizing entries."""
    return [part.strip() for part in cell.split(";") if part.strip()]


def parse_yibai_ids(data: bytes) -> dict[int, list[dict[str, str]]]:
    """Parse Yi Bai's three-column file while retaining every raw sequence and locator.

    The source's primary and alternative columns are kept distinct. The full
    source cell is retained for audit. This function does not interpret the
    source's custom annotation syntax.
    """
    found: dict[int, list[dict[str, str]]] = defaultdict(list)
    for line_no, raw in enumerate(data.decode("utf-8-sig").splitlines(), 1):
        if not raw or raw.startswith("#"):
            continue
        cols = raw.split("\t")
        if len(cols) < 2 or len(cols[0]) != 1:
            continue
        glyph = cols[0]
        cp = ord(glyph)
        for column_index, column_name in ((1, "primary"), (2, "alternative")):
            if column_index >= len(cols):
                continue
            raw_cell = cols[column_index]
            for sequence_index, expression in enumerate(_split_yibai_sequences(raw_cell), 1):
                found[cp].append({
                    "glyph": glyph,
                    "expression": expression,
                    "raw_cell": raw_cell,
                    "column": column_name,
                    "sequence_index": str(sequence_index),
                    "source_id": "yi_bai_ids",
                    "locator": f"ids_lv0.txt:line:{line_no}:column:{column_name}:sequence:{sequence_index}",
                })
    return dict(found)


def parse_yibai_ids_tree(expression: str, record_id: str) -> dict[str, Any]:
    """Parse only plain IDC expressions; preserve custom Yi Bai syntax as unresolved.

    Dots are accepted as source separators. Any other ASCII marker or bracket/
    brace/parenthesis annotation makes the entire expression unresolved. This
    deliberately avoids guessing at Yi Bai's extended notation.
    """
    compact = "".join(ch for ch in expression if ch != ".")
    if not compact or any(ord(ch) < 128 for ch in compact):
        return {
            "node_id": f"{record_id}-raw", "sequence": 1, "node_type": "unknown",
            "raw_token": expression,
            "metadata": {"parse_status": "unsupported_extended_or_non_idc_syntax"},
        }

    tokens = list(compact)
    cursor = 0
    sequence = 0

    def node() -> dict[str, Any]:
        nonlocal cursor, sequence
        if cursor >= len(tokens):
            raise ValueError("IDS expression ended before all operator operands were supplied")
        token = tokens[cursor]
        cursor += 1
        sequence += 1
        node_id = f"{record_id}-n{sequence:03d}"
        if token in IDC_ARITY:
            children = [node() for _ in range(IDC_ARITY[token])]
            return {
                "node_id": node_id, "sequence": sequence, "node_type": "operator",
                "operator_glyph": token, "children": children,
            }
        if ord(token) < 128:
            raise ValueError("Non-IDS ASCII token")
        return {
            "node_id": node_id, "sequence": sequence, "node_type": "component",
            "glyph": token,
        }

    try:
        root = node()
        if cursor != len(tokens):
            raise ValueError("IDS expression contains trailing tokens")
        return root
    except (ValueError, RecursionError):
        return {
            "node_id": f"{record_id}-raw", "sequence": 1, "node_type": "unknown",
            "raw_token": expression,
            "metadata": {"parse_status": "invalid_or_unsupported_ids_expression"},
        }


def _source_ref(source_id: str, digest: str, revision: str, locator: str = "") -> dict[str, Any]:
    urls = {"unihan": UNIHAN_URL, "yi_bai_ids": YIBAI_IDS_URL}
    return {
        "schema_id": "cwsr.source_reference", "schema_version": "1.0.0",
        "source_ref_id": f"src-{source_id}-{digest[:8]}-{hashlib.sha256(locator.encode('utf-8')).hexdigest()[:8]}",
        "source_id": source_id, "external_record_id": revision,
        "role": "other", "locator": locator, "source_url": urls[source_id],
        "content_sha256": digest,
        "notes": (
            f"Source license: {SOURCE_LICENSES[source_id]}. Dataset revision: {revision}. "
            + ("Upstream data lineage is not documented in the repository README; candidate evidence only."
               if source_id == "yi_bai_ids" else "")
        ),
    }


def _language_profiles(props: dict[str, str], refs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    mapping = (
        ("kMandarin", "zh", "mandarin"),
        ("kCantonese", "yue", "cantonese"),
        ("kJapaneseOn", "ja", "on"),
        ("kJapaneseKun", "ja", "kun"),
        ("kKorean", "ko", "reading"),
        ("kVietnamese", "vi", "reading"),
    )
    profiles: dict[str, dict[str, Any]] = {}
    for prop, lang, kind in mapping:
        if prop not in props:
            continue
        profile = profiles.setdefault(lang, {
            "language_tag": lang, "readings": [], "source_refs": refs,
        })
        profile["readings"].append({
            "value": props[prop], "reading_type": kind, "source_refs": refs,
        })
    return list(profiles.values())


def build_records(unihan: dict[int, dict[str, str]],
                  yi_bai: dict[int, list[dict[str, str]]],
                  digests: dict[str, str]) -> list[dict[str, Any]]:
    records = []
    for cp in sorted(unihan):
        props = unihan[cp]
        glyph = chr(cp)
        record_id = f"cwsr.character.U+{cp:04X}"
        unihan_ref = _source_ref(
            "unihan", digests["unihan"], f"Unicode-{UNIHAN_VERSION}", f"U+{cp:04X}"
        )
        decompositions: list[dict[str, Any]] = []
        entries = yi_bai.get(cp, [])
        for ix, entry in enumerate(entries, 1):
            locator = entry["locator"]
            yi_ref = _source_ref("yi_bai_ids", digests["yi_bai_ids"], YIBAI_REV, locator)
            did = f"{record_id}-yi-bai-{ix}"
            tree = parse_yibai_ids_tree(entry["expression"], did)
            unresolved = tree["node_type"] == "unknown"
            limitations = [
                "Yi Bai IDS is a structural candidate, not etymology or calligraphic component analysis.",
                "The repository README does not document upstream data lineage; no independent corroboration is claimed.",
                "Custom source annotations are not interpreted; unsupported expressions remain verbatim and unresolved.",
            ]
            if unresolved:
                limitations.append("The parser did not interpret this expression; the complete raw expression is retained.")
            decompositions.append({
                "decomposition_id": did,
                "analysis_model": "structural_analysis",
                "method": f"Yi Bai IDS {entry['column']} sequence; raw source expression preserved",
                "raw_expression": entry["expression"],
                "parser": {
                    "name": "conservative-yibai-ids-parser", "version": VERSION,
                    "grammar": "Plain Unicode IDC expression with dot separators only; custom annotations are unresolved",
                },
                "tree": tree,
                "status": "candidate", "source_refs": [yi_ref],
                "limitations": limitations,
                "notes": (
                    f"Source column={entry['column']}; sequence_index={entry['sequence_index']}; "
                    f"raw_cell={entry['raw_cell']!r}"
                ),
            })

        if len({d["raw_expression"] for d in decompositions}) > 1:
            conflict_note = "Multiple distinct Yi Bai primary/alternative expressions are retained as separate candidate analyses; none is silently preferred."
        elif decompositions:
            conflict_note = "A single source candidate is not independent validation."
        else:
            conflict_note = "No Yi Bai decomposition was available for this Unicode character."
        base_form = {
            "form_id": f"form-U+{cp:04X}-unicode",
            "glyph": glyph, "form_kind": "unknown", "status": "candidate",
            "source_refs": [unihan_ref], "decompositions": decompositions,
            "limitations": [
                conflict_note,
                "Unihan character identity does not establish a script-specific, regional, historical, or calligraphic glyph-form classification.",
            ],
        }
        records.append({
            "schema_id": "cwsr.character", "schema_version": "1.2.0",
            "record_id": record_id,
            "identity": {
                "glyph": glyph, "unicode_codepoints": [f"{cp:04X}"],
                "unicode_normalization": "not_applied",
                "identity_kind": "encoded_character",
                "notes": "Unicode code point identifies the encoded character; glyph forms and structural analyses remain separate.",
            },
            "entity_semantics": {
                "entity_id": record_id,
                "entity_type": "CJK_GRAPHEMIC_CHARACTER",
                "identity_definition": {
                    "en": f"The encoded CJK character identity designated by Unicode code point U+{cp:04X}. Language-specific readings and lexical meanings, glyph forms, historical variants and calligraphic realizations are modeled separately and are not inferred from this identity record.",
                    "zh": f"由 Unicode 码位 U+{cp:04X} 标识的编码 CJK 字符身份。语言特定的读音与词义、字形形式、历史异体及书法实现分别建模，不由此身份记录推断。"
                },
                "names": [{
                    "value": glyph,
                    "representation_kind": "glyph_form",
                    "language": "und",
                    "source_refs": [f"unihan:{unihan_ref['locator']}"]
                }],
                "ontology": {
                    "kind": "individual",
                    "subject_area": {
                        "en": "CJK graphemic character entity",
                        "zh": "CJK 字符文字实体"
                    },
                    "scope": ["character"],
                    "attributes": [{
                        "key": "unicode_codepoints",
                        "value_type": "array",
                        "definition": {
                            "en": "The Unicode code point sequence identifying this encoded character.",
                            "zh": "用于标识该编码字符的 Unicode 码位序列。"
                        }
                    }],
                    "constraints": [{
                        "kind": "context",
                        "statement": {
                            "en": "Language-specific readings and lexical meanings, glyph forms, historical variants and calligraphic realizations must be modeled separately.",
                            "zh": "语言特定的读音与词义、字形形式、历史异体及书法实现必须分别建模。"
                        }
                    }],
                    "relations": []
                },
                "status": "SOURCE_SUPPORTED",
                "evidence": [{
                    "source_ref": f"unihan:{unihan_ref['locator']}",
                    "evidence_role": "unicode_encoded_character_identity",
                    "locator": unihan_ref["locator"],
                    "notes": "Unicode Unihan source supports encoded character identity only; it does not establish script-specific glyph form, reading, decomposition or calligraphic semantics."
                }]
            },
            "epistemic_status": "candidate",
            "source_refs": [unihan_ref],
            "source_properties": props,
            "forms": [base_form],
            "language_profiles": _language_profiles(props, [unihan_ref]),
            "notes": "Generated from Unihan properties and source-scoped Yi Bai IDS candidate analyses. No Li Bai sample records are read or migrated.",
        })
    return records


def write_corpus(records: list[dict[str, Any]], output: Path, source_manifest: dict[str, Any],
                 overwrite: bool = False) -> dict[str, int]:
    """Write the corpus package without duplicating entity records or its manifest."""
    output.mkdir(parents=True, exist_ok=True)
    directories = {name: output / name for name in ("entities", "components", "indexes", "shards", "manifests")}
    for directory in directories.values():
        directory.mkdir(parents=True, exist_ok=True)
    index_path = directories["indexes"] / "index.json"
    manifest_path = directories["manifests"] / "corpus_manifest.json"
    shard_dir = directories["shards"]
    existing_shards = {x for x in shard_dir.iterdir() if x.is_file() and re.fullmatch(r"characters_\d{4}\.json", x.name)}
    existing = {x for x in (index_path, manifest_path) if x.exists()} | existing_shards
    if existing and not overwrite:
        raise FileExistsError("Character corpus output already contains generated index, manifest, or shard files; pass --overwrite only after reviewing them.")
    ordered = sorted(records, key=lambda r: int(r["identity"]["unicode_codepoints"][0], 16))
    expected_shards, entries = set(), []
    for offset in range(0, len(ordered), SHARD_SIZE):
        number = offset // SHARD_SIZE + 1
        filename = f"characters_{number:04d}.json"
        relpath = f"shards/{filename}"
        expected_shards.add(shard_dir / filename)
        chunk = ordered[offset:offset + SHARD_SIZE]
        _atomic_json(shard_dir / filename, {"schema_version": CORPUS_SCHEMA_VERSION, "records": chunk}, overwrite)
        entries.extend({"unicode": f"U+{int(r['identity']['unicode_codepoints'][0], 16):04X}", "file": relpath} for r in chunk)
    manifest = {**source_manifest, "schema_version": CORPUS_SCHEMA_VERSION}
    _atomic_json(index_path, {"schema_version": CORPUS_SCHEMA_VERSION, "entries": entries}, overwrite)
    _atomic_json(manifest_path, manifest, overwrite)
    for stale in existing_shards - expected_shards:
        stale.unlink()
    return {"characters": len(ordered), "shards": (len(ordered) + SHARD_SIZE - 1) // SHARD_SIZE, "index_entries": len(entries)}

def _atomic_json(path: Path, value: Any, overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                     delete=False) as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")
        temporary = Path(stream.name)
    temporary.replace(path)


def validate_records(records: list[dict[str, Any]]) -> None:
    """Validate generated records against the canonical Layer-2 Character schema."""
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource

    character_path = ROOT / "layer2_notation" / "notation_system" / "schemas" / "character" / "entity" / "cwsr-character.schema.json"
    source_path = ROOT / "layer2_notation" / "notation_system" / "schemas" / "shared" / "provenance" / "cwsr-source-reference.schema.json"
    character_schema = json.loads(character_path.read_text(encoding="utf-8"))
    source_schema = json.loads(source_path.read_text(encoding="utf-8"))
    core_path = ROOT / "layer2_notation" / "notation_system" / "schemas" / "shared" / "semantics" / "cwsr-semantic-core.schema.json"
    core_schema = json.loads(core_path.read_text(encoding="utf-8"))
    registry = Registry().with_resources([
        (character_schema["$id"], Resource.from_contents(character_schema)),
        (source_schema["$id"], Resource.from_contents(source_schema)),
        (core_schema["$id"], Resource.from_contents(core_schema)),
    ])
    validator = Draft202012Validator(character_schema, registry=registry)
    errors = []
    for index, record in enumerate(records):
        for error in validator.iter_errors(record):
            location = "/".join(str(part) for part in error.absolute_path)
            errors.append(f"record[{index}]/{location}: {error.message}")
    if errors:
        raise ValueError("Generated character records failed schema validation:\n" + "\n".join(errors))


def validate_corpus_files(output: Path) -> None:
    """Validate manifest, index, every shard, and Unicode-to-shard cross-references."""
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource

    schema_dir = ROOT / "layer2_notation" / "notation_system" / "schemas"
    corpus_dir = schema_dir / "character" / "corpus"
    index_schema = json.loads((corpus_dir / "cwsr-character-index.schema.json").read_text(encoding="utf-8"))
    shard_schema = json.loads((corpus_dir / "cwsr-character-shard.schema.json").read_text(encoding="utf-8"))
    manifest_schema = json.loads((corpus_dir / "cwsr-character-corpus-manifest.schema.json").read_text(encoding="utf-8"))
    character_schema = json.loads((schema_dir / "character" / "entity" / "cwsr-character.schema.json").read_text(encoding="utf-8"))
    source_schema = json.loads((schema_dir / "shared" / "provenance" / "cwsr-source-reference.schema.json").read_text(encoding="utf-8"))
    core_schema = json.loads((schema_dir / "shared" / "semantics" / "cwsr-semantic-core.schema.json").read_text(encoding="utf-8"))
    index = json.loads((output / "indexes" / "index.json").read_text(encoding="utf-8"))
    manifest = json.loads((output / "manifests" / "corpus_manifest.json").read_text(encoding="utf-8"))
    Draft202012Validator(index_schema).validate(index)
    Draft202012Validator(manifest_schema).validate(manifest)
    registry = Registry().with_resources([
        (character_schema["$id"], Resource.from_contents(character_schema)),
        (source_schema["$id"], Resource.from_contents(source_schema)),
        (core_schema["$id"], Resource.from_contents(core_schema)),
    ])
    shard_validator = Draft202012Validator(shard_schema, registry=registry)
    indexed: dict[str, str] = {}
    for entry in index["entries"]:
        unicode_id = entry["unicode"]
        if unicode_id in indexed:
            raise ValueError(f"Duplicate Unicode entry in character index: {unicode_id}")
        indexed[unicode_id] = entry["file"]
        relative = Path(entry["file"])
        if relative.is_absolute() or ".." in relative.parts or relative.parts[:1] != ("shards",):
            raise ValueError(f"Character index contains an unsafe shard path: {entry['file']}")
        if not (output / relative).is_file():
            raise ValueError(f"Index points to a missing character shard: {entry['file']}")
    observed: dict[str, str] = {}
    for shard_path in sorted((output / "shards").glob("characters_*.json")):
        shard = json.loads(shard_path.read_text(encoding="utf-8"))
        shard_validator.validate(shard)
        relative = shard_path.relative_to(output).as_posix()
        for record in shard["records"]:
            cp = record["identity"]["unicode_codepoints"][0]
            unicode_id = f"U+{int(cp, 16):04X}"
            if unicode_id in observed:
                raise ValueError(f"Duplicate character record across shards: {unicode_id}")
            observed[unicode_id] = relative
    if indexed != observed:
        missing, dangling = sorted(set(observed)-set(indexed)), sorted(set(indexed)-set(observed))
        wrong = sorted(k for k in set(indexed)&set(observed) if indexed[k] != observed[k])
        raise ValueError(f"Character index/shard mismatch: missing={missing[:5]}, dangling={dangling[:5]}, wrong_file={wrong[:5]}")

def run(output: Path, cache: Path, overwrite: bool = False) -> dict[str, int]:
    acquired = acquire(cache)
    unihan = parse_unihan(acquired["unihan"][0])
    yi_bai = parse_yibai_ids(acquired["yi_bai_ids"][0])
    digests = {key: value[1] for key, value in acquired.items()}
    records = build_records(unihan, yi_bai, digests)
    validate_records(records)
    manifest = {
        "importer_version": VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "sources": [
            {
                "source_id": "unihan", "version": UNIHAN_VERSION, "url": UNIHAN_URL,
                "sha256": digests["unihan"], "license": SOURCE_LICENSES["unihan"],
                "license_url": UNIHAN_LICENSE_URL,
                "license_file_sha256": digests["unihan_license"],
            },
            {
                "source_id": "yi_bai_ids", "revision": YIBAI_REV, "url": YIBAI_IDS_URL,
                "sha256": digests["yi_bai_ids"], "license": SOURCE_LICENSES["yi_bai_ids"],
                "license_url": YIBAI_LICENSE_URL,
                "license_file_sha256": digests["yi_bai_license"],
                "copyright": "Copyright (c) 2021 Yi Bai",
                "provenance_assessment": "Repository README does not document upstream data lineage; retain as candidate source and do not claim independent corroboration.",
                "format": "Three tab-separated columns: character, primary IDS sequences, alternative IDS sequences; semicolon-separated entries.",
            },
        ],
        "data_license_policy": "Importer code is MIT. Imported data retain source-specific licenses; the generated corpus is not wholly MIT-licensed.",
        "excluded_inputs": [
            "CHISE IDS (GPL-2.0-or-later)",
            "cjkvi-ids ids.txt (CHISE-derived; GPL/CHISE lineage)",
            "hfhchan/ids (deferred pending separate coverage and data-lineage review)",
            "CJK Decomposition Data (not selected: archived and conflicting repository-level license statements)",
            "Li Bai / 17-character sample",
            "legacy per-poem character files",
        ],
        "parser_policy": "Only plain IDC expressions with dot separators are parsed. Custom annotations or unsupported syntax are preserved verbatim as unresolved nodes.",
    }
    result = write_corpus(records, output, manifest, overwrite)
    validate_corpus_files(output)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    result = run(args.output, args.cache_dir, args.overwrite)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
