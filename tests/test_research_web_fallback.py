"""Tests for local-first, public-web-last notation research fallback."""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
import unittest

from layer1_intelligence.notation_system_develop.research_agents import (
    NotationResearchAgent,
)
from layer1_intelligence.notation_system_develop.research_models import SourceRecord
from layer1_intelligence.notation_authoring.character_knowledge_resolver import (
    run_notation_agent_for_character_gaps,
)


class FakeProvider:
    def __init__(self, name, sources=None, error=None):
        self.name = name
        self.sources = list(sources or [])
        self.error = error
        self.calls = 0

    def search(self, query):
        self.calls += 1
        if self.error:
            raise RuntimeError(self.error)
        return self.sources


class FakeReader:
    def __init__(self, failures=None):
        self.failures = set(failures or [])

    def read(self, source):
        if source.uri in self.failures:
            raise RuntimeError("document could not be read")
        return "A retrieved source text for human review."


class ResearchWebFallbackTests(unittest.TestCase):
    def source(self, title, uri):
        return SourceRecord(title=title, uri=uri, source_type="test")

    def test_web_is_used_only_when_local_catalog_has_no_results(self):
        local = FakeProvider("local", [])
        web = FakeProvider("web", [self.source("Web source", "https://example.org/a")])
        report = NotationResearchAgent(
            [local, web], FakeReader(), fallback_on_empty=True
        ).run("research a character")
        self.assertEqual(local.calls, 1)
        self.assertEqual(web.calls, 1)
        self.assertEqual(report.selected_provider, "FakeProvider")
        self.assertEqual(report.research_fallback_status, "source_text_retrieved")
        self.assertEqual(len(report.inspected), 1)

    def test_web_is_used_when_local_sources_cannot_be_read(self):
        local_source = self.source("Broken local", "https://local.example/a")
        web_source = self.source("Readable web", "https://web.example/a")
        local = FakeProvider("local", [local_source])
        web = FakeProvider("web", [web_source])
        report = NotationResearchAgent(
            [local, web], FakeReader(failures={local_source.uri}),
            fallback_on_empty=True,
        ).run("research a character")
        self.assertEqual(web.calls, 1)
        self.assertEqual(report.inspected[0]["uri"], web_source.uri)
        self.assertTrue(any("document could not be read" in item
                            for item in report.limitations))

    def test_web_is_not_used_when_local_source_is_readable(self):
        local = FakeProvider(
            "local", [self.source("Local source", "https://local.example/a")]
        )
        web = FakeProvider(
            "web", [self.source("Web source", "https://web.example/a")]
        )
        report = NotationResearchAgent(
            [local, web], FakeReader(), fallback_on_empty=True
        ).run("research a character")
        self.assertEqual(local.calls, 1)
        self.assertEqual(web.calls, 0)
        self.assertEqual(report.inspected[0]["uri"], "https://local.example/a")

    def test_agent_failure_identifies_unresolved_glyph_for_human_correction(self):
        class BrokenAgent:
            def run(self, request):
                raise RuntimeError("web search unavailable")

        report = run_notation_agent_for_character_gaps(
            {
                "occurrences": [{
                    "glyph": "静",
                    "script_profile": "kaishu",
                    "gaps": ["missing reviewed primary stroke sequence"],
                }]
            },
            repository_root=__import__("pathlib").Path("."),
            use_web=True,
            agent=BrokenAgent(),
        )
        self.assertEqual(report["status"], "agent_unavailable")
        self.assertTrue(report["human_review_required"])
        self.assertEqual(report["unresolved_characters"][0]["glyph"], "静")
        self.assertIn("manually supply or correct", report["human_action"])

    def test_all_provider_failures_are_visible_in_report(self):
        local = FakeProvider("local", error="catalog unavailable")
        web = FakeProvider("web", error="web credentials unavailable")
        report = NotationResearchAgent(
            [local, web], FakeReader(), fallback_on_empty=True
        ).run("research a character")
        self.assertEqual(report.research_fallback_status,
                         "all_providers_failed_or_returned_no_readable_sources")
        self.assertEqual(len(report.limitations), 2)
        self.assertIn("catalog unavailable", report.limitations[0])
        self.assertIn("web credentials unavailable", report.limitations[1])
        self.assertEqual(report.inspected, [])


if __name__ == "__main__":
    unittest.main()
