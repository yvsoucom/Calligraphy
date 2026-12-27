"""Tests for CNS11643 retrieval, cache, IDS parsing and recursive expansion.

Copyright (c) 2025-2026 Lican Huang
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for details.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from layer1_intelligence.notation_authoring.cns11643_provider import (
    CNS11643Provider,
    _parse_ids_expression,
    apply_cns11643_component_trees,
    build_cns_component_tree,
)


def record(glyph, ids, cns):
    return {
        "glyph": glyph,
        "unicode_codepoint": f"U+{ord(glyph):04X}",
        "cns_code": cns,
        "ids_expression": ids,
        "record_url": f"https://www.cns11643.gov.tw/wordView.jsp?ID={ord(glyph)}",
        "retrieved_at": "2026-12-28T00:00:00Z",
        "content_sha256": "a" * 64,
        "source_profile": "CNS11643 standard-glyph database",
    }


class FakeProvider:
    def __init__(self, records):
        self.records = records
        self.calls = []

    def lookup(self, glyph):
        self.calls.append(glyph)
        value = self.records.get(glyph)
        return (dict(value), "cache_hit") if value else (None, "no_record")


class CNS11643ProviderTests(unittest.TestCase):
    def test_parses_nested_binary_and_ternary_operators(self):
        parsed = _parse_ids_expression("⿱⿰木目⿲一丨丶")
        self.assertEqual(parsed["operator"], "⿱")
        self.assertEqual(parsed["children"][0]["operator"], "⿰")
        self.assertEqual(parsed["children"][1]["operator"], "⿲")
        self.assertIsNone(_parse_ids_expression("⿰↔臣臣"))
        self.assertIsNone(_parse_ids_expression("⿰土"))

    def test_online_lookup_checks_exact_unicode_and_caches(self):
        calls = []
        search_html = '<html><a href="wordView.jsp?ID=83810">地</a></html>'
        detail_html = (
            "<html>Word Information CNS 1-4762 Unicode U+5730 "
            "IDS ⿰土也 Component</html>"
        )

        def fetcher(url):
            calls.append(url)
            return search_html if "search.jsp" in url else detail_html

        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / "records.json"
            provider = CNS11643Provider(cache, online=True, fetcher=fetcher)
            found, status = provider.lookup("地")
            self.assertEqual(status, "retrieved")
            self.assertEqual(found["cns_code"], "1-4762")
            self.assertEqual(found["ids_expression"], "⿰土也")
            self.assertEqual(len(calls), 2)

            offline = CNS11643Provider(cache, online=False)
            cached, cached_status = offline.lookup("地")
            self.assertEqual(cached_status, "cache_hit")
            self.assertEqual(cached["unicode_codepoint"], "U+5730")

    def test_wrong_unicode_detail_is_rejected(self):
        def fetcher(url):
            if "search.jsp" in url:
                return '<a href="wordView.jsp?ID=1">地</a>'
            return "<html>Unicode U+5731 IDS ⿰土也 Component</html>"

        with tempfile.TemporaryDirectory() as directory:
            provider = CNS11643Provider(Path(directory) / "cache.json",
                                        online=True, fetcher=fetcher)
            result, status = provider.lookup("地")
            self.assertIsNone(result)
            self.assertEqual(status, "no_record")

    def test_recursive_tree_retains_source_ids_and_unresolved_leaves(self):
        fake = FakeProvider({
            "明": record("明", "⿰日月", "1-xxxx"),
            "月": record("月", None, "1-yyyy"),
        })
        tree, report = build_cns_component_tree("明", fake, script_profile="kaishu")
        self.assertEqual(report["status"], "attached_candidate")
        self.assertEqual(tree["root"]["relation_operator"], "⿰")
        self.assertEqual([x["position"] for x in tree["root"]["children"]], ["left", "right"])
        self.assertEqual(tree["root"]["children"][0]["decomposition_status"], "unresolved")
        self.assertEqual(tree["root"]["children"][1]["decomposition_status"], "candidate")
        self.assertEqual(tree["source_records"][0]["ids_expression"], "⿰日月")
        self.assertNotIn("geometry", tree["root"])
        self.assertNotIn("stroke_refs", tree["root"])

    def test_nested_operator_positions_are_preserved(self):
        fake = FakeProvider({"明": record("明", "⿰日⿱一丨", "1-xxxx")})
        tree, _ = build_cns_component_tree("明", fake, script_profile="kaishu")
        right = tree["root"]["children"][1]
        self.assertEqual(right["relation_operator"], "⿱")
        self.assertEqual([x["position"] for x in right["children"]], ["top", "bottom"])

    def test_score_integration_keeps_existing_reviewed_tree(self):
        fake = FakeProvider({"明": record("明", "⿰日月", "1-xxxx")})
        score = {"work": {"pages": [{"lines": [{"characters": [
            {"character_id": "char-1", "glyph": "明", "component_tree": {"existing": True}},
            {"character_id": "char-2", "glyph": "明"},
        ]}]}]}}
        report = apply_cns11643_component_trees(
            score, script_profile="kaishu", provider=fake)
        characters = score["work"]["pages"][0]["lines"][0]["characters"]
        self.assertEqual(characters[0]["component_tree"], {"existing": True})
        self.assertIn("source_records", characters[1]["component_tree"])
        self.assertEqual(report["examined_occurrences"], 2)
        self.assertEqual(report["attached_occurrences"], 1)


if __name__ == "__main__":
    unittest.main()
