import pytest

from agent.models import AgentRequest, ExecutionStatus
from agent.runtime import AgentRuntime


@pytest.fixture
def runtime():
    return AgentRuntime()


def test_complete_successful_workflow(runtime):
    req = AgentRequest(request_id="req-1", user_message="What is the weather in São Paulo?")
    resp = runtime.handle(req)
    
    assert resp.success is True
    assert resp.request_id == "req-1"
    assert "Successfully executed get_weather" in resp.message
    
    trace = resp.trace
    assert trace.status == ExecutionStatus.SUCCESS
    assert trace.selected_tool == "get_weather"
    assert trace.tool_result.success is True
    assert trace.tool_result.output["city"] == "São Paulo"


def test_routing_failure(runtime):
    req = AgentRequest(request_id="req-2", user_message="Sing a song.")
    resp = runtime.handle(req)
    
    assert resp.success is False
    assert resp.trace.status == ExecutionStatus.ROUTING_ERROR
    assert "No matching tool" in resp.trace.errors[0]


def test_execution_failure(runtime):
    req = AgentRequest(request_id="req-3", user_message="Calculate 10 divided by 0.")
    resp = runtime.handle(req)
    
    assert resp.success is False
    assert resp.trace.status == ExecutionStatus.EXECUTION_ERROR
    assert "Division by zero" in resp.trace.errors[0]
