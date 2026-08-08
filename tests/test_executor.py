import pytest

from agent.executor import ToolExecutor
from agent.models import ToolCall, ToolDefinition
from agent.registry import ToolRegistry
from agent.tools import calculate, CALCULATE_TOOL_DEF


def mock_bad_output(args):
    return {"wrong_key": 123}


def mock_exception(args):
    raise RuntimeError("Something went wrong!")


@pytest.fixture
def registry():
    reg = ToolRegistry()
    reg.register(CALCULATE_TOOL_DEF, calculate)
    
    # Register bad tools
    bad_def = ToolDefinition(
        name="bad_tool",
        description="Returns wrong schema",
        input_schema={},
        output_schema={"type": "object", "properties": {"req": {"type": "string"}}, "required": ["req"]}
    )
    reg.register(bad_def, mock_bad_output)
    
    err_def = ToolDefinition(
        name="err_tool",
        description="Raises exception",
        input_schema={},
        output_schema={}
    )
    reg.register(err_def, mock_exception)
    
    return reg


@pytest.fixture
def executor(registry):
    return ToolExecutor(registry)


def test_successful_execution(executor):
    call = ToolCall(call_id="1", tool_name="calculate", arguments={"operation": "add", "a": 5, "b": 3})
    result = executor.execute(call)
    
    assert result.success is True
    assert result.output == {"result": 8}
    assert result.error is None


def test_division_by_zero(executor):
    call = ToolCall(call_id="1", tool_name="calculate", arguments={"operation": "divide", "a": 10, "b": 0})
    result = executor.execute(call)
    
    assert result.success is False
    assert "Division by zero" in result.error


def test_unknown_tool(executor):
    call = ToolCall(call_id="1", tool_name="unknown_tool", arguments={})
    result = executor.execute(call)
    
    assert result.success is False
    assert "Unknown tool" in result.error


def test_malformed_result(executor):
    call = ToolCall(call_id="1", tool_name="bad_tool", arguments={})
    result = executor.execute(call)
    
    assert result.success is False
    assert "Malformed result" in result.error


def test_unexpected_exception(executor):
    call = ToolCall(call_id="1", tool_name="err_tool", arguments={})
    result = executor.execute(call)
    
    assert result.success is False
    assert "Execution error: Something went wrong!" in result.error
