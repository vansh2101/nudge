from typing import AsyncGenerator, Dict, Any

from pydantic_ai import Agent
from pydantic_ai.models.openrouter import OpenRouterModel
from pydantic_ai.providers.openrouter import OpenRouterProvider

from config.constants import DISRUPTOR_AGENT
from config.settings import settings
from orchestration.agents.base import BaseAgent
from orchestration.logger import logger
from orchestration.agents.disruptor.models import DisruptorConfig, DisruptorResult


RPM = 1


class DisruptorAgent(BaseAgent):
    def __init__(self):
        super().__init__(DISRUPTOR_AGENT, rate_limit=RPM)

        provider = OpenRouterProvider(
            api_key=settings.OPENROUTER_API_KEY
        )
        model = OpenRouterModel(
            model_name="nvidia/nemotron-3-super-120b-a12b:free",
            provider=provider,
        )
        self.agent = Agent(
            model=model,
            name=DISRUPTOR_AGENT,
            instructions=self.instructions,
            output_type=DisruptorResult,
            retries=2,
            tools=[],
        )

        logger.info("%s agent initialized", DISRUPTOR_AGENT.capitalize())

    async def _execute(
        self, config: DisruptorConfig
    ) -> AsyncGenerator[Dict[str, Any], None]:
        yield {"status": "success", "data": "mined data"}
