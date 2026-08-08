from typing import Any, Dict

from agent.models import ToolCall, ToolDefinition, ToolResult
from agent.registry import ToolRegistry
from agent.validator import ArgumentValidator, ValidationError


class ToolExecutor:
    """Safely executes tools and catches any errors."""
    
    def __init__(self, registry: ToolRegistry) -> None:
        self.registry = registry
        self.validator = ArgumentValidator()
        
    def execute(self, tool_call: ToolCall) -> ToolResult:
        try:
            definition, func = self.registry.get_tool(tool_call.tool_name)
        except KeyError as e:
            return ToolResult(
                call_id=tool_call.call_id,
                tool_name=tool_call.tool_name,
                success=False,
                error=f"Unknown tool: {tool_call.tool_name}"
            )
            
        try:
            self.validator.validate(tool_call, definition)
        except ValidationError as e:
            return ToolResult(
                call_id=tool_call.call_id,
                tool_name=tool_call.tool_name,
                success=False,
                error=f"Validation error: {str(e)}"
            )
            
        try:
            output = func(tool_call.arguments)
            
            # Validate output against schema
            self._validate_output(output, definition)
            
            return ToolResult(
                call_id=tool_call.call_id,
                tool_name=tool_call.tool_name,
                success=True,
                output=output
            )
        except Exception as e:
            # Catching generic Exception ensures the runtime never crashes
            return ToolResult(
                call_id=tool_call.call_id,
                tool_name=tool_call.tool_name,
                success=False,
                error=f"Execution error: {str(e)}"
            )

    def _validate_output(self, output: Any, definition: ToolDefinition) -> None:
        if not isinstance(output, dict):
            raise ValueError("Tool output must be a dictionary")
            
        schema = definition.output_schema
        properties = schema.get("properties", {})
        required = schema.get("required", [])
        
        for req in required:
            if req not in output:
                raise ValueError(f"Malformed result: Missing required field '{req}'")
                
        for key, value in output.items():
            if key not in properties:
                raise ValueError(f"Malformed result: Unexpected field '{key}'")
            
            expected_type = properties[key].get("type")
            if expected_type == "string" and not isinstance(value, str):
                raise ValueError(f"Malformed result: Field '{key}' must be a string")
            elif expected_type == "number":
                if isinstance(value, bool):
                    raise ValueError(f"Malformed result: Field '{key}' must be a number, not boolean")
                if not isinstance(value, (int, float)):
                    raise ValueError(f"Malformed result: Field '{key}' must be a number")
