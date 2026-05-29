import importlib
from abc import ABC, abstractmethod
from typing import AsyncGenerator, Dict, Any
from orchestration.logger import logger


class BaseAgent(ABC):
    def __init__(self, name: str):
        self.name = name
        self.instructions = self._get_instructions()

        logger.info("Initialized %s agent", self.name)

    def _get_instructions(self) -> str:
        pkg = importlib.import_module(f"orchestration.agents.{self.name}.prompt")
        return pkg.INSTRUCTIONS
    
    @abstractmethod
    def execute(self, *args, **kwargs) -> AsyncGenerator[Dict[str, Any], None]:
        pass