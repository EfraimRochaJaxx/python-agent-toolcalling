from typing import Any, Dict

from agent.models import ToolDefinition


def get_weather(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Mock deterministic weather function."""
    city = arguments.get("city")
    unit = arguments.get("unit")
    
    return {
        "city": city,
        "temperature": 24 if unit == "celsius" else 75,
        "unit": unit,
        "condition": "partly_cloudy"
    }


def calculate(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Deterministic basic calculator."""
    operation = arguments.get("operation")
    a = arguments.get("a", 0)
    b = arguments.get("b", 0)
    
    if operation == "add":
        result = a + b
    elif operation == "subtract":
        result = a - b
    elif operation == "multiply":
        result = a * b
    elif operation == "divide":
        if b == 0:
            raise ValueError("Division by zero is not allowed.")
        result = a / b
    else:
        raise ValueError(f"Unknown operation: {operation}")
        
    return {"result": result}


def get_exchange_rate(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Mock deterministic exchange rate function."""
    base = arguments.get("base")
    quote = arguments.get("quote")
    
    rate = 5.0 if base == "USD" and quote == "BRL" else 1.2
    
    return {
        "base": base,
        "quote": quote,
        "rate": rate
    }


WEATHER_TOOL_DEF = ToolDefinition(
    name="get_weather",
    description="Get the current weather for a specific city.",
    input_schema={
        "type": "object",
        "properties": {
            "city": {"type": "string"},
            "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}
        },
        "required": ["city", "unit"]
    },
    output_schema={
        "type": "object",
        "properties": {
            "city": {"type": "string"},
            "temperature": {"type": "number"},
            "unit": {"type": "string"},
            "condition": {"type": "string"}
        },
        "required": ["city", "temperature", "unit", "condition"]
    }
)


CALCULATE_TOOL_DEF = ToolDefinition(
    name="calculate",
    description="Perform a basic mathematical calculation.",
    input_schema={
        "type": "object",
        "properties": {
            "operation": {"type": "string", "enum": ["add", "subtract", "multiply", "divide"]},
            "a": {"type": "number"},
            "b": {"type": "number"}
        },
        "required": ["operation", "a", "b"]
    },
    output_schema={
        "type": "object",
        "properties": {
            "result": {"type": "number"}
        },
        "required": ["result"]
    }
)


EXCHANGE_RATE_TOOL_DEF = ToolDefinition(
    name="get_exchange_rate",
    description="Get the exchange rate between two currencies.",
    input_schema={
        "type": "object",
        "properties": {
            "base": {"type": "string"},
            "quote": {"type": "string"}
        },
        "required": ["base", "quote"]
    },
    output_schema={
        "type": "object",
        "properties": {
            "base": {"type": "string"},
            "quote": {"type": "string"},
            "rate": {"type": "number"}
        },
        "required": ["base", "quote", "rate"]
    }
)
