from typing import Dict, List, Any, Callable, Optional
from dataclasses import dataclass, field
from enum import Enum

class ToolCategory(Enum):
    SEARCH = "search"
    CALCULATION = "calculation"
    PROCESSING = "processing"
    UTILITY = "utility"

@dataclass
class ToolDefinition:
    name: str
    description: str
    parameters: Dict[str, Any]
    function: Callable
    result_parser: Optional[Callable] = None
    category: ToolCategory = ToolCategory.UTILITY
    examples: List[str] = field(default_factory=list)

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, ToolDefinition] = {}
        self._categories: Dict[ToolCategory, List[str]] = {
            cat: [] for cat in ToolCategory
        }
        
    def register(
        self,
        name: str,
        description: str,
        parameters: Dict[str, Any],
        function: Callable,
        result_parser: Callable = None,
        category: ToolCategory = ToolCategory.UTILITY,
        examples: List[str] = None
    ):
        tool = ToolDefinition(
            name=name,
            description=description,
            parameters=parameters,
            function=function,
            result_parser=result_parser,
            category=category,
            examples=examples or []
        )
        self._tools[name] = tool
        self._categories[category].append(name)
        
    def get_tool(self, name: str) -> Optional[ToolDefinition]:
        return self._tools.get(name)
    
    def list_tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
                "category": tool.category.value,
                "examples": tool.examples
            }
            for tool in self._tools.values()
        ]
    
    def list_tools_by_category(self, category: ToolCategory) -> List[ToolDefinition]:
        tool_names = self._categories.get(category, [])
        return [self._tools[name] for name in tool_names if name in self._tools]
    
    async def execute(self, tool_name: str, **kwargs) -> Any:
        tool = self.get_tool(tool_name)
        if not tool:
            raise ValueError(f"Tool {tool_name} not found")
            
        result = await tool.function(**kwargs)
        
        if tool.result_parser:
            return tool.result_parser(result)
        return result
    
    def get_tool_schemas(self) -> List[Dict[str, Any]]:
        schemas = []
        for tool in self._tools.values():
            schema = {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.parameters
                }
            }
            schemas.append(schema)
        return schemas
