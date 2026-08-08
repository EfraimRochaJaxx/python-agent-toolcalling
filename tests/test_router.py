import pytest

from agent.models import AgentRequest
from agent.router import AgentRouter


def test_weather_routing():
    router = AgentRouter()
    req = AgentRequest(request_id="1", user_message="What is the weather in New York in fahrenheit?")
    
    call = router.route(req)
    assert call is not None
    assert call.tool_name == "get_weather"
    assert call.arguments["city"] == "New York"
    assert call.arguments["unit"] == "fahrenheit"


def test_calculator_routing():
    router = AgentRouter()
    req = AgentRequest(request_id="2", user_message="Calculate 15 multiplied by 3.")
    
    call = router.route(req)
    assert call is not None
    assert call.tool_name == "calculate"
    assert call.arguments["operation"] == "multiply"
    assert call.arguments["a"] == 15.0
    assert call.arguments["b"] == 3.0


def test_exchange_rate_routing():
    router = AgentRouter()
    req = AgentRequest(request_id="3", user_message="What is the exchange rate from eur to usd?")
    
    call = router.route(req)
    assert call is not None
    assert call.tool_name == "get_exchange_rate"
    assert call.arguments["base"] == "EUR"
    assert call.arguments["quote"] == "USD"


def test_unsupported_routing():
    router = AgentRouter()
    req = AgentRequest(request_id="4", user_message="Write me a poem.")
    
    call = router.route(req)
    assert call is None
