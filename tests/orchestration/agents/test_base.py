from typing import AsyncGenerator, Dict, Any
from unittest.mock import MagicMock, patch

import pytest

from orchestration.agents.base import BaseAgent


class ConcreteAgent(BaseAgent):
    async def _execute(self) -> AsyncGenerator[Dict[str, Any], None]:
        yield {}


@pytest.fixture
def mock_module():
    module = MagicMock()
    module.INSTRUCTIONS = "test instructions"
    return module


class TestInstantiation:
    @staticmethod
    def test_cannot_instantiate_abstract_class():
        with pytest.raises(TypeError):
            BaseAgent("test")  # type: ignore

    @staticmethod
    def test_sets_name(mock_module):
        with patch("importlib.import_module", return_value=mock_module):
            agent = ConcreteAgent("harvest")
        assert agent.name == "harvest"

    @staticmethod
    def test_sets_instructions(mock_module):
        with patch("importlib.import_module", return_value=mock_module):
            agent = ConcreteAgent("harvest")
        assert agent.instructions == "test instructions"


class TestGetInstructions:
    @staticmethod
    def test_imports_correct_module(mock_module):
        with patch("importlib.import_module", return_value=mock_module) as mock_import:
            ConcreteAgent("harvest")
        mock_import.assert_called_once_with("orchestration.agents.harvest.prompt")

    @staticmethod
    def test_raises_if_module_not_found():
        with patch("importlib.import_module", side_effect=ModuleNotFoundError):
            with pytest.raises(ModuleNotFoundError):
                ConcreteAgent("nonexistent")

    @staticmethod
    def test_raises_if_instructions_attribute_missing():
        module_without_instructions = MagicMock(spec=[])
        with patch("importlib.import_module", return_value=module_without_instructions):
            with pytest.raises(AttributeError):
                ConcreteAgent("harvest")


class TestExecuteContract:
    @staticmethod
    def test_execute_is_abstract():
        assert getattr(BaseAgent._execute, "__isabstractmethod__", False)

    @staticmethod
    async def test_execute_is_async_generator(mock_module):
        with patch("importlib.import_module", return_value=mock_module):
            agent = ConcreteAgent("harvest")
        results = [r async for r in agent.execute()]
        assert results == [{}]
