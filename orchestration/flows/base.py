from abc import ABC, abstractmethod
from orchestration.models import FlowResult


class BaseFlow(ABC):
    def __init__(self):
        pass

    @abstractmethod
    def invoke(self) -> FlowResult:
        pass
