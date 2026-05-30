from unittest.mock import MagicMock, patch

import pytest

from orchestration.agents.harvest.agent import HarvestAgent
from orchestration.agents.harvest.models import HarvestConfig, HarvestResult
from config.constants import HARVEST_AGENT


@pytest.fixture
def agent():
    return HarvestAgent()


class TestInstantiation:
    @staticmethod
    def test_sets_name(agent):
        assert agent.name == HARVEST_AGENT

    @staticmethod
    def test_sets_instructions(agent):
        assert isinstance(agent.instructions, str)


class TestInitAgent:
    @staticmethod
    def test_creates_google_provider(agent):
        with (
            patch("orchestration.agents.harvest.agent.settings") as mock_settings,
            patch("orchestration.agents.harvest.agent.GoogleProvider") as mock_provider,
            patch("orchestration.agents.harvest.agent.GoogleModel"),
            patch("orchestration.agents.harvest.agent.Agent"),
        ):
            agent._init_agent([])
        mock_provider.assert_called_once_with(api_key=mock_settings.GOOGLE_API_KEY)

    @staticmethod
    def test_creates_google_model(agent):
        with (
            patch("orchestration.agents.harvest.agent.GoogleProvider") as mock_provider,
            patch("orchestration.agents.harvest.agent.GoogleModel") as mock_model,
            patch("orchestration.agents.harvest.agent.Agent"),
        ):
            agent._init_agent([])
        mock_model.assert_called_once_with(
            model_name="gemma-4-31b-it",
            provider=mock_provider.return_value,
        )

    @staticmethod
    def test_creates_pydantic_agent(agent):
        with (
            patch("orchestration.agents.harvest.agent.GoogleProvider"),
            patch("orchestration.agents.harvest.agent.GoogleModel") as mock_model,
            patch("orchestration.agents.harvest.agent.Agent") as mock_agent,
        ):
            mcp_servers = ["server1"]
            agent._init_agent(mcp_servers)
        mock_agent.assert_called_once_with(
            model=mock_model.return_value,
            name=HARVEST_AGENT,
            instructions=agent.instructions,
            output_type=HarvestResult,
            retries=2,
            toolsets=mcp_servers,
        )

    @staticmethod
    def test_assigns_agent_attribute(agent):
        mock_agent_instance = MagicMock()
        with (
            patch("orchestration.agents.harvest.agent.GoogleProvider"),
            patch("orchestration.agents.harvest.agent.GoogleModel"),
            patch(
                "orchestration.agents.harvest.agent.Agent",
                return_value=mock_agent_instance,
            ),
        ):
            agent._init_agent([])
        assert agent.agent is mock_agent_instance


class TestExecute:
    @staticmethod
    async def test_yields_success_status(agent):
        with (
            patch("orchestration.agents.harvest.agent.GoogleProvider"),
            patch("orchestration.agents.harvest.agent.GoogleModel"),
            patch("orchestration.agents.harvest.agent.Agent"),
        ):
            config = HarvestConfig(date="2024-01-01", mcp_servers=[])
            results = [r async for r in agent.execute(config)]
        assert results[0]["status"] == "success"

    @staticmethod
    async def test_yields_harvested_data(agent):
        with (
            patch("orchestration.agents.harvest.agent.GoogleProvider"),
            patch("orchestration.agents.harvest.agent.GoogleModel"),
            patch("orchestration.agents.harvest.agent.Agent"),
        ):
            config = HarvestConfig(date="2024-01-01", mcp_servers=[])
            results = [r async for r in agent.execute(config)]
        assert results[0]["data"] == "harvested data"

    @staticmethod
    async def test_yields_single_result(agent):
        with (
            patch("orchestration.agents.harvest.agent.GoogleProvider"),
            patch("orchestration.agents.harvest.agent.GoogleModel"),
            patch("orchestration.agents.harvest.agent.Agent"),
        ):
            config = HarvestConfig(date="2024-01-01", mcp_servers=[])
            results = [r async for r in agent.execute(config)]
        assert len(results) == 1

    @staticmethod
    async def test_calls_init_agent_with_mcp_servers(agent):
        with patch.object(agent, "_init_agent") as mock_init:
            config = HarvestConfig(date="2024-01-01", mcp_servers=["server1"])
            _ = [r async for r in agent._execute(config)]
        mock_init.assert_called_once_with(["server1"])
