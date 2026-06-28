from typing import Dict
from src.domain.tools.base import BaseTool

class ToolRegistry:
    _tools: Dict[str, BaseTool] = {}

    @classmethod
    def register(cls, tool: BaseTool):
        cls._tools[tool.name] = tool

    @classmethod
    def get_tool(cls, name: str) -> BaseTool:
        return cls._tools.get(name)
        
    @classmethod
    def get_all_definitions(cls) -> list:
        return [t.get_definition() for t in cls._tools.values()]
