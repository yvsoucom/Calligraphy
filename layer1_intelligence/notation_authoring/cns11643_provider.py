"""CNS11643 record retrieval, cache, and conservative recursive IDS expansion.

Copyright (c) 2025-2026 Lican Huang
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for details.

CNS11643 data is an external standard-glyph reference, not proof of a
calligraphy-style-specific glyph form. Its trees remain candidates until
reviewed against the exact exemplar. No geometry or stroke ownership is inferred.
"""
from __future__ import annotations

import hashlib
import html
from html.parser import HTMLParser
import json
import re
import time
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlencode, urljoin
from urllib.request import Request, urlopen

BASE_URL = "https://www.cns11643.gov.tw/"
UNICODE_QUERY_URL = urljoin(BASE_URL, "search.jsp")
DEFAULT_CACHE_PATH = Path.home() / ".cache" / "calligraphy" / "cns11643" / "records.json"
IDC_ARITY = {
    "⿰": 2, "⿱": 2, "⿴": 2, "⿵": 2, "⿶": 2, "⿷": 2,
    "⿸": 2, "⿹": 2, "⿺": 2, "⿻": 2, "⿼": 2, "⿽": 2,
    "⿲": 3, "⿳": 3,
}
POSITION_ROLES = {
    "⿰": ("left", "right"),
    "⿱": ("top", "bottom"),
    "⿲": ("left", "middle", "right"),
    "⿳": ("top", "middle", "bottom"),
    "⿴": ("enclosing", "enclosed"),
    "⿵": ("enclosing", "enclosed"),
    "⿶": ("enclosing", "enclosed"),
    "⿷": ("enclosing", "enclosed"),
    "⿸": ("enclosing", "enclosed"),
    "⿹": ("enclosing", "enclosed"),
    "⿺": ("enclosing", "enclosed"),
    "⿼": ("enclosing", "enclosed"),
    "⿽": ("enclosing", "enclosed"),
    "⿻": ("overlay", "underlay"),
}
SOURCE_PROFILE = "CNS11643 standard-glyph database"


class _PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.text_parts: list[str] = []
        self.links: list[str] = []

    def handle_data(self, data: str) -> None:
        if data.strip():
            self.text_parts.append(data.strip())

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)

    @property
    def text(self) -> str:
        return " ".join(self.text_parts)


def _parse_ids_expression(expression: str) -> dict[str, Any] | None:
    """Parse a CNS IDS expression without normalizing or discarding source syntax."""
    value = html.unescape(expression).strip()
    if not value or any(mark in value for mark in ("↔", "〾")):
        return None
    tokens = re.findall(r"&[A-Za-z0-9._-]+;|.", value, flags=re.DOTALL)
    cursor = 0

    def parse() -> dict[str, Any] | None:
        nonlocal cursor
        if cursor >= len(tokens):
            return None
        token = tokens[cursor]
        cursor += 1
        if token in IDC_ARITY:
            children = []
            for _ in range(IDC_ARITY[token]):
                child = parse()
                if child is None:
                    return None
                children.append(child)
            return {"operator": token, "children": children}
        if token in {"&"} or token.isspace():
            return None
        return {"glyph": token}

    tree = parse()
    if tree is None or cursor != len(tokens) or "operator" not in tree:
        return None
    return tree


def _extract_ids(text: str) -> str | None:
    match = re.search(r"\bIDS\s*(.+?)\s*(?:Component|部件|Stroke Order|筆順序|Other Information|其他資訊)", text, re.I)
    if not match:
        return None
    candidate = match.group(1).strip(" :：|")
    # Remove adjacent interface labels; retain IDC and operands exactly.
    candidate = re.sub(r"\s+", "", candidate)
    return candidate or None


def _extract_cns_code(text: str) -> str | None:
    match = re.search(r"\bCNS\s*(\d{1,2}-[0-9A-Fa-f]{4})", text, re.I)
    return match.group(1).upper() if match else None


def _is_single_ideograph(value: str) -> bool:
    if len(value) != 1:
        return False
    code = ord(value)
    return (
        0x3400 <= code <= 0x4DBF or 0x4E00 <= code <= 0x9FFF
        or 0xF900 <= code <= 0xFAFF or 0x20000 <= code <= 0x323AF
    )


