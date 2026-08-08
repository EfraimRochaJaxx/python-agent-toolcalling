import pytest

from agent.registry import ToolRegistry
from agent.models import ToolDefinition


def mock_tool(args):
    return {"result": "ok"}


def get_mock_def(name="mock"):
    return ToolDefinition(
        name=name,
        description="Mock tool",
        input_schema={},
        output_schema={"type": "object", "properties": {"result": {"type": "string"}}, "required": ["result"]}
    )


def test_register_and_retrieve():
    registry = ToolRegistry()
    t_def = get_mock_def()
    
    registry.register(t_def, mock_tool)
    
    retrieved_def, retrieved_func = registry.get_tool("mock")
    assert retrieved_def.name == "mock"
    assert retrieved_func is mock_tool


def test_duplicate_registration():
    registry = ToolRegistry()
    t_def = get_mock_def()
    
    registry.register(t_def, mock_tool)
    
    with pytest.raises(ValueError, match="already registered"):
        registry.register(t_def, mock_tool)


def test_unknown_tool():
    registry = ToolRegistry()
    
    with pytest.raises(KeyError, match="not registered"):
        registry.get_tool("unknown")


def test_list_tools():
    registry = ToolRegistry()
    registry.register(get_mock_def("t1"), mock_tool)
    registry.register(get_mock_def("t2"), mock_tool)
    
    tools = registry.list_tools()
    assert len(tools) == 2
    assert tools[0].name == "t1"
    assert tools[1].name == "t2"
