from typing import AsyncGenerator, Dict, Any

from pydantic_ai import Agent
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.providers.google import GoogleProvider

from config.constants import HARVEST_AGENT
from config.settings import settings
from orchestration.agents.base import BaseAgent
from orchestration.logger import logger
from orchestration.agents.harvest.models import HarvestConfig, HarvestResult


RPM = 10


class HarvestAgent(BaseAgent):
    def __init__(self):
        super().__init__(HARVEST_AGENT, rate_limit=RPM)

    def _init_agent(self, mcp_servers: list):
        provider = GoogleProvider(
            api_key=settings.GOOGLE_API_KEY
        )
        model = GoogleModel(
            model_name="gemma-4-31b-it",
            provider=provider,
        )
        self.agent = Agent(
            model=model,
            name=HARVEST_AGENT,
            instructions=self.instructions,
            output_type=HarvestResult,
            retries=2,
            toolsets=mcp_servers,
        )

        logger.info("%s agent initialized", HARVEST_AGENT.capitalize())

    async def _execute(
        self, config: HarvestConfig
    ) -> AsyncGenerator[Dict[str, Any], None]:
        self._init_agent(config.mcp_servers)
        yield {"status": "success", "data": "harvested data"}
