from unittest.mock import patch

import pytest

from orchestration.agents.disruptor.agent import DisruptorAgent
from orchestration.agents.disruptor.models import DisruptorConfig, DisruptorResult
from shared.constants import DISRUPTOR_AGENT


@pytest.fixture
def agent():
    with (
        patch("orchestration.agents.disruptor.agent.OpenRouterProvider"),
        patch("orchestration.agents.disruptor.agent.OpenRouterModel"),
        patch("orchestration.agents.disruptor.agent.Agent"),
    ):
        return DisruptorAgent()


class TestInstantiation:
    @staticmethod
    def test_sets_name(agent):
        assert agent.name == DISRUPTOR_AGENT

    @staticmethod
    def test_sets_instructions(agent):
        assert isinstance(agent.instructions, str)

    @staticmethod
    def test_creates_openrouter_provider():
        with (
            patch("orchestration.agents.disruptor.agent.settings") as mock_settings,
            patch(
                "orchestration.agents.disruptor.agent.OpenRouterProvider"
            ) as mock_provider,
            patch("orchestration.agents.disruptor.agent.OpenRouterModel"),
            patch("orchestration.agents.disruptor.agent.Agent"),
        ):
            DisruptorAgent()
        mock_provider.assert_called_once_with(api_key=mock_settings.OPENROUTER_API_KEY)

    @staticmethod
    def test_creates_openrouter_model():
        with (
            patch(
                "orchestration.agents.disruptor.agent.OpenRouterProvider"
            ) as mock_provider,
            patch("orchestration.agents.disruptor.agent.OpenRouterModel") as mock_model,
            patch("orchestration.agents.disruptor.agent.Agent"),
        ):
            DisruptorAgent()
        mock_model.assert_called_once_with(
            model_name="nvidia/nemotron-3-super-120b-a12b:free",
            provider=mock_provider.return_value,
        )

    @staticmethod
    def test_creates_pydantic_agent():
        with (
            patch("orchestration.agents.disruptor.agent.OpenRouterProvider"),
            patch("orchestration.agents.disruptor.agent.OpenRouterModel") as mock_model,
            patch("orchestration.agents.disruptor.agent.Agent") as mock_agent,
        ):
            agent = DisruptorAgent()
        mock_agent.assert_called_once_with(
            model=mock_model.return_value,
            name=DISRUPTOR_AGENT,
            instructions=agent.instructions,
            output_type=DisruptorResult,
            retries=2,
            tools=[],
        )


class TestExecute:
    @staticmethod
    async def test_yields_success_status(agent):
        config = DisruptorConfig()
        results = [r async for r in agent.execute(config)]
        assert results[0]["status"] == "success"

    @staticmethod
    async def test_yields_mined_data(agent):
        config = DisruptorConfig()
        results = [r async for r in agent.execute(config)]
        assert results[0]["data"] == "mined data"

    @staticmethod
    async def test_yields_single_result(agent):
        config = DisruptorConfig()
        results = [r async for r in agent.execute(config)]
        assert len(results) == 1
