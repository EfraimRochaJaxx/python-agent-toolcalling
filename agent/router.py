import re
import uuid
from typing import Optional

from agent.models import AgentRequest, ToolCall


class AgentRouter:
    """
    A deterministic router representing the boundary where an LLM would typically sit.
    This uses simple string matching and regex to route requests to tools.
    """
    
    def route(self, request: AgentRequest) -> Optional[ToolCall]:
        msg = request.user_message.lower()
        call_id = f"call_{uuid.uuid4().hex[:8]}"
        
        # Weather Routing
        if "weather" in msg:
            city = "São Paulo"
            if "new york" in msg:
                city = "New York"
            elif "london" in msg:
                city = "London"
                
            unit = "fahrenheit" if "fahrenheit" in msg else "celsius"
            
            return ToolCall(
                call_id=call_id,
                tool_name="get_weather",
                arguments={"city": city, "unit": unit}
            )
            
        # Exchange Rate Routing
        if "exchange rate" in msg or "usd" in msg or "brl" in msg:
            base = "USD"
            quote = "BRL"
            if "brl to usd" in msg:
                base, quote = "BRL", "USD"
            elif "eur to usd" in msg:
                base, quote = "EUR", "USD"
                
            return ToolCall(
                call_id=call_id,
                tool_name="get_exchange_rate",
                arguments={"base": base, "quote": quote}
            )
            
        # Calculator Routing
        calc_keywords = ["calculate", "add", "subtract", "multiply", "divide", "+", "-", "*", "/"]
        if any(op in msg.split() for op in calc_keywords) or any(op in msg for op in ["multiplied by", "divided by"]):
            operation = "add"
            if "subtract" in msg or "minus" in msg or "-" in msg:
                operation = "subtract"
            elif "multiply" in msg or "multiplied" in msg or "*" in msg:
                operation = "multiply"
            elif "divide" in msg or "divided" in msg or "/" in msg:
                operation = "divide"
                
            # Extract numbers deterministically
            numbers = [float(n) for n in re.findall(r'-?\d+\.?\d*', msg)]
            a = numbers[0] if len(numbers) > 0 else 0
            b = numbers[1] if len(numbers) > 1 else 0
            
            return ToolCall(
                call_id=call_id,
                tool_name="calculate",
                arguments={"operation": operation, "a": a, "b": b}
            )
            
        # No matching tool
        return None
