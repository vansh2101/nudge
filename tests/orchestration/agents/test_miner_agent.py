from unittest.mock import patch

import pytest

from orchestration.agents.miner.agent import MinerAgent
from orchestration.agents.miner.models import MinerConfig, MinerResult
from shared.constants import MINER_AGENT


@pytest.fixture
def agent():
    with (
        patch("orchestration.agents.miner.agent.OpenRouterProvider"),
        patch("orchestration.agents.miner.agent.OpenRouterModel"),
        patch("orchestration.agents.miner.agent.Agent"),
    ):
        return MinerAgent()


class TestInstantiation:
    @staticmethod
    def test_sets_name(agent):
        assert agent.name == MINER_AGENT

    @staticmethod
    def test_sets_instructions(agent):
        assert isinstance(agent.instructions, str)

    @staticmethod
    def test_creates_openrouter_provider():
        with (
            patch("orchestration.agents.miner.agent.settings") as mock_settings,
            patch(
                "orchestration.agents.miner.agent.OpenRouterProvider"
            ) as mock_provider,
            patch("orchestration.agents.miner.agent.OpenRouterModel"),
            patch("orchestration.agents.miner.agent.Agent"),
        ):
            MinerAgent()
        mock_provider.assert_called_once_with(api_key=mock_settings.OPENROUTER_API_KEY)

    @staticmethod
    def test_creates_openrouter_model():
        with (
            patch(
                "orchestration.agents.miner.agent.OpenRouterProvider"
            ) as mock_provider,
            patch("orchestration.agents.miner.agent.OpenRouterModel") as mock_model,
            patch("orchestration.agents.miner.agent.Agent"),
        ):
            MinerAgent()
        mock_model.assert_called_once_with(
            model_name="nvidia/nemotron-3-super-120b-a12b:free",
            provider=mock_provider.return_value,
        )

    @staticmethod
    def test_creates_pydantic_agent():
        with (
            patch("orchestration.agents.miner.agent.OpenRouterProvider"),
            patch("orchestration.agents.miner.agent.OpenRouterModel") as mock_model,
            patch("orchestration.agents.miner.agent.Agent") as mock_agent,
        ):
            agent = MinerAgent()
        mock_agent.assert_called_once_with(
            model=mock_model.return_value,
            name=MINER_AGENT,
            instructions=agent.instructions,
            output_type=MinerResult,
            retries=2,
            tools=[],
        )


class TestExecute:
    @staticmethod
    async def test_yields_success_status(agent):
        config = MinerConfig()
        results = [r async for r in agent.execute(config)]
        assert results[0]["status"] == "success"

    @staticmethod
    async def test_yields_mined_data(agent):
        config = MinerConfig()
        results = [r async for r in agent.execute(config)]
        assert results[0]["data"] == "mined data"

    @staticmethod
    async def test_yields_single_result(agent):
        config = MinerConfig()
        results = [r async for r in agent.execute(config)]
        assert len(results) == 1
