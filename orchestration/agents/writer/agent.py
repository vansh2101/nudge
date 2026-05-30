from typing import AsyncGenerator, Dict, Any

from pydantic_ai import Agent
from pydantic_ai.models.ollama import OllamaModel
from pydantic_ai.providers.ollama import OllamaProvider

from orchestration.agents.base import BaseAgent
from orchestration.constants import WRITER_AGENT
from orchestration.logger import logger
from orchestration.agents.writer.models import WriterConfig, WriterResult


class WriterAgent(BaseAgent):
    def __init__(self):
        super().__init__(WRITER_AGENT)

        provider = OllamaProvider(base_url="http://localhost:11434/v1")
        model = OllamaModel(
            model_name="llama3.2:3b",
            provider=provider,
        )
        self.agent = Agent(
            model=model,
            name=WRITER_AGENT,
            instructions=self.instructions,
            output_type=WriterResult,
            retries=2,
            tools=[],
        )

        logger.info("%s agent initialized", WRITER_AGENT.capitalize())

    async def _execute(
        self, config: WriterConfig
    ) -> AsyncGenerator[Dict[str, Any], None]:
        yield {"status": "success", "data": "written data"}
