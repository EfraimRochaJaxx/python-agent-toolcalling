from typing import Optional

from agent.models import (
    AgentRequest, AgentResponse, ExecutionStatus, ExecutionTrace, ToolResult
)
from agent.router import AgentRouter
from agent.executor import ToolExecutor
from agent.registry import ToolRegistry
from agent.tools import (
    CALCULATE_TOOL_DEF, EXCHANGE_RATE_TOOL_DEF, WEATHER_TOOL_DEF,
    calculate, get_exchange_rate, get_weather
)


class AgentRuntime:
    """Orchestrates the entire tool calling pipeline."""
    
    def __init__(self, registry: Optional[ToolRegistry] = None) -> None:
        if registry is None:
            self.registry = ToolRegistry()
            # Register default tools
            self.registry.register(WEATHER_TOOL_DEF, get_weather)
            self.registry.register(CALCULATE_TOOL_DEF, calculate)
            self.registry.register(EXCHANGE_RATE_TOOL_DEF, get_exchange_rate)
        else:
            self.registry = registry
            
        self.router = AgentRouter()
        self.executor = ToolExecutor(self.registry)
        
    def handle(self, request: AgentRequest) -> AgentResponse:
        trace = ExecutionTrace(
            request_id=request.request_id,
            status=ExecutionStatus.SUCCESS
        )
        
        # 1. Routing
        try:
            tool_call = self.router.route(request)
        except Exception as e:
            trace.status = ExecutionStatus.ROUTING_ERROR
            trace.errors.append(f"Routing exception: {str(e)}")
            return self._build_response(request, trace, False, "Failed to route request.")
            
        if tool_call is None:
            trace.status = ExecutionStatus.ROUTING_ERROR
            trace.errors.append("No matching tool found for the request.")
            return self._build_response(request, trace, False, "I couldn't understand what tool to use.")
            
        trace.selected_tool = tool_call.tool_name
        trace.tool_call = tool_call
        
        # 2. Validation & Execution
        tool_result = self.executor.execute(tool_call)
        trace.tool_result = tool_result
        
        if not tool_result.success:
            if tool_result.error and "Validation error" in tool_result.error:
                trace.status = ExecutionStatus.VALIDATION_ERROR
            else:
                trace.status = ExecutionStatus.EXECUTION_ERROR
                
            trace.errors.append(tool_result.error or "Unknown execution error")
            return self._build_response(
                request, trace, False, 
                f"Tool execution failed: {tool_result.error}", 
                tool_result
            )
            
        # 3. Final Response Construction
        message = f"Successfully executed {tool_call.tool_name}. Result: {tool_result.output}"
        return self._build_response(request, trace, True, message, tool_result)
        
    def _build_response(
        self, 
        request: AgentRequest, 
        trace: ExecutionTrace, 
        success: bool, 
        message: str,
        tool_result: Optional[ToolResult] = None
    ) -> AgentResponse:
        return AgentResponse(
            request_id=request.request_id,
            success=success,
            message=message,
            tool_result=tool_result,
            trace=trace
        )
