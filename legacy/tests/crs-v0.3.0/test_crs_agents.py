"""Regression tests for performer-neutral CRS agent contracts."""
import unittest

from layer3_implementation.crs.agents import (
    AgentCapabilities, AgentKind, RealizationRequest, select_agents,
)


class DummyAgent:
    def __init__(self, agent_id, kind, capabilities):
        self.agent_id = agent_id
        self.kind = kind
        self.capabilities = AgentCapabilities(frozenset({kind}), frozenset(capabilities))


class AgentTests(unittest.TestCase):
    def test_human_robot_computer_and_hybrid_are_valid_kinds(self):
        self.assertEqual({kind.value for kind in AgentKind},
                         {"human", "robot", "computer", "hybrid"})

    def test_capability_selection_can_combine_agents(self):
        agents = [
            DummyAgent("calligrapher", AgentKind.HUMAN, {"visual_review"}),
            DummyAgent("arm", AgentKind.ROBOT, {"physical_marking"}),
            DummyAgent("renderer", AgentKind.COMPUTER, {"digital_render"}),
        ]
        request = RealizationRequest(
            crs_instance_id="crs-1",
            task_ids=("task-1",),
            requested_capabilities=frozenset({"visual_review", "physical_marking", "timing"}),
        )
        selection = select_agents(agents, request)
        self.assertEqual(selection.selected_agent_ids, ("calligrapher", "arm"))
        self.assertEqual(selection.unsupported_capabilities, frozenset({"timing"}))

    def test_agent_selection_does_not_mutate_request(self):
        request = RealizationRequest("crs-1", ("task-1",), frozenset({"x"}))
        before = request
        select_agents([DummyAgent("computer", AgentKind.COMPUTER, {"x"})], request)
        self.assertEqual(request, before)


if __name__ == "__main__":
    unittest.main()
