from abc import ABC, abstractmethod


class BaseFlow(ABC):
    def __init__(self):
        pass

    @abstractmethod
    async def invoke(self):
        pass
