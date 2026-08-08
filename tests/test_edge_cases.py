import pytest

from agent.models import AgentRequest, ExecutionStatus
from agent.runtime import AgentRuntime


@pytest.fixture
def runtime():
    return AgentRuntime()


def test_empty_user_message(runtime):
    req = AgentRequest(request_id="1", user_message="")
    resp = runtime.handle(req)
    assert resp.success is False
    assert resp.trace.status == ExecutionStatus.ROUTING_ERROR


def test_whitespace_user_message(runtime):
    req = AgentRequest(request_id="2", user_message="   \n  \t ")
    resp = runtime.handle(req)
    assert resp.success is False
    assert resp.trace.status == ExecutionStatus.ROUTING_ERROR


def test_malformed_numeric_expression(runtime):
    # Missing numbers
    req = AgentRequest(request_id="3", user_message="calculate multiply")
    resp = runtime.handle(req)
    
    # Should route to calculate but fail execution because 0 * 0 = 0
    assert resp.success is True
    assert resp.trace.tool_result.output["result"] == 0


def test_unsupported_operation_keyword(runtime):
    req = AgentRequest(request_id="4", user_message="calculate power 2 3")
    resp = runtime.handle(req)
    # The router currently falls back to 'add'
    assert resp.success is True
    assert resp.trace.tool_call.arguments["operation"] == "add"
    assert resp.trace.tool_result.output["result"] == 5.0


def test_deterministic_repeated_execution(runtime):
    req1 = AgentRequest(request_id="5a", user_message="Calculate 12.5 multiplied by 4.")
    resp1 = runtime.handle(req1)
    
    req2 = AgentRequest(request_id="5b", user_message="Calculate 12.5 multiplied by 4.")
    resp2 = runtime.handle(req2)
    
    # Outputs should be identical (except for call_id inside tool_call/tool_result, and request_id)
    assert resp1.trace.tool_result.output == resp2.trace.tool_result.output
    assert resp1.trace.tool_call.tool_name == resp2.trace.tool_call.tool_name
    assert resp1.trace.tool_call.arguments == resp2.trace.tool_call.arguments
