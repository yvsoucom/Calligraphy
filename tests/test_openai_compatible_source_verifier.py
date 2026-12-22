# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
"""Offline tests for the configurable trusted-source model adapter."""

import json
import os
import unittest
from unittest.mock import patch

from layer1_intelligence.notation_system_develop.openai_compatible_source_verifier import (
    OpenAICompatibleTrustedSourceVerifier,
)


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def read(self):
        return self.payload


class OpenAICompatibleVerifierTests(unittest.TestCase):
    def test_from_env_requires_credentials_and_model(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(OpenAICompatibleTrustedSourceVerifier.from_env(required=False))
            with self.assertRaises(RuntimeError):
                OpenAICompatibleTrustedSourceVerifier.from_env()

    def test_from_env_reads_configured_values(self):
        values = {
            "CALLIGRAPHY_VERIFIER_API_KEY": "test-key",
            "CALLIGRAPHY_VERIFIER_MODEL": "test-model",
            "CALLIGRAPHY_VERIFIER_BASE_URL": "https://api.example/v1/",
            "CALLIGRAPHY_VERIFIER_TIMEOUT": "15",
        }
        with patch.dict(os.environ, values, clear=True):
            backend = OpenAICompatibleTrustedSourceVerifier.from_env()
        self.assertEqual(backend.model, "test-model")
        self.assertEqual(backend.base_url, "https://api.example/v1")
        self.assertEqual(backend.timeout, 15)

    def test_assess_profile_sends_inspected_pages_and_parses_json(self):
        proposal = {
            "decision": "deferred",
            "display_name": "Example Museum",
            "category": "museum_library",
        }
        envelope = {"choices": [{"message": {"content": json.dumps(proposal)}}]}
        captured = {}

        def opener(request, timeout):
            captured["url"] = request.full_url
            captured["headers"] = request.headers
            captured["timeout"] = timeout
            captured["body"] = json.loads(request.data.decode("utf-8"))
            return FakeResponse(json.dumps(envelope).encode("utf-8"))

        backend = OpenAICompatibleTrustedSourceVerifier(
            "secret-test-key", "test-model", "https://api.example/v1", opener=opener
        )
        inspected = [{
            "source_id": "s1",
            "title": "Official page",
            "uri": "https://museum.example/about",
            "text": "The Example Museum is a public museum.",
        }]
        result = backend.assess_profile({
            "display_name": "Example Museum", "category": "museum_library"
        }, inspected)

        self.assertEqual(result, proposal)
        self.assertEqual(captured["url"], "https://api.example/v1/chat/completions")
        self.assertEqual(captured["timeout"], 60)
        self.assertEqual(captured["body"]["model"], "test-model")
        user_content = captured["body"]["messages"][1]["content"]
        self.assertIn("The Example Museum is a public museum.", user_content)
        self.assertNotIn("secret-test-key", json.dumps(captured["body"]))

    def test_empty_inspected_sources_rejected(self):
        backend = OpenAICompatibleTrustedSourceVerifier("key", "model")
        with self.assertRaises(ValueError):
            backend.assess_profile({"display_name": "X"}, [])


if __name__ == "__main__":
    unittest.main()
