import pytest

from orchestration.flows.base import BaseFlow
from orchestration.models import FlowResult, Status


class ConcreteFlow(BaseFlow):
    def invoke(self) -> FlowResult:
        return FlowResult(status=Status.SUCCESS, message="ok")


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
    def test_invoke_returns_flow_result():
        flow = ConcreteFlow()
        result = flow.invoke()
        assert isinstance(result, FlowResult)
        assert result.status == Status.SUCCESS
