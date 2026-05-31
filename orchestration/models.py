from enum import Enum
from pydantic import BaseModel


class Status(str, Enum):
    SUCCESS = "success"
    ERROR = "error"


class FlowResult(BaseModel):
    status: Status
    message: str