class CNS11643Provider:
    """Fetch/cache official CNS11643 word records by exact Unicode scalar.

    Offline cache lookup is the default. Set online=True for bounded live
    retrieval. The fetcher injection point keeps tests deterministic.
    """

    def __init__(
        self,
        cache_path: Path | str | None = None,
        *,
        online: bool = False,
        timeout: float = 4.0,
        fetcher: Callable[[str], str] | None = None,
    ) -> None:
        self.cache_path = Path(cache_path) if cache_path else DEFAULT_CACHE_PATH
        self.online = online
        self.timeout = timeout
        self.fetcher = fetcher or (lambda url: self._fetch_url(url, timeout=self.timeout))
        self._records: dict[str, dict[str, Any]] = {}
        self._load_cache()

    @staticmethod
    def _fetch_url(url: str, timeout: float = 4.0) -> str:
        request = Request(url, headers={"User-Agent": "Calligraphy-CWSR/1.0 (research; contact: repository maintainer)"})
        with urlopen(request, timeout=timeout) as response:
            if response.status != 200:
                raise OSError(f"CNS11643 returned HTTP {response.status}")
            return response.read().decode("utf-8", "replace")

    def _load_cache(self) -> None:
        if not self.cache_path.is_file():
            return
        try:
            payload = json.loads(self.cache_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            return
        records = payload.get("records", {}) if isinstance(payload, dict) else {}
        if isinstance(records, dict):
            self._records = {
                glyph: record for glyph, record in records.items()
                if _is_single_ideograph(glyph) and isinstance(record, dict)
                and record.get("unicode_codepoint") == f"U+{ord(glyph):04X}"
            }

    def _save_cache(self) -> None:
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"cache_version": "1.0.0", "source_profile": SOURCE_PROFILE,
                   "records": self._records}
        temporary = self.cache_path.with_suffix(self.cache_path.suffix + ".tmp")
        temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(self.cache_path)

    def lookup(self, glyph: str) -> tuple[dict[str, Any] | None, str]:
        if not _is_single_ideograph(glyph):
            return None, "not_single_ideograph"
        cached = self._records.get(glyph)
        if cached:
            return dict(cached), "cache_hit"
        if not self.online:
            return None, "cache_miss_offline"
        try:
            record = self._fetch_record(glyph)
        except (OSError, ValueError, TimeoutError) as exc:
            return None, f"retrieval_error:{type(exc).__name__}"
        if record is None:
            return None, "no_record"
        self._records[glyph] = record
        try:
            self._save_cache()
        except OSError:
            # A valid fetched record can still be used for this run if the
            # local cache is read-only or temporarily unavailable.
            pass
        return dict(record), "retrieved"

    def _fetch_record(self, glyph: str) -> dict[str, Any] | None:
        codepoint = f"{ord(glyph):04X}"
        query = urlencode({"ID": "12", "SN": codepoint, "la": "1", "lang": "tw"})
        search_url = f"{UNICODE_QUERY_URL}?{query}"
        search_html = self.fetcher(search_url)
        search_page = _PageParser()
        search_page.feed(search_html)
        detail_links = [
            urljoin(BASE_URL, link) for link in search_page.links
            if "wordView.jsp" in link and re.search(r"[?&]ID=\d+", link)
        ]
        if not detail_links:
            return None
        # Only accept a detail page that reports the exact requested Unicode.
        detail_url = detail_links[0]
        detail_html = self.fetcher(detail_url)
        page = _PageParser()
        page.feed(detail_html)
        text = page.text
        unicode_match = re.search(r"Unicode\s+U\+([0-9A-Fa-f]{4,6})", text, re.I)
        if not unicode_match or int(unicode_match.group(1), 16) != ord(glyph):
            return None
        ids_expression = _extract_ids(text)
        return {
            "glyph": glyph,
            "unicode_codepoint": f"U+{codepoint}",
            "cns_code": _extract_cns_code(text),
            "ids_expression": ids_expression,
            "record_url": detail_url,
            "retrieved_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "content_sha256": hashlib.sha256(detail_html.encode("utf-8")).hexdigest(),
            "source_profile": SOURCE_PROFILE,
        }


