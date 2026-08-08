from typing import Any, Dict

from agent.models import ToolCall, ToolDefinition


class ValidationError(Exception):
    """Exception raised when tool arguments fail validation."""
    pass


class ArgumentValidator:
    """Validates tool arguments against a simple JSON schema."""
    
    def validate(self, tool_call: ToolCall, definition: ToolDefinition) -> None:
        schema = definition.input_schema
        properties = schema.get("properties", {})
        required = schema.get("required", [])
        
        # Check for missing required arguments
        for req in required:
            if req not in tool_call.arguments:
                raise ValidationError(f"Missing required argument: '{req}'")
                
        # Check for unexpected arguments
        for arg_name, arg_value in tool_call.arguments.items():
            if arg_name not in properties:
                raise ValidationError(f"Unexpected argument: '{arg_name}'")
                
            prop_schema = properties[arg_name]
            expected_type = prop_schema.get("type")
            
            # Type checking
            if expected_type == "string" and not isinstance(arg_value, str):
                raise ValidationError(f"Argument '{arg_name}' must be a string")
            elif expected_type == "number":
                if isinstance(arg_value, bool):
                    raise ValidationError(f"Argument '{arg_name}' must be a number, not boolean")
                if not isinstance(arg_value, (int, float)):
                    raise ValidationError(f"Argument '{arg_name}' must be a number")
            elif expected_type == "boolean" and not isinstance(arg_value, bool):
                raise ValidationError(f"Argument '{arg_name}' must be a boolean")
                
            # Enum checking
            if "enum" in prop_schema:
                if arg_value not in prop_schema["enum"]:
                    raise ValidationError(f"Argument '{arg_name}' must be one of {prop_schema['enum']}")
