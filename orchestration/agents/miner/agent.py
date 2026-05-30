from typing import AsyncGenerator, Dict, Any

from pydantic_ai import Agent
from pydantic_ai.models.openrouter import OpenRouterModel
from pydantic_ai.providers.openrouter import OpenRouterProvider

from config.constants import MINER_AGENT
from config.settings import settings
from orchestration.agents.base import BaseAgent
from orchestration.logger import logger
from orchestration.agents.miner.models import MinerConfig, MinerResult


RPM = 1


class MinerAgent(BaseAgent):
    def __init__(self):
        super().__init__(MINER_AGENT, rate_limit=RPM)

        provider = OpenRouterProvider(
            api_key=settings.OPENROUTER_API_KEY
        )
        model = OpenRouterModel(
            model_name="nvidia/nemotron-3-super-120b-a12b:free",
            provider=provider,
        )
        self.agent = Agent(
            model=model,
            name=MINER_AGENT,
            instructions=self.instructions,
            output_type=MinerResult,
            retries=2,
            tools=[],
        )

        logger.info("%s agent initialized", MINER_AGENT.capitalize())

    async def _execute(
        self, config: MinerConfig
    ) -> AsyncGenerator[Dict[str, Any], None]:
        yield {"status": "success", "data": "mined data"}
