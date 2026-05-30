from unittest.mock import patch

import pytest

from orchestration.agents.editor.agent import EditorAgent
from orchestration.agents.editor.models import EditorConfig, EditorResult
from config.constants import EDITOR_AGENT


@pytest.fixture
def agent():
    with (
        patch("orchestration.agents.editor.agent.GoogleProvider"),
        patch("orchestration.agents.editor.agent.GoogleModel"),
        patch("orchestration.agents.editor.agent.Agent"),
    ):
        return EditorAgent()


class TestInstantiation:
    @staticmethod
    def test_sets_name(agent):
        assert agent.name == EDITOR_AGENT

    @staticmethod
    def test_sets_instructions(agent):
        assert isinstance(agent.instructions, str)

    @staticmethod
    def test_creates_google_provider():
        with (
            patch("orchestration.agents.editor.agent.settings") as mock_settings,
            patch("orchestration.agents.editor.agent.GoogleProvider") as mock_provider,
            patch("orchestration.agents.editor.agent.GoogleModel"),
            patch("orchestration.agents.editor.agent.Agent"),
        ):
            EditorAgent()
        mock_provider.assert_called_once_with(api_key=mock_settings.GOOGLE_API_KEY)

    @staticmethod
    def test_creates_google_model():
        with (
            patch("orchestration.agents.editor.agent.GoogleProvider") as mock_provider,
            patch("orchestration.agents.editor.agent.GoogleModel") as mock_model,
            patch("orchestration.agents.editor.agent.Agent"),
        ):
            EditorAgent()
        mock_model.assert_called_once_with(
            model_name="gemini-3.5-flash",
            provider=mock_provider.return_value,
        )

    @staticmethod
    def test_creates_pydantic_agent():
        with (
            patch("orchestration.agents.editor.agent.GoogleProvider"),
            patch("orchestration.agents.editor.agent.GoogleModel") as mock_model,
            patch("orchestration.agents.editor.agent.Agent") as mock_agent,
        ):
            agent = EditorAgent()
        mock_agent.assert_called_once_with(
            model=mock_model.return_value,
            name=EDITOR_AGENT,
            instructions=agent.instructions,
            output_type=EditorResult,
            retries=2,
            tools=[],
        )


class TestExecute:
    @staticmethod
    async def test_yields_success_status(agent):
        config = EditorConfig()
        results = [r async for r in agent.execute(config)]
        assert results[0]["status"] == "success"

    @staticmethod
    async def test_yields_edited_data(agent):
        config = EditorConfig()
        results = [r async for r in agent.execute(config)]
        assert results[0]["data"] == "edited data"

    @staticmethod
    async def test_yields_single_result(agent):
        config = EditorConfig()
        results = [r async for r in agent.execute(config)]
        assert len(results) == 1
