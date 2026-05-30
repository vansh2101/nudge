import importlib
from abc import ABC, abstractmethod
from contextlib import nullcontext
from typing import AsyncGenerator, Dict, Any

from aiolimiter import AsyncLimiter

from orchestration.logger import logger


class BaseAgent(ABC):
    def __init__(
        self, name: str, rate_limit: int | None = None, rate_limit_duration: int = 60
    ):
        logger.info("Configuring %s agent", name.capitalize())

        self.name = name
        self.instructions = self._get_instructions()
        self.limiter = (
            AsyncLimiter(rate_limit, rate_limit_duration) if rate_limit else None
        )

    def _get_instructions(self) -> str:
        pkg = importlib.import_module(f"orchestration.agents.{self.name}.prompt")
        return pkg.INSTRUCTIONS

    async def execute(self, *args, **kwargs) -> AsyncGenerator[Dict[str, Any], None]:
        async with self.limiter or nullcontext():
            async for item in self._execute(*args, **kwargs):
                yield item

    @abstractmethod
    async def _execute(self, *args, **kwargs) -> AsyncGenerator[Dict[str, Any], None]:
        pass  # pragma: no cover
