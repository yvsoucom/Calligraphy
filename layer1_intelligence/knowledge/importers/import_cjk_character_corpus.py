"""Acquire three CJK datasets and build the canonical Layer-2 character corpus.

Sources: Unicode Unihan 18.0, cjkvi-ids (pinned revision), and CHISE-IDS
(pinned revision). The Li Bai sample and all previous per-poem imports are
deliberately excluded. Source records remain separate analyses with provenance.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# This license applies to importer code only; imported data retain source licenses.

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import tempfile
from typing import Any
from urllib.request import Request, urlopen
from zipfile import ZipFile
import io

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = ROOT / "layer2_notation" / "notation_system" / "taxonomy" / "character"
DEFAULT_CACHE = Path.home() / ".cache" / "calligraphy-character-corpus"
SHARD_SIZE = 1000
VERSION = "1.0.0"

UNIHAN_URL = "https://www.unicode.org/Public/18.0.0/ucd/Unihan.zip"
CJKVI_REV = "86b4d16159f0079437870408f0ca186e529015db"
CJKVI_URL = f"https://raw.githubusercontent.com/cjkvi/cjkvi-ids/{CJKVI_REV}/ids.txt"
CHISE_REV = "0b45762b5728783fc2bc58a1e3c57ba0a7c5fcfc"
CHISE_BASE = f"https://raw.githubusercontent.com/chise/ids/{CHISE_REV}/"
CHISE_FILES = (
    "IDS-UCS-Basic.txt", "IDS-UCS-Ext-A.txt",
    "IDS-UCS-Ext-B-1.txt", "IDS-UCS-Ext-B-2.txt",
    "IDS-UCS-Ext-B-3.txt", "IDS-UCS-Ext-B-4.txt",
    "IDS-UCS-Ext-B-5.txt", "IDS-UCS-Ext-B-6.txt",
    "IDS-UCS-Ext-C.txt", "IDS-UCS-Ext-D.txt",
    "IDS-UCS-Ext-E.txt", "IDS-UCS-Ext-F.txt",
    "IDS-UCS-Ext-G.txt", "IDS-UCS-Ext-H.txt",
    "IDS-UCS-Ext-I.txt",
    "IDS-UCS-Compat.txt", "IDS-UCS-Compat-Supplement.txt",
    "IDS-JIS-X0208-1990.txt", "IDS-CNS-1.txt", "IDS-CNS-2.txt", "IDS-CNS-3.txt",
)
CHISE_GLYPH_FILES = {
    "IDS-UCS-Compat.txt", "IDS-UCS-Compat-Supplement.txt",
    "IDS-JIS-X0208-1990.txt", "IDS-CNS-1.txt", "IDS-CNS-2.txt", "IDS-CNS-3.txt",
}
SOURCE_LICENSES = {
    "unihan": "Unicode License v3; see https://www.unicode.org/license.txt",
    "cjkvi_ids": "Follows CHISE IDS terms (GPL-2.0-or-later); see upstream README and CHISE lineage",
    "chise_ids": "GPL-2.0-or-later; see upstream COPYING",
}
IDC_ARITY = {ch: (3 if ch in "⿲⿳" else 2) for ch in "⿰⿱⿲⿳⿴⿵⿶⿷⿸⿹⿺⿻"}


def _download(url: str, path: Path) -> bytes:
    path.parent.mkdir(parents=True, exist_ok=True)
    request = Request(url, headers={"User-Agent": "Calligraphy-CJK-Corpus-Importer/1.0"})
    with urlopen(request, timeout=90) as response:
        data = response.read()
    path.write_bytes(data)
    return data


def acquire(cache_dir: Path) -> dict[str, tuple[bytes, str]]:
    """Download exactly the three declared datasets; cache bytes and SHA-256."""
    unihan_path = cache_dir / "Unihan-18.0.zip"
    cjkvi_path = cache_dir / f"cjkvi-ids-{CJKVI_REV}.txt"
    if unihan_path.exists():
        unihan = unihan_path.read_bytes()
    else:
        unihan = _download(UNIHAN_URL, unihan_path)
    if cjkvi_path.exists():
        cjkvi = cjkvi_path.read_bytes()
    else:
        cjkvi = _download(CJKVI_URL, cjkvi_path)
    chise_data: list[tuple[str, bytes]] = []
    for filename in CHISE_FILES:
        path = cache_dir / "chise" / CHISE_REV / filename
        data = path.read_bytes() if path.exists() else _download(CHISE_BASE + filename, path)
        chise_data.append((filename, data))
    chise = b"\n".join(
        (b";; FILE " + name.encode("ascii") + b"\n" + data)
        for name, data in chise_data
    )
    return {
        "unihan": (unihan, hashlib.sha256(unihan).hexdigest()),
        "cjkvi_ids": (cjkvi, hashlib.sha256(cjkvi).hexdigest()),
        "chise_ids": (chise, hashlib.sha256(chise).hexdigest()),
    }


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


def _parse_codepoint(token: str) -> int | None:
    token = token.strip()
    match = re.fullmatch(r"U\+([0-9A-Fa-f]{4,6})|U-([0-9A-Fa-f]{4,8})", token)
    if not match:
        return None
    return int(match.group(1) or match.group(2), 16)


def parse_ids_lines(data: bytes, source_id: str) -> dict[int, list[dict[str, str]]]:
    found: dict[int, list[dict[str, str]]] = defaultdict(list)
    current_file = ""
    file_line_no = 0
    for line_no, raw in enumerate(data.decode("utf-8-sig").splitlines(), 1):
        line = raw.strip()
        if line.startswith(";; FILE "):
            current_file = line[len(";; FILE "):].strip()
            file_line_no = 0
            continue
        file_line_no += 1
        if not line or line.startswith((";", "#")):
            continue
        cols = raw.split("\t")
        cp = _parse_codepoint(cols[0]) if cols else None
        if cp is None or len(cols) < 3:
            continue
        glyph, expression = cols[1], cols[2]
        apparent = None
        alternatives = []
        for extra in cols[3:]:
            if extra.startswith("@apparent="):
                apparent = extra[len("@apparent="):]
            elif extra.strip():
                alternatives.append(extra.strip())
        found[cp].append({
            "glyph": glyph, "expression": expression, "apparent": apparent or "",
            "alternatives": alternatives,
            "source_id": source_id, "locator": (
                f"{current_file}:line:{file_line_no}" if current_file else f"line:{line_no}"
            ),
        })
    return dict(found)


def _ids_tokens(expression: str) -> list[str]:
    tokens: list[str] = []
    i = 0
    while i < len(expression):
        ch = expression[i]
        if ch.isspace():
            i += 1
        elif ch == "&":
            end = expression.find(";", i)
            if end < 0:
                tokens.append(expression[i:])
                break
            tokens.append(expression[i:end + 1])
            i = end + 1
        else:
            tokens.append(ch)
            i += 1
    return tokens


def parse_ids_tree(expression: str, record_id: str) -> dict[str, Any]:
    # CJKVI appends source-region tags such as [GTKV] after an IDS. Preserve
    # the full raw_expression in the record, but exclude that tag from parsing.
    parser_expression = re.sub(r"\[[A-Z]+\]$", "", expression)
    tokens = _ids_tokens(parser_expression)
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
        if token.startswith("&") or len(token) != 1:
            return {
                "node_id": node_id, "sequence": sequence, "node_type": "unknown",
                "raw_token": token,
            }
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
        }


def _source_ref(source_id: str, digest: str, revision: str, locator: str = "") -> dict[str, Any]:
    urls = {
        "unihan": UNIHAN_URL,
        "cjkvi_ids": CJKVI_URL,
        "chise_ids": f"https://github.com/chise/ids/tree/{CHISE_REV}",
    }
    return {
        "schema_id": "cwsr.source_reference", "schema_version": "1.0.0",
        "source_ref_id": f"src-{source_id}-{digest[:8]}-{hashlib.sha256(locator.encode('utf-8')).hexdigest()[:8]}",
        "source_id": source_id, "external_record_id": revision,
        "role": "other", "locator": locator, "source_url": urls[source_id],
        "content_sha256": digest,
        "notes": f"Source license: {SOURCE_LICENSES[source_id]}. Dataset revision: {revision}.",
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
                  cjkvi: dict[int, list[dict[str, str]]],
                  chise: dict[int, list[dict[str, str]]],
                  digests: dict[str, str]) -> list[dict[str, Any]]:
    records = []
    for cp in sorted(unihan):
        props = unihan[cp]
        glyph = chr(cp)
        record_id = f"cwsr.character.U+{cp:04X}"
        unihan_ref = _source_ref(
            "unihan", digests["unihan"], "Unicode-18.0.0", f"U+{cp:04X}"
        )
        base_decompositions: list[dict[str, Any]] = []
        variant_forms: list[dict[str, Any]] = []
        for sid, entries in (("cjkvi_ids", cjkvi.get(cp, [])),
                             ("chise_ids", chise.get(cp, []))):
            for ix, entry in enumerate(entries, 1):
                locator = entry.get("locator", "")
                source_file = locator.split(":line:", 1)[0] if ":line:" in locator else ""
                entry_ref = _source_ref(
                    sid, digests[sid],
                    CJKVI_REV if sid == "cjkvi_ids" else CHISE_REV,
                    locator,
                )
                is_glyph_form = sid == "chise_ids" and source_file in CHISE_GLYPH_FILES
                target_decompositions: list[dict[str, Any]]
                variant_form: dict[str, Any] | None = None
                if is_glyph_form:
                    form_slug = re.sub(r"[^A-Za-z0-9]+", "-", source_file).strip("-").lower()
                    regional = source_file.startswith("IDS-JIS-") or source_file.startswith("IDS-CNS-")
                    variant_form = {
                        "form_id": f"form-U+{cp:04X}-{form_slug}-{ix}",
                        "glyph": entry.get("glyph") or glyph,
                        "form_kind": "regional_variant" if regional else "source_attested_variant",
                        "status": "candidate",
                        "source_refs": [entry_ref],
                        "decompositions": [],
                        "limitations": [
                            "Source-attested glyph record; exact regional rendering and applicability require review.",
                            "IDS structure does not establish calligraphic stroke order or execution.",
                        ],
                        "witness": {
                            "work_or_standard": source_file,
                            "edition": CHISE_REV,
                            "repository": "https://github.com/chise/ids",
                            "object_id": f"U+{cp:04X}",
                        },
                    }
                    if source_file.startswith("IDS-JIS-"):
                        variant_form["script_profile"] = "ja-JP"
                    elif source_file.startswith("IDS-CNS-"):
                        variant_form["script_profile"] = "zh-Hant"
                    target_decompositions = variant_form["decompositions"]
                    variant_forms.append(variant_form)
                else:
                    target_decompositions = base_decompositions

                expressions = [("functional", entry["expression"])]
                expressions.extend(
                    (f"alternative_{alt_ix}", alt)
                    for alt_ix, alt in enumerate(entry.get("alternatives", []), 1)
                )
                expressions.append(("apparent", entry.get("apparent", "")))
                for suffix, expression in expressions:
                    if not expression:
                        continue
                    did = f"{record_id}-{sid}-{ix}-{suffix}"
                    target_decompositions.append({
                        "decomposition_id": did,
                        "analysis_model": "structural_analysis",
                        "method": f"{sid} IDS {suffix} expression; original source string preserved",
                        "raw_expression": expression,
                        "parser": {"name": "cjk-ids-parser", "version": VERSION,
                                   "grammar": "Unicode Ideographic Description Characters and source tokens"},
                        "tree": parse_ids_tree(expression, did),
                        "status": "candidate", "source_refs": [entry_ref],
                        "limitations": [
                            "IDS is a structural description, not etymology or calligraphic component analysis.",
                            "CJKVI ids.txt is CHISE-derived; matching entries are one lineage, not independent corroboration.",
                            "Unencoded and source-specific tokens remain verbatim and unresolved.",
                        ],
                    })

        if len({d["raw_expression"] for d in base_decompositions}) > 1:
            conflict_note = "Multiple distinct source decompositions are retained as separate candidate analyses; no source is silently preferred."
        else:
            conflict_note = "No independent glyph-form or calligraphic validation is implied."
        base_form = {
            "form_id": f"form-U+{cp:04X}-unicode",
            "glyph": glyph, "form_kind": "unknown", "status": "candidate",
            "source_refs": [unihan_ref], "decompositions": base_decompositions,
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
            "epistemic_status": "candidate",
            "source_refs": [unihan_ref],
            "source_properties": props,
            "forms": [base_form, *variant_forms],
            "language_profiles": _language_profiles(props, [unihan_ref]),
            "notes": "Generated from Unihan properties and source-scoped IDS analyses. No Li Bai sample records are read or migrated.",
        })
    return records

def write_corpus(records: list[dict[str, Any]], output: Path, source_manifest: dict[str, Any],
                 overwrite: bool = False) -> dict[str, int]:
    output.mkdir(parents=True, exist_ok=True)
    ordered = sorted(records, key=lambda r: int(r["identity"]["unicode_codepoints"][0], 16))
    expected = {"index.json"} | {f"characters_{i:04d}.json"
        for i in range(1, (len(ordered) + SHARD_SIZE - 1) // SHARD_SIZE + 1)}
    existing = {p.name for p in output.iterdir() if p.is_file() and
                (p.name == "index.json" or re.fullmatch(r"characters_\d{4}\.json", p.name))}
    if existing and not overwrite:
        raise FileExistsError("Character corpus output already exists; pass --overwrite after review.")
    entries = []
    for offset in range(0, len(ordered), SHARD_SIZE):
        shard_no = offset // SHARD_SIZE + 1
        filename = f"characters_{shard_no:04d}.json"
        chunk = ordered[offset:offset + SHARD_SIZE]
        payload = {"schema_version": VERSION, "source_manifest": source_manifest, "records": chunk}
        _atomic_json(output / filename, payload, overwrite)
        entries.extend({"unicode": f"U+{int(r['identity']['unicode_codepoints'][0],16):04X}",
                        "file": filename} for r in chunk)
    _atomic_json(output / "index.json", {"schema_version": VERSION, "entries": entries}, overwrite)
    for stale in existing - expected:
        (output / stale).unlink()
    return {"characters": len(ordered), "shards": (len(ordered) + SHARD_SIZE - 1) // SHARD_SIZE,
            "index_entries": len(entries)}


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

    character_path = ROOT / "layer2_notation" / "notation_system" / "schemas" / "cwsr-character.schema.json"
    source_path = ROOT / "layer2_notation" / "notation_system" / "schemas" / "cwsr-source-reference.schema.json"
    character_schema = json.loads(character_path.read_text(encoding="utf-8"))
    source_schema = json.loads(source_path.read_text(encoding="utf-8"))
    registry = Registry().with_resource(
        character_schema["$id"], Resource.from_contents(character_schema)
    ).with_resource(source_schema["$id"], Resource.from_contents(source_schema))
    validator = Draft202012Validator(character_schema, registry=registry)
    errors = []
    for index, record in enumerate(records):
        for error in validator.iter_errors(record):
            location = "/".join(str(part) for part in error.absolute_path)
            errors.append(f"record[{index}]/{location}: {error.message}")
    if errors:
        raise ValueError("Generated character records failed schema validation:\\n" + "\\n".join(errors))


def validate_corpus_files(output: Path) -> None:
    """Validate the index, every shard, and their Unicode-to-file cross-references."""
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource

    schema_dir = ROOT / "layer2_notation" / "notation_system" / "schemas"
    index_schema = json.loads((schema_dir / "cwsr-character-index.schema.json").read_text(encoding="utf-8"))
    shard_schema = json.loads((schema_dir / "cwsr-character-shard.schema.json").read_text(encoding="utf-8"))
    character_schema = json.loads((schema_dir / "cwsr-character.schema.json").read_text(encoding="utf-8"))
    source_schema = json.loads((schema_dir / "cwsr-source-reference.schema.json").read_text(encoding="utf-8"))
    index = json.loads((output / "index.json").read_text(encoding="utf-8"))
    Draft202012Validator(index_schema).validate(index)

    registry = Registry().with_resource(
        character_schema["$id"], Resource.from_contents(character_schema)
    ).with_resource(source_schema["$id"], Resource.from_contents(source_schema))
    shard_validator = Draft202012Validator(shard_schema, registry=registry)
    indexed: dict[str, str] = {}
    for entry in index["entries"]:
        unicode_id = entry["unicode"]
        if unicode_id in indexed:
            raise ValueError(f"Duplicate Unicode entry in character index: {unicode_id}")
        indexed[unicode_id] = entry["file"]
        if not (output / entry["file"]).is_file():
            raise ValueError(f"Index points to a missing character shard: {entry['file']}")

    observed: dict[str, str] = {}
    for shard_path in sorted(output.glob("characters_*.json")):
        shard = json.loads(shard_path.read_text(encoding="utf-8"))
        shard_validator.validate(shard)
        for record in shard["records"]:
            cp = record["identity"]["unicode_codepoints"][0]
            unicode_id = f"U+{int(cp, 16):04X}"
            if unicode_id in observed:
                raise ValueError(f"Duplicate character record across shards: {unicode_id}")
            observed[unicode_id] = shard_path.name
    if indexed != observed:
        missing = sorted(set(observed) - set(indexed))
        dangling = sorted(set(indexed) - set(observed))
        wrong_file = sorted(key for key in set(indexed) & set(observed)
                            if indexed[key] != observed[key])
        raise ValueError(
            f"Character index/shard mismatch: missing={missing[:5]}, "
            f"dangling={dangling[:5]}, wrong_file={wrong_file[:5]}"
        )


def run(output: Path, cache: Path, overwrite: bool = False) -> dict[str, int]:
    acquired = acquire(cache)
    unihan_bytes = acquired["unihan"][0]
    cjkvi_bytes = acquired["cjkvi_ids"][0]
    chise_bytes = acquired["chise_ids"][0]
    unihan = parse_unihan(unihan_bytes)
    cjkvi = parse_ids_lines(cjkvi_bytes, "cjkvi_ids")
    chise = parse_ids_lines(chise_bytes, "chise_ids")
    digests = {key: value[1] for key, value in acquired.items()}
    records = build_records(unihan, cjkvi, chise, digests)
    validate_records(records)
    manifest = {
        "importer_version": VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "sources": [
            {"source_id": "unihan", "version": "18.0.0", "url": UNIHAN_URL,
             "sha256": digests["unihan"], "license": SOURCE_LICENSES["unihan"]},
            {"source_id": "cjkvi_ids", "revision": CJKVI_REV, "url": CJKVI_URL,
             "sha256": digests["cjkvi_ids"], "license": SOURCE_LICENSES["cjkvi_ids"],
             "lineage": "CHISE-derived; do not count overlapping entries as independent corroboration"},
            {"source_id": "chise_ids", "revision": CHISE_REV, "url": CHISE_BASE,
             "sha256": digests["chise_ids"], "license": SOURCE_LICENSES["chise_ids"]},
        ],
        "data_license_policy": "Third-party data retain source-specific terms; repository MIT license does not relicense corpus data.",
        "excluded_inputs": ["Li Bai / 17-character sample", "legacy per-poem character files"],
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
