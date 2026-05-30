from unittest.mock import patch

import pytest

from orchestration.agents.writer.agent import WriterAgent
from orchestration.agents.writer.models import WriterConfig, WriterResult
from orchestration.constants import WRITER_AGENT


@pytest.fixture
def agent():
    with (
        patch("orchestration.agents.writer.agent.OllamaProvider"),
        patch("orchestration.agents.writer.agent.OllamaModel"),
        patch("orchestration.agents.writer.agent.Agent"),
    ):
        return WriterAgent()


class TestInstantiation:
    @staticmethod
    def test_sets_name(agent):
        assert agent.name == WRITER_AGENT

    @staticmethod
    def test_sets_instructions(agent):
        assert isinstance(agent.instructions, str)

    @staticmethod
    def test_creates_ollama_provider():
        with (
            patch("orchestration.agents.writer.agent.OllamaProvider") as mock_provider,
            patch("orchestration.agents.writer.agent.OllamaModel"),
            patch("orchestration.agents.writer.agent.Agent"),
        ):
            agent = WriterAgent()
        mock_provider.assert_called_once_with(base_url="http://localhost:11434/v1")

    @staticmethod
    def test_creates_ollama_model():
        with (
            patch("orchestration.agents.writer.agent.OllamaProvider") as mock_provider,
            patch("orchestration.agents.writer.agent.OllamaModel") as mock_model,
            patch("orchestration.agents.writer.agent.Agent"),
        ):
            WriterAgent()
        mock_model.assert_called_once_with(
            model_name="llama3.2:3b",
            provider=mock_provider.return_value,
        )

    @staticmethod
    def test_creates_pydantic_agent():
        with (
            patch("orchestration.agents.writer.agent.OllamaProvider"),
            patch("orchestration.agents.writer.agent.OllamaModel") as mock_model,
            patch("orchestration.agents.writer.agent.Agent") as mock_agent,
        ):
            agent = WriterAgent()
        mock_agent.assert_called_once_with(
            model=mock_model.return_value,
            name=WRITER_AGENT,
            instructions=agent.instructions,
            output_type=WriterResult,
            retries=2,
            tools=[],
        )


class TestExecute:
    @staticmethod
    async def test_yields_success_status(agent):
        config = WriterConfig()
        results = [r async for r in agent.execute(config)]
        assert results[0]["status"] == "success"

    @staticmethod
    async def test_yields_written_data(agent):
        config = WriterConfig()
        results = [r async for r in agent.execute(config)]
        assert results[0]["data"] == "written data"

    @staticmethod
    async def test_yields_single_result(agent):
        config = WriterConfig()
        results = [r async for r in agent.execute(config)]
        assert len(results) == 1
