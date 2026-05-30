from pydantic import BaseModel


class HarvestConfig(BaseModel):
    date: str
    mcp_servers: list[str]


class HarvestResult(BaseModel):
    source: str
    content: str
