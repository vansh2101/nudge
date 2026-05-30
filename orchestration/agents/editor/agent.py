from typing import AsyncGenerator, Dict, Any

from pydantic_ai import Agent
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.providers.google import GoogleProvider

from config.constants import EDITOR_AGENT
from config.settings import settings
from orchestration.agents.base import BaseAgent
from orchestration.logger import logger
from orchestration.agents.editor.models import EditorConfig, EditorResult


RPM = 5


class EditorAgent(BaseAgent):
    def __init__(self):
        super().__init__(EDITOR_AGENT, rate_limit=RPM)

        provider = GoogleProvider(
            api_key=settings.GOOGLE_API_KEY
        )
        model = GoogleModel(
            model_name="gemini-3.5-flash",
            provider=provider,
        )
        self.agent = Agent(
            model=model,
            name=EDITOR_AGENT,
            instructions=self.instructions,
            output_type=EditorResult,
            retries=2,
            tools=[],
        )

        logger.info("%s agent initialized", EDITOR_AGENT.capitalize())

    async def _execute(
        self, config: EditorConfig
    ) -> AsyncGenerator[Dict[str, Any], None]:
        yield {"status": "success", "data": "edited data"}