def build_cns_component_tree(
    glyph: str,
    provider: CNS11643Provider,
    *,
    script_profile: str,
    max_depth: int = 12,
    max_records: int = 256,
) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    """Expand CNS IDS records recursively; retain CNS syntax and candidate status."""
    records: dict[str, dict[str, Any]] = {}
    lookup_status: dict[str, str] = {}
    active: set[str] = set()

    def visit(value: str, depth: int) -> dict[str, Any]:
        if depth > max_depth or value in active or len(records) >= max_records:
            return {"node_id": f"cns-{ord(value[0]):X}" if value else "cns-unresolved",
                    "glyph": value, "decomposition_status": "unresolved",
                    "notes": "Recursion depth, cycle, or record-count guard."}
        record, status = provider.lookup(value)
        lookup_status[value] = status
        if record is None:
            return {"node_id": f"cns-{ord(value[0]):X}" if value else "cns-unresolved",
                    "glyph": value, "decomposition_status": "unresolved",
                    "notes": status}
        records[value] = record
        ids_expression = record.get("ids_expression")
        parsed = _parse_ids_expression(ids_expression) if ids_expression else None
        node = {
            "node_id": f"cns-{ord(value):X}",
            "glyph": value,
            "decomposition_status": "candidate",
            "source_refs": [record["record_url"]],
        }
        if parsed is None:
            node["notes"] = "CNS record found; no parseable IDS tree. This is not proof of an atomic character."
            return node
        active.add(value)
        operator = parsed["operator"]
        children = []
        for index, child_spec in enumerate(parsed["children"]):
            child_glyph = child_spec.get("glyph")
            if child_glyph is not None:
                child = visit(child_glyph, depth + 1) if _is_single_ideograph(child_glyph) else {
                    "node_id": f"cns-token-{index + 1}", "glyph": child_glyph,
                    "decomposition_status": "unresolved",
                    "notes": "Non-ideograph IDS operand or CNS component token; not recursively queried.",
                }
            else:
                child = expand_nested(child_spec, depth + 1)
            child["position"] = POSITION_ROLES[operator][index]
            children.append(child)
        active.remove(value)
        node.update({"relation_operator": operator,
                     "operand_order": list(range(1, len(children) + 1)),
                     "children": children})
        return node

    def expand_nested(spec: dict[str, Any], depth: int) -> dict[str, Any]:
        operator = spec["operator"]
        children = [expand_nested_or_visit(child, depth + 1) for child in spec["children"]]
        for index, child in enumerate(children):
            child["position"] = POSITION_ROLES[operator][index]
        node = {"node_id": f"cns-op-{operator}-{depth}", "glyph": operator,
                "decomposition_status": "candidate", "relation_operator": operator,
                "operand_order": list(range(1, len(children) + 1)), "children": children}
        return node

    def expand_nested_or_visit(spec: dict[str, Any], depth: int) -> dict[str, Any]:
        if "glyph" in spec:
            value = spec["glyph"]
            return visit(value, depth) if _is_single_ideograph(value) else {
                "node_id": f"cns-token-{depth}", "glyph": value,
                "decomposition_status": "unresolved",
                "notes": "Non-ideograph IDS operand; not recursively queried.",
            }
        return expand_nested(spec, depth)

    root_record, root_status = provider.lookup(glyph)
    if root_record is None:
        return None, {"status": root_status, "glyph": glyph, "lookup_status": lookup_status}
    records[glyph] = root_record
    ids_expression = root_record.get("ids_expression")
    parsed = _parse_ids_expression(ids_expression) if ids_expression else None
    if parsed is None:
        return None, {"status": "record_without_parseable_ids", "glyph": glyph,
                      "record_url": root_record.get("record_url"),
                      "ids_expression": ids_expression, "lookup_status": lookup_status}
    root = visit(glyph, 0)
    if "children" not in root:
        return None, {"status": "ids_tree_unavailable", "glyph": glyph,
                      "lookup_status": lookup_status}
    source_records = [records[key] for key in sorted(records)]
    source_refs = sorted({item["record_url"] for item in source_records if item.get("record_url")})
    tree = {
        "notation": "unicode_ids",
        "analysis_kind": "external_graphic_structure",
        "glyph_form_ref": f"cns11643:{root_record['unicode_codepoint']}:{root_record.get('cns_code') or 'unmapped'}",
        "script_profile": script_profile,
        "source_profile": SOURCE_PROFILE,
        "character_form_type": "compound",
        "root": root,
        "source_refs": source_refs,
        "source_records": source_records,
        "notes": ("CNS11643 standard-glyph IDS candidate. Recursive expansions follow separate "
                  "exact-Unicode child records. Not validated as a calligraphy-style-specific "
                  "exemplar; no metric geometry or stroke ownership is implied."),
    }
    return tree, {
        "status": "attached_candidate",
        "glyph": glyph,
        "root_ids_expression": ids_expression,
        "recursive_depth": _tree_depth(root),
        "record_count": len(source_records),
        "lookup_status": lookup_status,
    }


def _tree_depth(node: dict[str, Any]) -> int:
    return 1 + max((_tree_depth(child) for child in node.get("children", [])), default=0)


def apply_cns11643_component_trees(
    score: dict[str, Any],
    *,
    script_profile: str,
    provider: CNS11643Provider,
    enabled: bool = True,
) -> dict[str, Any]:
    """Attach CNS-derived candidate trees where no explicit/reviewed tree exists."""
    report = {"enabled": enabled, "examined_occurrences": 0, "attached_occurrences": 0,
              "cache_hits_or_retrievals": 0, "unresolved_or_missing": [],
              "source_profile": SOURCE_PROFILE,
              "policy": "CNS IDS remains candidate evidence pending exact calligraphy-exemplar review"}
    if not enabled:
        return report
    for page in score.get("work", {}).get("pages", []):
        for line in page.get("lines", []):
            for character in line.get("characters", []):
                report["examined_occurrences"] += 1
                if isinstance(character.get("component_tree"), dict):
                    continue
                glyph = character.get("glyph")
                tree, result = build_cns_component_tree(
                    glyph, provider, script_profile=script_profile)
                if tree is None:
                    report["unresolved_or_missing"].append(
                        {"character_id": character.get("character_id"), **result})
                    continue
                occurrence_id = character.get("character_id", "character")
                def namespace(node: dict[str, Any], path: str = "root") -> None:
                    node["node_id"] = f"{occurrence_id}:cns11643:{path}:{node['node_id']}"
                    for index, child in enumerate(node.get("children", []), 1):
                        namespace(child, f"{path}.{index}")
                namespace(tree["root"])
                character["component_tree"] = tree
                report["attached_occurrences"] += 1
                report["cache_hits_or_retrievals"] += result["record_count"]
    return report
