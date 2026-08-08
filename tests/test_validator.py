import pytest

from agent.models import ToolCall, ToolDefinition
from agent.validator import ArgumentValidator, ValidationError


@pytest.fixture
def sample_definition():
    return ToolDefinition(
        name="test_tool",
        description="A test tool",
        input_schema={
            "type": "object",
            "properties": {
                "str_val": {"type": "string"},
                "num_val": {"type": "number"},
                "bool_val": {"type": "boolean"},
                "enum_val": {"type": "string", "enum": ["A", "B"]}
            },
            "required": ["str_val"]
        },
        output_schema={}
    )


def test_valid_arguments(sample_definition):
    validator = ArgumentValidator()
    call = ToolCall(
        call_id="1",
        tool_name="test_tool",
        arguments={"str_val": "hello", "num_val": 42.5, "bool_val": True, "enum_val": "A"}
    )
    # Should not raise
    validator.validate(call, sample_definition)


def test_missing_required(sample_definition):
    validator = ArgumentValidator()
    call = ToolCall(call_id="1", tool_name="test_tool", arguments={})
    
    with pytest.raises(ValidationError, match="Missing required argument: 'str_val'"):
        validator.validate(call, sample_definition)


def test_unexpected_argument(sample_definition):
    validator = ArgumentValidator()
    call = ToolCall(call_id="1", tool_name="test_tool", arguments={"str_val": "h", "unknown": 1})
    
    with pytest.raises(ValidationError, match="Unexpected argument: 'unknown'"):
        validator.validate(call, sample_definition)


def test_wrong_type(sample_definition):
    validator = ArgumentValidator()
    
    # string expected, got number
    call = ToolCall(call_id="1", tool_name="test_tool", arguments={"str_val": 123})
    with pytest.raises(ValidationError, match="must be a string"):
        validator.validate(call, sample_definition)
        
    # number expected, got boolean
    call = ToolCall(call_id="1", tool_name="test_tool", arguments={"str_val": "h", "num_val": True})
    with pytest.raises(ValidationError, match="must be a number"):
        validator.validate(call, sample_definition)


def test_invalid_enum(sample_definition):
    validator = ArgumentValidator()
    call = ToolCall(call_id="1", tool_name="test_tool", arguments={"str_val": "h", "enum_val": "C"})
    
    with pytest.raises(ValidationError, match="must be one of"):
        validator.validate(call, sample_definition)
