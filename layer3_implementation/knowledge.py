# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

"""Knowledge access for Layer-3 interpretation.

Layer 3 consumes knowledge; it does not author or validate the knowledge base.
The bundled rules are deliberately generic and provisional. Replace or extend
them with Layer-1 evidence records and expert-reviewed script-specific rules.
"""
from __future__ import annotations

from copy import deepcopy


BUILTIN_KNOWLEDGE = {
    "knowledge_version": "0.1.0",
    "status": "provisional",
    "description": "Generic action semantics for prototype score interpretation; not historical prescriptions.",
    "scripts": ["kaishu", "xingshu", "caoshu", "lishu", "zhuanshu"],
    "action_defaults": {
        "enter": {"dynamics": "light", "pace": "slow", "ink": "moist"},
        "press": {"dynamics": "medium", "pace": "slow", "ink": "moist"},
        "move": {"dynamics": "medium", "pace": "moderate", "ink": "moist"},
        "accelerate": {"dynamics": "medium", "pace": "quick", "ink": "moist"},
        "decelerate": {"dynamics": "medium", "pace": "slow", "ink": "moist"},
        "turn": {"dynamics": "medium", "pace": "slow", "ink": "moist"},
        "pause": {"dynamics": "light", "pace": "very_slow", "ink": "wet"},
        "lift": {"dynamics": "very_light", "pace": "quick", "ink": "moist"},
        "connect": {"dynamics": "light", "pace": "quick", "ink": "moist"},
        "finish": {"dynamics": "light", "pace": "slow", "ink": "moist"}
    },
    "sources": [{
        "source_id": "cwsr-generic-action-semantics-001",
        "kind": "prototype_rule_set",
        "reference": None,
        "validation": "provisional",
        "confidence": 0.35,
        "note": "Generic semantic defaults only; not a claim about any named calligrapher or script tradition."
    }]
}


class KnowledgeAdapter:
    """Small read-only adapter over a Layer-1-exported knowledge document."""

    def __init__(self, knowledge=None):
        self._knowledge = deepcopy(knowledge if knowledge is not None else BUILTIN_KNOWLEDGE)
        if not isinstance(self._knowledge, dict):
            raise TypeError("knowledge must be a dictionary")
        self._rules = self._knowledge.get("action_defaults", {})
        if not isinstance(self._rules, dict):
            raise ValueError("knowledge.action_defaults must be an object")

    @property
    def version(self):
        return self._knowledge.get("knowledge_version", "unknown")

    def resolve_action(self, action, script):
        """Return a rule and evidence metadata, or an explicit unresolved result."""
        rule = self._rules.get(action)
        if not isinstance(rule, dict):
            return {
                "values": {},
                "sources": [],
                "status": "unresolved",
                "confidence": 0.0
            }
        sources = deepcopy(self._knowledge.get("sources", []))
        return {
            "values": deepcopy(rule),
            "sources": sources,
            "status": self._knowledge.get("status", "unreviewed"),
            "confidence": min(
                [float(item.get("confidence", 0.0)) for item in sources] or [0.0]
            )
        }
