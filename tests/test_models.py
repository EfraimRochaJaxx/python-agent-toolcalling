import pytest
from pydantic import ValidationError

from agent.models import AgentRequest, ToolCall, ToolResult, ExecutionTrace, ExecutionStatus


def test_valid_agent_request():
    req = AgentRequest(request_id="req-1", user_message="Hello")
    assert req.request_id == "req-1"
    assert req.user_message == "Hello"


def test_invalid_agent_request():
    with pytest.raises(ValidationError):
        AgentRequest(request_id=123)  # Missing user_message and wrong type for request_id


def test_valid_tool_call():
    call = ToolCall(call_id="call-1", tool_name="get_weather", arguments={"city": "London"})
    assert call.tool_name == "get_weather"
    assert call.arguments["city"] == "London"


def test_invalid_tool_result():
    with pytest.raises(ValidationError):
        ToolResult(call_id="call-1", tool_name="get_weather")  # Missing success flag


def test_execution_trace_defaults():
    trace = ExecutionTrace(request_id="req-1", status=ExecutionStatus.SUCCESS)
    assert trace.request_id == "req-1"
    assert trace.status == ExecutionStatus.SUCCESS
    assert trace.errors == []
    assert trace.tool_call is None
