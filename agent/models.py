from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ExecutionStatus(str, Enum):
    SUCCESS = "success"
    ROUTING_ERROR = "routing_error"
    VALIDATION_ERROR = "validation_error"
    EXECUTION_ERROR = "execution_error"


class AgentRequest(BaseModel):
    request_id: str
    user_message: str


class ToolDefinition(BaseModel):
    name: str
    description: str
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]


class ToolCall(BaseModel):
    call_id: str
    tool_name: str
    arguments: Dict[str, Any]


class ToolResult(BaseModel):
    call_id: str
    tool_name: str
    success: bool
    output: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class ExecutionTrace(BaseModel):
    request_id: str
    selected_tool: Optional[str] = None
    tool_call: Optional[ToolCall] = None
    tool_result: Optional[ToolResult] = None
    status: ExecutionStatus
    errors: List[str] = Field(default_factory=list)


class AgentResponse(BaseModel):
    request_id: str
    success: bool
    message: str
    tool_result: Optional[ToolResult] = None
    trace: ExecutionTrace
