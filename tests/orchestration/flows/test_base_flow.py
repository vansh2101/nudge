import pytest

from orchestration.flows.base import BaseFlow


class ConcreteFlow(BaseFlow):
    async def invoke(self):
        return "done"


class TestInstantiation:
    @staticmethod
    def test_cannot_instantiate_abstract_class():
        with pytest.raises(TypeError):
            BaseFlow()  # type: ignore

    @staticmethod
    def test_concrete_subclass_can_be_instantiated():
        flow = ConcreteFlow()
        assert isinstance(flow, BaseFlow)


class TestInvokeContract:
    @staticmethod
    def test_invoke_is_abstract():
        assert getattr(BaseFlow.invoke, "__isabstractmethod__", False)

    @staticmethod
    async def test_invoke_is_callable_on_concrete_subclass():
        flow = ConcreteFlow()
        result = await flow.invoke()
        assert result == "done"
