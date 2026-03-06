from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, Optional
from pydantic import BaseModel, Field


class ToolParameter(BaseModel):
    name: str
    description: str
    type: str = "string"
    required: bool = True
    default: Optional[Any] = None


class ToolDefinition(BaseModel):
    name: str
    description: str
    parameters: list[ToolParameter] = Field(default_factory=list)
    function: Optional[Callable] = None


class Tool(BaseModel):
    name: str
    description: str
    parameters: list[ToolParameter] = Field(default_factory=list)
    
    class Config:
        arbitrary_types_allowed = True
    
    def __init__(self, **data):
        super().__init__(**data)
        self._function = data.get('function')
    
    def to_openai_format(self) -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        param.name: {
                            "type": param.type,
                            "description": param.description
                        }
                        for param in self.parameters
                    },
                    "required": [
                        param.name for param in self.parameters 
                        if param.required
                    ]
                }
            }
        }
    
    async def execute(self, **kwargs) -> Any:
        if self._function:
            result = self._function(**kwargs)
            if hasattr(result, '__await__'):
                result = await result
            return result
        raise NotImplementedError(f"Tool {self.name} has no function implemented")


class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, Tool] = {}
    
    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool
    
    def get(self, name: str) -> Optional[Tool]:
        return self._tools.get(name)
    
    def list_tools(self) -> list[Tool]:
        return list(self._tools.values())
    
    def get_openai_tools(self) -> list[Dict[str, Any]]:
        return [tool.to_openai_format() for tool in self._tools.values()]
