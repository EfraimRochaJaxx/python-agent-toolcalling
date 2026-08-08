from typing import Callable, Dict, List, Tuple
from agent.models import ToolDefinition


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, Tuple[ToolDefinition, Callable]] = {}
        
    def register(self, definition: ToolDefinition, func: Callable) -> None:
        """Register a tool with its definition and executable function."""
        if definition.name in self._tools:
            raise ValueError(f"Tool '{definition.name}' is already registered.")
        self._tools[definition.name] = (definition, func)
        
    def get_tool(self, name: str) -> Tuple[ToolDefinition, Callable]:
        """Retrieve a tool by name."""
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' is not registered.")
        return self._tools[name]
        
    def list_tools(self) -> List[ToolDefinition]:
        """List all registered tool definitions."""
        return [definition for definition, _ in self._tools.values()]
